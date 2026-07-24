"""Build a distributable Linux release package for Contact Cleaner Pro."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
APP_NAME = "ContactCleanerPro"
PACKAGE_NAME = f"contact-cleaner-pro-{VERSION}-linux-x86_64"
RELEASE_DIR = ROOT / "release"
PACKAGE_DIR = RELEASE_DIR / PACKAGE_NAME
ARCHIVE = RELEASE_DIR / f"{PACKAGE_NAME}.tar.gz"


def run(command: list[str]) -> None:
    subprocess.run(command, cwd=ROOT, check=True)


def write_checksum(path: Path) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8")


def main() -> None:
    run([
        "python",
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name",
        APP_NAME,
        "--windowed",
        "--onefile",
        "src/contact_cleaner/app.py",
    ])

    if PACKAGE_DIR.exists():
        shutil.rmtree(PACKAGE_DIR)
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)

    shutil.copy2(ROOT / "dist" / APP_NAME, PACKAGE_DIR / APP_NAME)
    shutil.copy2(ROOT / "README.md", PACKAGE_DIR / "README.md")
    shutil.copy2(ROOT / "LICENSE", PACKAGE_DIR / "LICENSE")
    (PACKAGE_DIR / "INSTRUCCIONES.txt").write_text(
        "Contact Cleaner Pro 0.1.0 - Linux x86_64\n\n"
        "Uso:\n"
        "1. Descomprime este paquete.\n"
        "2. En Linux, ejecuta: ./ContactCleanerPro\n"
        "3. Importa archivos CSV, VCF o ZIP desde la interfaz.\n"
        "4. Exporta los contactos limpios a Excel, CSV de Google/Outlook o VCF.\n\n"
        "Notas:\n"
        "- Este ejecutable fue generado en Linux x86_64 y está listo para usarse en sistemas Linux compatibles.\n"
        "- En servidores o entornos sin pantalla gráfica puede requerir un entorno de escritorio/X11.\n",
        encoding="utf-8",
    )

    if ARCHIVE.exists():
        ARCHIVE.unlink()
    checksum = ARCHIVE.with_suffix(ARCHIVE.suffix + ".sha256")
    if checksum.exists():
        checksum.unlink()

    with tarfile.open(ARCHIVE, "w:gz") as tar:
        tar.add(PACKAGE_DIR, arcname=PACKAGE_NAME)
    write_checksum(ARCHIVE)
    print(f"Release listo: {ARCHIVE}")


if __name__ == "__main__":
    main()
