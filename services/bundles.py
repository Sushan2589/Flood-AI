"""Only the four owner-supplied, reviewed snapshots are allowed to run."""
import hashlib
import io
import os
from functools import lru_cache
from pathlib import Path
from threading import RLock

PINS = {
    "karnali": "b5cda90cc5fbca7e71634eb19cbc33d2b7cb1173f09282a0a8aa6289d8520f45",
    "koshi": "8d0fc20d40aad708608ef0920033381b3bdf7b832af35197d4f1971a1f4c168d",
    "narayani": "bb85c33c729b8d051b6172de1ae2ba5a710cfb5d7e9f09769d171b6aad2cec88",
    "tamakoshi": "10f5067030272dc784c836c373582c92e51d85f15b10d01ed6566c84c2914bdf",
}
LOCK = RLock()


def path_for(key):
    if key not in PINS:
        raise ValueError("Unknown river")
    root = Path(os.getenv("FLOODAI_MODEL_DIR") or Path(__file__).resolve().parents[1] / "models")
    return root / f"{key}_bundle.joblib"


def load(key):
    path = path_for(key)
    with LOCK:
        if not path.exists() and os.getenv("FLOODAI_MODEL_TOKEN"):
            from services.remote_models import install
            install(path, PINS[key], os.environ["FLOODAI_MODEL_TOKEN"])
        return _read(key, path, path.stat().st_mtime_ns)


@lru_cache(maxsize=1)
def _read(key, path, modified):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[key]:
        raise ValueError("Unrecognized model file")
    import joblib
    bundle = joblib.load(io.BytesIO(raw))
    if bundle["basin_key"] != key:
        raise ValueError("Basin mismatch")
    return bundle
