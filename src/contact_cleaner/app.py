"""Interfaz de escritorio de Contact Cleaner Pro."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from .deduplication import deduplicate
from .exporters import export_excel, export_google_csv, export_outlook_csv, export_report, export_vcf
from .importers import contacts_from_path
from .models import Contact
from .normalization import normalize_contact


class ContactCleanerApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Contact Cleaner Pro")
        self.geometry("1100x700")
        self.minsize(850, 560)
        self.contacts: list[Contact] = []
        self.groups: list[list[int]] = []
        self.original_count = 0
        self._build()

    def _build(self) -> None:
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Contact Cleaner Pro", font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", padx=28, pady=(20, 2))
        self.status = ctk.CTkLabel(header, text="Importa CSV, VCF o ZIP para empezar", text_color=("#52616B", "#A7B6C2"))
        self.status.pack(anchor="w", padx=28, pady=(0, 18))
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=28, pady=20)
        ctk.CTkButton(actions, text="Importar archivos", command=self.import_files).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Normalizar y deduplicar", command=self.clean_contacts).pack(side="left", padx=10)
        ctk.CTkButton(actions, text="Exportar", command=self.export_contacts).pack(side="left", padx=10)
        self.summary = ctk.CTkLabel(actions, text="0 contactos", font=ctk.CTkFont(weight="bold"))
        self.summary.pack(side="right")
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=28, pady=(0, 28))
        columns = ("nombre", "emails", "telefonos", "empresa", "origen")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        for key, title, width in (("nombre", "Nombre", 220), ("emails", "Emails", 250), ("telefonos", "Teléfonos", 160), ("empresa", "Empresa", 170), ("origen", "Origen", 180)):
            self.table.heading(key, text=title)
            self.table.column(key, width=width, anchor="w")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)
        scroll.pack(side="right", fill="y", padx=(0, 12), pady=12)

    def _refresh(self) -> None:
        self.table.delete(*self.table.get_children())
        for contact in self.contacts:
            self.table.insert("", "end", values=(contact.full_name, "; ".join(contact.emails), "; ".join(contact.phones), contact.company, contact.source))
        self.summary.configure(text=f"{len(self.contacts)} contactos")

    def import_files(self) -> None:
        paths = filedialog.askopenfilenames(title="Selecciona contactos", filetypes=[("Contactos", "*.csv *.vcf *.zip"), ("Todos", "*.*")])
        if not paths:
            return
        imported: list[Contact] = []
        errors: list[str] = []
        for path in paths:
            try:
                imported.extend(contacts_from_path(path))
            except Exception as error:
                errors.append(f"{Path(path).name}: {error}")
        self.contacts.extend(imported)
        self.original_count = len(self.contacts)
        self.groups = []
        self._refresh()
        self.status.configure(text=f"{len(imported)} contactos importados de {len(paths)} archivo(s)")
        if errors:
            messagebox.showwarning("Algunos archivos no se importaron", "\n".join(errors))

    def clean_contacts(self) -> None:
        if not self.contacts:
            messagebox.showinfo("Sin contactos", "Importa al menos un archivo antes de limpiar.")
            return
        self.original_count = len(self.contacts)
        self.contacts, self.groups = deduplicate(self.contacts)
        self._refresh()
        merged = self.original_count - len(self.contacts)
        self.status.configure(text=f"Limpieza completada: {merged} duplicado(s) fusionado(s)")

    def export_contacts(self) -> None:
        if not self.contacts:
            messagebox.showinfo("Sin contactos", "No hay contactos para exportar.")
            return
        path = filedialog.asksaveasfilename(title="Exportar contactos", defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx"), ("Google Contacts CSV", "*.csv"), ("Outlook CSV", "*.csv"), ("vCard", "*.vcf")])
        if not path:
            return
        output = Path(path)
        try:
            if output.suffix.lower() == ".xlsx":
                export_excel(self.contacts, output)
                export_report(self.original_count or len(self.contacts), self.contacts, self.groups or [[index] for index in range(len(self.contacts))], output.with_name(f"{output.stem}_informe.xlsx"))
            elif output.suffix.lower() == ".vcf":
                export_vcf(self.contacts, output)
            else:
                format_name = messagebox.askyesno("Formato CSV", "¿Exportar en formato Google Contacts?\nSelecciona No para Outlook.")
                (export_google_csv if format_name else export_outlook_csv)(self.contacts, output)
            self.status.configure(text=f"Exportación guardada en {output.name}")
        except Exception as error:
            messagebox.showerror("Error al exportar", str(error))


def main() -> None:
    ContactCleanerApp().mainloop()


if __name__ == "__main__":
    main()
