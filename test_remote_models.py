from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import httpx

from services import remote_models as remote


class DownloadTests(TestCase):
    def test_redirect_and_corruption(self):
        content = b"fixture"
        digest = sha256(content).hexdigest()
        with TemporaryDirectory() as root:
            dest = Path(root) / "sample.joblib"

            def respond(req):
                if req.url.host == "api.github.com":
                    self.assertEqual(req.headers["Authorization"], "Bearer test")
                    if req.url.path.endswith("research-v1"):
                        return httpx.Response(200, json={"assets": [{
                            "name": dest.name, "digest": "sha256:"+digest, "id": 1,
                            "size": len(content)}]})
                    return httpx.Response(302, headers={"location": "https://other.test/asset"})
                self.assertNotIn("Authorization", req.headers)
                return httpx.Response(200, content=payload)

            for payload in (content, b"damaged", b"too long"):
                client = httpx.Client(transport=httpx.MockTransport(respond))
                with patch.object(remote.httpx, "Client", return_value=client):
                    if payload == content:
                        remote.install(dest, digest, "test")
                    else:
                        with self.assertRaises(RuntimeError):
                            remote.install(dest, digest, "test")
                self.assertEqual(dest.read_bytes(), content)
                self.assertEqual(list(dest.parent.iterdir()), [dest])
