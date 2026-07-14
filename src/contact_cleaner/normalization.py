"""Normalización consistente de datos de contacto."""

from __future__ import annotations

import re
import unicodedata
from email.utils import parseaddr

import phonenumbers

from .models import Contact


def clean_text(value: object) -> str:
    """Convierte valores importados a texto Unicode limpio."""
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"nan", "none", "null"}:
        return ""
    try:
        repaired = text.encode("latin1").decode("utf-8")
        if repaired.count("�") <= text.count("�"):
            text = repaired
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", text))


def normalize_name(value: object) -> str:
    text = clean_text(value)
    return " ".join(word[:1].upper() + word[1:].lower() for word in text.split())


def normalize_email(value: object) -> str:
    _, address = parseaddr(clean_text(value))
    address = address or clean_text(value)
    return address.strip().lower() if "@" in address else ""


def normalize_phone(value: object, region: str = "ES") -> str:
    raw = clean_text(value)
    if not raw:
        return ""
    try:
        parsed = phonenumbers.parse(raw, region)
        if phonenumbers.is_possible_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException:
        pass
    return re.sub(r"[^0-9+]", "", raw)


def unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def normalize_contact(contact: Contact, region: str = "ES") -> Contact:
    """Devuelve un contacto normalizado sin modificar el original."""
    return Contact(
        first_name=normalize_name(contact.first_name),
        last_name=normalize_name(contact.last_name),
        emails=unique([normalize_email(value) for value in contact.emails]),
        phones=unique([normalize_phone(value, region) for value in contact.phones]),
        company=clean_text(contact.company),
        job_title=clean_text(contact.job_title),
        notes=clean_text(contact.notes),
        source=clean_text(contact.source),
    )
