"""Agrupación de contactos duplicados con Union-Find y RapidFuzz."""

from __future__ import annotations

from collections import defaultdict

from rapidfuzz.fuzz import ratio

from .models import Contact
from .normalization import normalize_contact, unique


class UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, node: int) -> int:
        while self.parent[node] != node:
            self.parent[node] = self.parent[self.parent[node]]
            node = self.parent[node]
        return node

    def union(self, left: int, right: int) -> None:
        left, right = self.find(left), self.find(right)
        if left == right:
            return
        if self.rank[left] < self.rank[right]:
            left, right = right, left
        self.parent[right] = left
        if self.rank[left] == self.rank[right]:
            self.rank[left] += 1


def _name_score(left: Contact, right: Contact) -> float:
    if not left.full_name or not right.full_name:
        return 0.0
    return ratio(left.full_name.casefold(), right.full_name.casefold())


def _merge(contacts: list[Contact]) -> Contact:
    best = max(contacts, key=lambda contact: sum(bool(value) for value in contact.as_dict().values()))
    return Contact(
        first_name=best.first_name,
        last_name=best.last_name,
        emails=unique([email for contact in contacts for email in contact.emails]),
        phones=unique([phone for contact in contacts for phone in contact.phones]),
        company=next((contact.company for contact in contacts if contact.company), ""),
        job_title=next((contact.job_title for contact in contacts if contact.job_title), ""),
        notes=" | ".join(unique([contact.notes for contact in contacts if contact.notes])),
        source="; ".join(unique([contact.source for contact in contacts if contact.source])),
    )


def deduplicate(contacts: list[Contact], threshold: float = 90.0) -> tuple[list[Contact], list[list[int]]]:
    """Consolida duplicados y devuelve los grupos de índices originales.

    Un email o teléfono común une contactos de forma inequívoca. Para contactos
    sin dato común se exige similitud de nombre igual o superior al umbral.
    """
    normalized = [normalize_contact(contact) for contact in contacts]
    union_find = UnionFind(len(normalized))
    keys: dict[str, int] = {}
    for index, contact in enumerate(normalized):
        for value in [*contact.emails, *contact.phones]:
            key = value.casefold()
            if key in keys:
                union_find.union(index, keys[key])
            else:
                keys[key] = index
    for left in range(len(normalized)):
        for right in range(left + 1, len(normalized)):
            if _name_score(normalized[left], normalized[right]) >= threshold:
                union_find.union(left, right)
    groups: dict[int, list[int]] = defaultdict(list)
    for index in range(len(normalized)):
        groups[union_find.find(index)].append(index)
    grouped_indices = list(groups.values())
    return [_merge([normalized[index] for index in group]) for group in grouped_indices], grouped_indices
