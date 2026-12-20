"""Execute every notebook in a fresh kernel without altering the sources."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient


def main():
    folder = Path(__file__).resolve().parents[1] / "notebooks"
    for path in sorted(folder.glob("*.ipynb")):
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        NotebookClient(book, timeout=180, kernel_name="python3").execute(cwd=str(folder))
        print(path.name, "passed", flush=True)


if __name__ == "__main__":
    main()
