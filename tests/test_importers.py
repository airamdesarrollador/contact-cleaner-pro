import zipfile

from contact_cleaner.importers import contacts_from_path


def test_imports_csv_with_semicolon_and_utf8(tmp_path):
    file_path = tmp_path / "contacts.csv"
    file_path.write_text("First Name;Last Name;E-mail 1 - Value;Phone 1 - Value\nAna;López;ANA@EXAMPLE.COM;+34 600 123 123\n", encoding="utf-8")
    contacts = contacts_from_path(file_path)
    assert len(contacts) == 1
    assert contacts[0].full_name == "Ana López"
    assert contacts[0].emails == ["ANA@EXAMPLE.COM"]


def test_imports_contacts_from_zip(tmp_path):
    archive_path = tmp_path / "backup.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("export/contacts.csv", "Name,Email\nLuis Ruiz,luis@example.com\n")
    contacts = contacts_from_path(archive_path)
    assert len(contacts) == 1
    assert contacts[0].emails == ["luis@example.com"]


def test_imports_vcard(tmp_path):
    file_path = tmp_path / "contacts.vcf"
    file_path.write_text("BEGIN:VCARD\nVERSION:3.0\nN:López;Ana;;;\nFN:Ana López\nEMAIL:ana@example.com\nEND:VCARD\n", encoding="utf-8")
    contacts = contacts_from_path(file_path)
    assert len(contacts) == 1
    assert contacts[0].full_name == "Ana López"
