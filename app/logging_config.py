import sys
import json
import uuid
from loguru import logger
from app.config import settings

SENSITIVE_HEADERS = {"authorization", "cookie", "set-cookie", "x-api-key"}
SENSITIVE_BODY_FIELDS = {"password", "token", "refresh_token", "secret"}


def mask_sensitive_data(data: dict, mask: str = "***") -> dict:
    if not isinstance(data, dict):
        return data
    result = {}
    for key, value in data.items():
        key_lower = key.lower()
        if key_lower in SENSITIVE_BODY_FIELDS:
            result[key] = mask
        elif isinstance(value, dict):
            result[key] = mask_sensitive_data(value, mask)
        elif isinstance(value, list):
            result[key] = [mask_sensitive_data(
                v, mask) if isinstance(v, dict) else v for v in value]
        else:
            result[key] = value
    return result


def mask_headers(headers: dict) -> dict:
    masked = {}
    for key, value in headers.items():
        if key.lower() in SENSITIVE_HEADERS:
            masked[key] = "***"
        else:
            masked[key] = value
    return masked


async def get_request_body(request, max_bytes: int = 2048):
    try:
        body = await request.body()
        if len(body) > max_bytes:
            return f"[TRUNCATED] {body[:max_bytes].decode('utf-8', errors='replace')}"
        return body.decode('utf-8', errors='replace')
    except Exception:
        return "[UNABLE TO READ BODY]"


def setup_logging():
    logger.remove()
    logger.add(settings.log_file, rotation="10 MB", retention="7 days",
               compression="gz", serialize=True, level="ERROR", enqueue=True)
    logger.add(sys.stdout, format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {message}",
               level=settings.log_level, colorize=True)
    logger.add(settings.log_file, rotation="1 day", retention="7 days",
               compression="gz", serialize=True, level="ERROR", enqueue=True)


setup_logging()


async def log_error(request, exc, status_code, request_id=None):
    if request_id is None:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    # Сбор контекста (метод, url, headers, body и т.д.) с маскированием
    try:
        method = request.method
        url = str(request.url)
        client_host = request.client.host if request.client else None
        headers = mask_headers(dict(request.headers))
        query_params = dict(request.query_params)
        path_params = dict(request.path_params)
        body = None
        if method in ("POST", "PUT", "PATCH"):
            body = await get_request_body(request)
            if body and not body.startswith("[TRUNCATED]") and not body.startswith("[UNABLE]"):
                try:
                    body_json = json.loads(body)
                    body_masked = mask_sensitive_data(body_json)
                    body = json.dumps(body_masked, ensure_ascii=False)
                except:
                    pass
    except Exception as e:
        logger.error(f"Failed to extract request context: {e}")
        # fallback values
        method = url = client_host = headers = query_params = path_params = body = None

    logger.bind(
        request_id=request_id,
        method=method,
        path=url,
        client_host=client_host,
        headers=headers,
        query_params=query_params,
        path_params=path_params,
        body=body,
        status_code=status_code,
        error_type=type(exc).__name__,
        error_message=str(exc)
    ).opt(exception=exc).error("Request error")
