import pandas as pd

from contact_cleaner.exporters import export_google_csv, export_report, export_vcf, export_excel
from contact_cleaner.models import Contact


def test_exports_excel_and_vcard(tmp_path):
    contacts = [Contact(first_name="Ana", last_name="López", emails=["ana@example.com"])]
    spreadsheet = export_excel(contacts, tmp_path / "contacts.xlsx")
    vcard = export_vcf(contacts, tmp_path / "contacts.vcf")
    assert spreadsheet.exists() and spreadsheet.stat().st_size > 0
    assert "BEGIN:VCARD" in vcard.read_text(encoding="utf-8")


def test_exports_all_google_contact_channels_and_report(tmp_path):
    contacts = [Contact(first_name="Ana", emails=["ana@example.com", "ana@work.example"], phones=["+34600123123", "+34600123124"])]
    google = export_google_csv(contacts, tmp_path / "google.csv")
    report = export_report(2, contacts, [[0, 1]], tmp_path / "report.xlsx")
    frame = pd.read_csv(google, encoding="utf-8-sig", dtype=str)
    assert frame.loc[0, "E-mail 2 - Value"] == "ana@work.example"
    assert frame.loc[0, "Phone 2 - Value"] == "+34600123124"
    assert {"Resumen", "Contactos limpios", "Grupos"} == set(pd.ExcelFile(report).sheet_names)
