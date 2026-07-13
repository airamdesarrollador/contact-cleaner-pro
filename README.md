# Contact Cleaner Pro

Aplicación de escritorio para importar, limpiar, deduplicar y exportar contactos
de Google Contacts, Outlook, iCloud, Android y archivos CSV/VCF.

## Instalación

Requiere Python 3.12 o superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Uso

```bash
contact-cleaner-pro
```

Importa uno o varios archivos (CSV, VCF o ZIP), revisa los contactos detectados,
ejecuta la deduplicación y exporta a Excel, Google Contacts CSV, Outlook CSV o VCF.

## Desarrollo

```bash
pytest
```

La detección de duplicados combina coincidencias exactas de email/teléfono y
similitud de nombres mediante RapidFuzz. No se elimina ningún registro de origen:
cada grupo se consolida en un contacto con los datos más completos disponibles.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
Herramienta para organizar los contactos. Elimina duplicados, organiza, redistribuye los contactos existentes
