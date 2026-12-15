import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from uuid import uuid4
import httpx


def fetch(service):
    url = os.getenv(service + "_URL", "")
    path = os.getenv(service + "_PATH", "")
    if not url or not path:
        return "Chưa cấu hình URL và PATH"
    for attempt in range(2):
        rid = uuid4().hex
        headers = {"X-Request-Id": rid}
        if token := os.getenv(service + "_TOKEN"):
            headers["Authorization"] = "Bearer " + token
        try:
            r = httpx.get(url.rstrip("/") + "/" + path.lstrip("/"), headers=headers,
                          timeout=4, trust_env=False)
            if r.status_code == 503 and not attempt:
                continue
            return f"{rid} HTTP {r.status_code} {r.text}"
        except httpx.TimeoutException:
            if attempt:
                return f"{rid} Hết thời gian chờ"
        except (httpx.HTTPError, httpx.InvalidURL) as exc:
            return f"{rid} Không gọi được dịch vụ ({type(exc).__name__})"


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        jobs = {pool.submit(fetch, s): s for s in ("SERVICE1", "SERVICE2")}
        for job in as_completed(jobs):
            print(jobs[job], job.result(), flush=True)
