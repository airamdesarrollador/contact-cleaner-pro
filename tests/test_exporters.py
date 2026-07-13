from contact_cleaner.exporters import export_excel, export_vcf
from contact_cleaner.models import Contact


def test_exports_excel_and_vcard(tmp_path):
    contacts = [Contact(first_name="Ana", last_name="López", emails=["ana@example.com"])]
    spreadsheet = export_excel(contacts, tmp_path / "contacts.xlsx")
    vcard = export_vcf(contacts, tmp_path / "contacts.vcf")
    assert spreadsheet.exists() and spreadsheet.stat().st_size > 0
    assert "BEGIN:VCARD" in vcard.read_text(encoding="utf-8")
