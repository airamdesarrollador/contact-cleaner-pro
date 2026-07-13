from contact_cleaner.deduplication import deduplicate
from contact_cleaner.models import Contact


def test_merges_contacts_with_shared_email():
    contacts = [
        Contact(first_name="Ana", last_name="López", emails=["ana@example.com"]),
        Contact(first_name="Ana María", last_name="López", emails=["ANA@example.com"], phones=["+34 600 123 123"]),
    ]
    merged, groups = deduplicate(contacts)
    assert len(merged) == 1
    assert groups == [[0, 1]]
    assert merged[0].phones == ["+34600123123"]


def test_merges_highly_similar_names_without_identifiers():
    merged, _ = deduplicate([Contact(first_name="Marta", last_name="Gómez"), Contact(first_name="Marta", last_name="Gomez")])
    assert len(merged) == 1
