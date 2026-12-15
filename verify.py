"""Run collection against a temporary local server and database."""
import json
import os
import socket
import tempfile
import threading
import time
from pathlib import Path
from uuid import uuid4

import httpx
import uvicorn
import yaml
from src.main import app
from src.auth import env


def verify(port):
    base = f"http://127.0.0.1:{port}"
    output = []
    collection = json.loads(Path("postman/collection.json").read_text(encoding="utf8"))
    with httpx.Client(base_url=base, trust_env=False) as client:
        assert client.get("/openapi.json").json() == yaml.safe_load(Path("openapi.yaml").read_text(encoding="utf8"))
        for i, item in enumerate(collection["item"], 1):
            req = item["request"]
            rid = f"local-{i:02}-{uuid4().hex[:8]}"
            path = req["url"]["raw"].replace("{{baseUrl}}", "")
            headers = {"X-Request-Id": rid}
            if req["auth"]["type"] == "bearer":
                key = req["auth"]["bearer"][0]["value"].strip("{}")
                headers["Authorization"] = "Bearer " + env.get(key, key)
            data = json.loads(req["body"]["raw"].replace("{{$guid}}", uuid4().hex)) if "body" in req else None
            r = client.request(req["method"], path, headers=headers, json=data)
            assert r.status_code == int(item["name"][:3]), r.text
            assert r.headers["X-Request-Id"] == rid
            if r.is_error:
                assert r.json()["requestId"] == rid
                assert r.json()["code"] == r.json()["error"]
            if r.status_code == 201:
                assert client.get(f"/api/v1/borrowers/{r.json()['id']}", headers={"Authorization":"Bearer " + env["TOKEN_D4"]}).json()["full_name"] == data["full_name"]
            if i == 2:
                assert r.json() == {"id":1, "full_name":"Người mượn mẫu 1"}
            output.append(dict(case=item["name"], method=req["method"], url=str(r.url), status=r.status_code,
                               requestId=rid, response=r.json()))
    return output


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, socket.socket() as sock:
        os.environ["ASSET_DB"] = str(Path(folder) / "test.db")
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(.05)
            results = verify(sock.getsockname()[1])
            Path("evidence").mkdir(exist_ok=True)
            file = Path("evidence") / f"local-{results[0]['requestId'][-8:]}.json"
            file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")
            print(file)
        finally:
            server.should_exit = True
            thread.join(5)
