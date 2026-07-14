from contact_cleaner.models import Contact
from contact_cleaner.normalization import normalize_contact, normalize_phone


def test_normalizes_common_contact_fields():
    contact = Contact(first_name="  josÉ  ", last_name="gARCÍA", emails=[" José@EXAMPLE.COM "], phones=["+34 600 123 123"])
    result = normalize_contact(contact)
    assert result.first_name == "José"
    assert result.last_name == "García"
    assert result.emails == ["josé@example.com"]
    assert result.phones == ["+34600123123"]


def test_keeps_unparseable_phone_digits():
    assert normalize_phone("ext. 123") == "123"
