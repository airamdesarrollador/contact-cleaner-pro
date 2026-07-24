# Contact Cleaner Pro

Aplicación de escritorio para importar, limpiar, deduplicar y exportar contactos
de Google Contacts, Outlook, iCloud, Android y archivos CSV/VCF. Conserva y
consolida la información útil de cada registro en vez de eliminarla.

## Capacidades

- Importación automática de CSV, VCF y copias ZIP completas.
- Detección de codificación, separador CSV y campos habituales de cada plataforma.
- Normalización de nombres, emails, teléfonos internacionales y texto mal codificado.
- Detección inteligente de duplicados con RapidFuzz y agrupación Union-Find.
- Exportación a Excel, Google Contacts CSV, Outlook CSV y vCard/VCF.
- Informe Excel independiente con métricas de importación y consolidación.
- Interfaz moderna de escritorio creada con CustomTkinter.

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
Al exportar a Excel se genera además un archivo `*_informe.xlsx` con las métricas
de consolidación.

## Arquitectura

El paquete se divide en importadores, normalización, deduplicación, exportadores
y la capa de interfaz. Esto permite reutilizar el motor en automatizaciones Python
sin depender de la aplicación gráfica.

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

## Generar un release Linux listo para usar

Los artefactos binarios no se versionan en el repositorio porque la plataforma de
pull requests no los admite. Para crear localmente el paquete final Linux x86_64
con el ejecutable, instrucciones y checksum SHA-256, ejecuta:

```bash
python scripts/build_release.py
```

El comando genera estos archivos en `release/`:

- `contact-cleaner-pro-0.1.0-linux-x86_64.tar.gz`
- `contact-cleaner-pro-0.1.0-linux-x86_64.tar.gz.sha256`
- `contact-cleaner-pro-0.1.0-linux-x86_64/ContactCleanerPro`

Para usar la aplicación final después de generar el release:

```bash
tar -xzf release/contact-cleaner-pro-0.1.0-linux-x86_64.tar.gz
cd contact-cleaner-pro-0.1.0-linux-x86_64
./ContactCleanerPro
```
