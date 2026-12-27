"""Download owner-pinned release assets only. Nothing is served from this directory."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

import httpx

REPO = "https://api.github.com/repos/Sushan2589/Flood-AI-models"
LIMIT = 32 * 1024 * 1024


def install(destination: Path, expected: str, token: str):
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"}
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with httpx.Client(timeout=45, follow_redirects=False) as client:
            release = client.get(REPO + "/releases/tags/research-v1", headers=headers)
            release.raise_for_status()
            asset, = [entry for entry in release.json()["assets"] if entry["name"] == destination.name]
            if asset["digest"] != "sha256:" + expected or not 0 < asset["size"] <= LIMIT:
                raise ValueError("Invalid model release metadata")
            url = REPO + "/releases/assets/" + str(int(asset["id"]))
            headers["Accept"] = "application/octet-stream"
            # httpx removes Authorization when following a cross-origin redirect.
            with client.stream("GET", url, headers=headers, follow_redirects=True) as response:
                response.raise_for_status()
                digest = hashlib.sha256()
                with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
                    temp = Path(output.name)
                    for chunk in response.iter_bytes(1024 * 128):
                        if output.tell() + len(chunk) > asset["size"]:
                            raise ValueError("Unexpected model size")
                        digest.update(chunk)
                        output.write(chunk)
            if digest.hexdigest() != expected:
                raise ValueError("Invalid model download")
            temp.replace(destination)
    except (httpx.HTTPError, KeyError, OSError, ValueError, TypeError):
        # Provider exceptions can contain temporary signed URLs.
        raise RuntimeError("Model download failed. Check private release access and network.") from None
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
