import os
import sqlite3
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import auth, database
from .middleware import failure, trace
from .schemas import ApiError, Borrower, BorrowerInput, BorrowerSummary


@asynccontextmanager
async def lifespan(app):
    database.initialize()
    yield


app = FastAPI(title="AssetDesk • Người mượn", version="1.2.0", lifespan=lifespan)
app.middleware("http")(trace)
PATH = "/api/v1/borrowers"


def errors(*statuses):
    return {s: {"model": ApiError} for s in (*statuses, 500)}


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    field = ".".join(map(str, exc.errors()[0]["loc"]))
    return failure(request, 400, "INVALID_INPUT", f"Dữ liệu không hợp lệ tại {field}")


@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    detail = exc.detail if isinstance(exc.detail, tuple) else ("HTTP_ERROR", str(exc.detail))
    return failure(request, exc.status_code, *detail, headers=exc.headers)


@app.get("/health", dependencies=[Depends(auth.member)], responses=errors(401, 503))
def health() -> dict[str, Literal["ok"]]:
    try:
        with database.connect() as db:
            db.execute("SELECT id FROM borrowers LIMIT 1")
    except sqlite3.Error:
        raise HTTPException(503, ("SERVICE_UNAVAILABLE", "Không truy cập được dữ liệu"))
    return {"status": "ok"}


@app.get(PATH, summary="Danh sách (D5, D2)", dependencies=[Depends(auth.allow("D5"))], responses=errors(401, 403))
def borrowers() -> list[Borrower]:
    with database.connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM borrowers ORDER BY id")]


@app.get(PATH + "/{id}", summary="Chi tiết (D4, D2)", dependencies=[Depends(auth.allow("D4"))], responses=errors(400, 401, 403, 404))
def lookup(id: int) -> BorrowerSummary:
    with database.connect() as db:
        row = db.execute("SELECT id, full_name FROM borrowers WHERE id=?", (str(id),)).fetchone()
    if not row:
        raise HTTPException(404, ("BORROWER_NOT_FOUND", "Không tìm thấy người mượn"))
    return dict(row)


@app.post(PATH, summary="Tạo người mượn (D2)", status_code=201, dependencies=[Depends(auth.allow())], responses=errors(400, 401, 403, 409))
def create(body: BorrowerInput) -> Borrower:
    try:
        with database.connect() as db:
            cur = db.execute("""INSERT INTO borrowers(student_code,full_name,class_name,email)
                                VALUES (:student_code,:full_name,:class_name,:email)""", body.model_dump())
            return Borrower(id=cur.lastrowid, **body.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(409, ("DUPLICATE_STUDENT_CODE", "Mã sinh viên đã tồn tại"))


@app.get("/demo/downstream", dependencies=[Depends(auth.member)], responses=errors(401, 503))
def downstream(request: Request):
    base = os.getenv("DEPENDENCY_URL")
    if not base:
        raise HTTPException(503, ("NOT_CONFIGURED", "Chưa cấu hình DEPENDENCY_URL"))
    try:
        headers = {"X-Request-Id": request.state.rid}
        if token := os.getenv("DEPENDENCY_TOKEN"):
            headers["Authorization"] = "Bearer " + token
        result = httpx.get(base.rstrip("/") + os.getenv("DEPENDENCY_PATH", "/health"),
                           headers=headers, timeout=3, trust_env=False)
        result.raise_for_status()
        return {"status": "ok", "downstreamStatus": result.status_code}
    except httpx.HTTPError:
        raise HTTPException(503, ("DOWNSTREAM_UNAVAILABLE", "BE trung gian không gọi được dịch vụ phụ thuộc"))


original_schema = app.openapi


def contract():
    schema = original_schema()
    for path in schema["paths"].values():
        for operation in path.values():
            operation["parameters"] = [p for p in operation.get("parameters", []) if p["in"] != "header"]
            operation["parameters"].append({"name": "X-Request-Id", "in": "header",
                "schema": {"type": "string", "pattern": "^[a-zA-Z0-9._-]{1,100}$"},
                "description": "Tự sinh nếu thiếu hoặc sai định dạng"})
            operation["responses"].pop("422", None)
            for response in operation["responses"].values():
                response["headers"] = {"X-Request-Id": {"schema": {"type": "string"}}}
    return schema


app.openapi = contract
