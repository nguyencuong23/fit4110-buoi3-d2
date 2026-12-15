import re
from uuid import uuid4
from fastapi.responses import JSONResponse


def failure(request, status, code, message, headers=None):
    return JSONResponse({"error": code, "code": code, "message": message,
                         "requestId": request.state.rid}, status, headers=headers)


async def trace(request, call_next):
    rid = request.headers.get("X-Request-Id", "")
    request.state.rid = rid if re.fullmatch(r"[a-zA-Z0-9._-]{1,100}", rid) else uuid4().hex
    try:
        response = await call_next(request)
    except Exception as exc:
        print(f"requestId={request.state.rid} exception={type(exc).__name__}", flush=True)
        response = failure(request, 500, "INTERNAL_SERVER_ERROR", "Lỗi nội bộ máy chủ")
    response.headers["X-Request-Id"] = request.state.rid
    print(f"requestId={request.state.rid} group={getattr(request.state, 'group', '-')} {request.method} {request.url.path!r} {response.status_code}", flush=True)
    return response
