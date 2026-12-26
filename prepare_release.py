"""Build a private portable zip using an explicit allowlist, never a repository copy."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from release_check import check
from services import ensemble
from services.comparison import ROOT

BASE = Path(__file__).resolve().parent


def release_files():
    for name in ("Dockerfile", ".dockerignore", "compose.yaml", "requirements.txt",
                 "packages.txt", ".streamlit/config.toml", "assets/style.css", "assets/nepal.json", "assets/terrain.webp"):
        yield BASE/name, name
    for folder in (BASE/"views", BASE/"services", BASE):
        for path in sorted(folder.glob("*.py")):
            if not path.name.startswith("test"):
                yield path, path.relative_to(BASE).as_posix()
    yield ensemble.artifact(), "models/"+ensemble.FILENAME
    for file in ("candidates.joblib", "holdout.csv"):
        yield ROOT/file, "models/phase11b/"+file


if __name__ == "__main__":
    check()
    destination = BASE/"artifacts"/"flood-ai-private.zip"
    destination.parent.mkdir(exist_ok=True)
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as package:
        for path, name in release_files():
            package.write(path, name)
    print(destination)
