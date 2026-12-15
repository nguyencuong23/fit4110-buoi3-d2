import json
import secrets
from pathlib import Path

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer

bearer = HTTPBearer(auto_error=False, description="D4: chi tiết. D5: danh sách. D2: toàn quyền.")
file = Path(__file__).resolve().parents[1] / "postman" / "environment.json"
groups = ("D2", "D4", "D5")
if not file.exists():
    values = [{"key": "baseUrl", "value": "http://127.0.0.1:8000", "enabled": True}]
    for group in groups:
        values.append({"key": "TOKEN_" + group, "value": secrets.token_urlsafe(32), "enabled": True})
    with file.open("x", encoding="utf8") as f:
        json.dump({"name": "D2 private", "values": values, "_postman_variable_scope": "environment"}, f, indent=2)

env = {v["key"]: v["value"] for v in json.loads(file.read_text(encoding="utf8"))["values"]}
roles = {env["TOKEN_" + g]: g for g in groups}
if len(roles) != len(groups) or not all(roles):
    raise ValueError("Cần ba token riêng, không để trống")


def member(request: Request, credentials=Depends(bearer)):
    group = roles.get(credentials.credentials) if credentials else None
    if not group:
        raise HTTPException(401, ("UNAUTHORIZED", "Thiếu hoặc sai Bearer token"),
                            headers={"WWW-Authenticate": "Bearer"})
    request.state.group = group
    return group


def allow(*groups):
    def check(group=Depends(member)):
        if group != "D2" and group not in groups:
            raise HTTPException(403, ("FORBIDDEN", "Nhóm không có quyền thực hiện thao tác này"))
    return check
