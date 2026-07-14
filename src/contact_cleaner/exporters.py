"""Exportadores para Excel, Google Contacts, Outlook y VCF."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import vobject
from openpyxl.styles import Font, PatternFill

from .models import Contact


def _frame(contacts: list[Contact]) -> pd.DataFrame:
    return pd.DataFrame([contact.as_dict() for contact in contacts])


def _style_sheet(writer: pd.ExcelWriter, sheet_name: str) -> None:
    sheet = writer.sheets[sheet_name]
    fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = fill
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        letter = column[0].column_letter
        sheet.column_dimensions[letter].width = min(max(len(str(cell.value or "")) for cell in column) + 2, 45)


def export_excel(contacts: list[Contact], path: str | Path) -> Path:
    output = Path(path)
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        _frame(contacts).to_excel(writer, sheet_name="Contactos", index=False)
        _style_sheet(writer, "Contactos")
    return output


def export_report(original_count: int, contacts: list[Contact], groups: list[list[int]], path: str | Path) -> Path:
    output = Path(path)
    duplicates = original_count - len(contacts)
    metrics = pd.DataFrame({"Métrica": ["Contactos importados", "Contactos consolidados", "Duplicados fusionados", "Grupos con duplicados"], "Valor": [original_count, len(contacts), duplicates, sum(len(group) > 1 for group in groups)]})
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        metrics.to_excel(writer, sheet_name="Resumen", index=False)
        _frame(contacts).to_excel(writer, sheet_name="Contactos limpios", index=False)
        pd.DataFrame(
            [
                {"Grupo": number, "Índices originales": ", ".join(str(index + 1) for index in group), "Registros fusionados": len(group)}
                for number, group in enumerate(groups, start=1)
            ]
        ).to_excel(writer, sheet_name="Grupos", index=False)
        _style_sheet(writer, "Resumen")
        _style_sheet(writer, "Contactos limpios")
        _style_sheet(writer, "Grupos")
    return output


def export_google_csv(contacts: list[Contact], path: str | Path) -> Path:
    rows = []
    for contact in contacts:
        row = {"First Name": contact.first_name, "Last Name": contact.last_name, "Organization 1 - Name": contact.company, "Organization 1 - Title": contact.job_title, "Notes": contact.notes}
        row.update({f"E-mail {index} - Value": email for index, email in enumerate(contact.emails, start=1)})
        row.update({f"Phone {index} - Value": phone for index, phone in enumerate(contact.phones, start=1)})
        rows.append(row)
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8-sig")
    return Path(path)


def export_outlook_csv(contacts: list[Contact], path: str | Path) -> Path:
    rows = []
    for contact in contacts:
        row = {"First Name": contact.first_name, "Last Name": contact.last_name, "E-mail Address": contact.emails[0] if contact.emails else "", "Mobile Phone": contact.phones[0] if contact.phones else "", "Company": contact.company, "Job Title": contact.job_title, "Notes": contact.notes}
        for index, email in enumerate(contact.emails[1:], start=2):
            row[f"E-mail {index} Address"] = email
        for index, phone in enumerate(contact.phones[1:], start=2):
            row[f"Phone {index}"] = phone
        rows.append(row)
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8-sig")
    return Path(path)


def export_vcf(contacts: list[Contact], path: str | Path) -> Path:
    cards: list[str] = []
    for contact in contacts:
        card = vobject.vCard()
        card.add("n").value = vobject.vcard.Name(family=contact.last_name, given=contact.first_name)
        card.add("fn").value = contact.full_name or (contact.emails[0] if contact.emails else "Sin nombre")
        for email in contact.emails:
            card.add("email").value = email
        for phone in contact.phones:
            card.add("tel").value = phone
        if contact.company:
            card.add("org").value = [contact.company]
        if contact.job_title:
            card.add("title").value = contact.job_title
        if contact.notes:
            card.add("note").value = contact.notes
        cards.append(card.serialize())
    Path(path).write_text("".join(cards), encoding="utf-8")
    return Path(path)
