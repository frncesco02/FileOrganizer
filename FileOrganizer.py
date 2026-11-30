"""
File Organizer (Windows 11)

Dato il percorso di una cartella, sposta i file nelle sottocartelle
exe, pdf, powerpoint, word, excel in base all'estensione.

Uso:
    python file_organizer.py "C:\\Users\\Nome\\Downloads"
    python file_organizer.py            (se non passi il percorso, si apre la selezione cartella)
"""

import shutil
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

# Categorie -> estensioni (minuscole, con il punto).
# Per aggiungere una categoria basta aggiungere una voce a questo dizionario.
CATEGORIES = {
    "immagini": {".png", ".jpg", ".gif", ".jpeg", ".webp", ".bmp", ".jp2", ".svg", ".esp"},
    "exe": {".exe"},
    "pdf": {".pdf"},
    "powerpoint": {".ppt", ".pptx", ".pps", ".ppsx"},
    "word": {".doc", ".docx"},
    "excel": {".xls", ".xlsx", ".xlsm", ".xlsb", ".csv"},
}

# Mappa inversa: estensione -> categoria
Extention_TO_CATEGORY = {ext: cat for cat, exts in CATEGORIES.items() for ext in exts}


def unique_destination(dest_dir: Path, name: str) -> Path:
    """Evita di sovrascrivere file omonimi aggiungendo un suffisso _1, _2, ..."""
    candidate = dest_dir / name
    if not candidate.exists():
        return candidate
    stem, suffix = Path(name).stem, Path(name).suffix
    i = 1
    while True:
        candidate = dest_dir / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def organize(folder: Path) -> int:
    """Sposta i file della cartella (non ricorsivo) e restituisce quanti ne ha spostati."""
    moved = 0
    script_path = Path(__file__).resolve()

    for item in folder.iterdir():
        if not item.is_file():
            continue  # ignora sottocartelle
        if item.resolve() == script_path:
            continue  # non spostare lo script stesso

        category = Extention_TO_CATEGORY.get(item.suffix.lower())
        if category is None:
            continue  # estensione non gestita: il file resta dov'e

        dest_dir = folder / category
        dest_dir.mkdir(exist_ok=True)

        try:
            shutil.move(str(item), str(unique_destination(dest_dir, item.name)))
            moved += 1
        except (PermissionError, OSError) as exc:
            # File in uso o bloccato: lo salta e continua con gli altri
            print(f"Impossibile spostare '{item.name}': {exc}")

    return moved


def main() -> None:
    root = tk.Tk()
    root.withdraw()  # nasconde la finestra principale, servono solo i dialoghi
    root.attributes("-topmost", True)

    # 1) Percorso da argomento oppure selezione tramite finestra
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
    else:
        selected = filedialog.askdirectory(title="Seleziona la cartella da organizzare")
        if not selected:
            return
        folder = Path(selected)

    if not folder.is_dir():
        messagebox.showerror("Errore", f"Il percorso non e una cartella valida:\n{folder}")
        return

    # 2) Dialogo di conferma
    answer = messagebox.askyesno(
        "File Organizer",
        f"Vuoi lanciare l'organizer sulla cartella?\n\n{folder}",
    )
    if not answer:
        return

    # 3) Organizzazione
    moved = organize(folder)

    # 4) Risultato: il dialogo resta aperto finche l'utente non lo chiude
    messagebox.showinfo(
        "File Organizer",
        f"Operazione completata.\n\nFile spostati: {moved}",
    )


if __name__ == "__main__":
    main()