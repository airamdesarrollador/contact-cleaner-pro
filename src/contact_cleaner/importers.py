"""Importadores de CSV, VCF y archivos ZIP de contactos."""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path

import chardet
import pandas as pd
import vobject

from .models import Contact
from .normalization import clean_text

_SUPPORTED_SUFFIXES = {".csv", ".vcf"}
_MAX_ARCHIVE_DEPTH = 4

_COLUMN_ALIASES = {
    "first_name": ("first name", "given name", "nombre", "nombre de pila"),
    "last_name": ("last name", "family name", "apellido", "apellidos"),
    "full_name": ("name", "full name", "nombre completo", "file as"),
    "email": ("email", "e-mail", "email address", "correo", "correo electrónico"),
    "phone": ("phone", "telephone", "mobile", "teléfono", "telefono", "tel"),
    "company": ("company", "organization", "empresa"),
    "job_title": ("job title", "title", "cargo"),
    "notes": ("notes", "note", "notas"),
}


def _column_value(row: pd.Series, kind: str) -> list[str]:
    values: list[str] = []
    aliases = _COLUMN_ALIASES[kind]
    for column, value in row.items():
        name = str(column).strip().lower()
        if any(alias == name or name.startswith(f"{alias} ") for alias in aliases):
            text = clean_text(value)
            if text:
                values.append(text)
    return values


def _split_name(value: str) -> tuple[str, str]:
    parts = clean_text(value).split()
    return (parts[0], " ".join(parts[1:])) if parts else ("", "")


def detect_encoding(data: bytes) -> str:
    return chardet.detect(data).get("encoding") or "utf-8"


def contacts_from_csv(data: bytes, source: str = "") -> list[Contact]:
    """Lee un CSV aunque use codificación o separador distintos."""
    text = data.decode(detect_encoding(data), errors="replace")
    try:
        delimiter = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    frame = pd.read_csv(io.StringIO(text), sep=delimiter, dtype=str, keep_default_na=False)
    contacts: list[Contact] = []
    for _, row in frame.iterrows():
        first = _column_value(row, "first_name")
        last = _column_value(row, "last_name")
        if not first and not last:
            first_value, last_value = _split_name(next(iter(_column_value(row, "full_name")), ""))
            first, last = [first_value], [last_value]
        contact = Contact(
            first_name=next(iter(first), ""),
            last_name=next(iter(last), ""),
            emails=_column_value(row, "email"),
            phones=_column_value(row, "phone"),
            company=next(iter(_column_value(row, "company")), ""),
            job_title=next(iter(_column_value(row, "job_title")), ""),
            notes=next(iter(_column_value(row, "notes")), ""),
            source=source,
        )
        if contact.full_name or contact.emails or contact.phones:
            contacts.append(contact)
    return contacts


def _values(card: object, attribute: str) -> list[str]:
    if not hasattr(card, attribute):
        return []
    entries = getattr(card, attribute)
    if not isinstance(entries, list):
        entries = [entries]
    values: list[str] = []
    for entry in entries:
        value = getattr(entry, "value", "")
        # vobject represents ORG as a list of components, while TEL and EMAIL
        # are scalar values. Preserve only non-empty textual components.
        candidates = value if isinstance(value, (list, tuple)) else [value]
        values.extend(clean_text(candidate) for candidate in candidates if clean_text(candidate))
    return values


def contacts_from_vcf(data: bytes, source: str = "") -> list[Contact]:
    """Lee una o muchas vCards presentes en un mismo archivo."""
    text = data.decode(detect_encoding(data), errors="replace")
    contacts: list[Contact] = []
    for card in vobject.readComponents(text):
        name = getattr(card, "n", None)
        first = clean_text(getattr(getattr(name, "value", None), "given", ""))
        last = clean_text(getattr(getattr(name, "value", None), "family", ""))
        formatted = clean_text(getattr(getattr(card, "fn", None), "value", ""))
        if not first and not last:
            first, last = _split_name(formatted)
        organization = _values(card, "org")
        contact = Contact(
            first_name=first,
            last_name=last,
            emails=_values(card, "email"),
            phones=_values(card, "tel"),
            company=organization[0] if organization else "",
            job_title=clean_text(getattr(getattr(card, "title", None), "value", "")),
            notes=clean_text(getattr(getattr(card, "note", None), "value", "")),
            source=source,
        )
        if contact.full_name or contact.emails or contact.phones:
            contacts.append(contact)
    return contacts


def _contacts_from_archive(archive: zipfile.ZipFile, source: str, depth: int = 0) -> list[Contact]:
    """Extrae CSV/VCF y archivos ZIP contenidos sin escribirlos a disco."""
    if depth >= _MAX_ARCHIVE_DEPTH:
        return []
    contacts: list[Contact] = []
    for member in archive.infolist():
        name = member.filename
        suffix = Path(name).suffix.lower()
        if member.is_dir() or suffix not in {*_SUPPORTED_SUFFIXES, ".zip"}:
            continue
        data = archive.read(member)
        member_source = f"{source}:{name}"
        if suffix == ".csv":
            contacts.extend(contacts_from_csv(data, member_source))
        elif suffix == ".vcf":
            contacts.extend(contacts_from_vcf(data, member_source))
        else:
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as nested:
                    contacts.extend(_contacts_from_archive(nested, member_source, depth + 1))
            except zipfile.BadZipFile:
                continue
    return contacts


def contacts_from_path(path: str | Path) -> list[Contact]:
    """Detecta el formato y admite copias ZIP con CSV, VCF o ZIP anidados."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return contacts_from_csv(file_path.read_bytes(), file_path.name)
    if suffix == ".vcf":
        return contacts_from_vcf(file_path.read_bytes(), file_path.name)
    if suffix == ".zip":
        with zipfile.ZipFile(file_path) as archive:
            return _contacts_from_archive(archive, file_path.name)
    raise ValueError(f"Formato no compatible: {file_path.suffix}")
