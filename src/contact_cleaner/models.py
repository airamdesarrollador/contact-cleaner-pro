"""Modelo de datos independiente del formato de importación."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Contact:
    first_name: str = ""
    last_name: str = ""
    emails: list[str] = field(default_factory=list)
    phones: list[str] = field(default_factory=list)
    company: str = ""
    job_title: str = ""
    notes: str = ""
    source: str = ""

    @property
    def full_name(self) -> str:
        return " ".join(part for part in (self.first_name, self.last_name) if part).strip()

    def as_dict(self) -> dict[str, str]:
        return {
            "Nombre": self.first_name,
            "Apellidos": self.last_name,
            "Nombre completo": self.full_name,
            "Emails": "; ".join(self.emails),
            "Teléfonos": "; ".join(self.phones),
            "Empresa": self.company,
            "Cargo": self.job_title,
            "Notas": self.notes,
            "Origen": self.source,
        }
