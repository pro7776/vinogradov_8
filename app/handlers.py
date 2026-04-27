from loguru import logger   # добавьте этот импорт в начало файла
from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import ErrorResponse
from app.logging_config import log_error


async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomAError",
            message=exc.message,
            details=None
        ).model_dump()
    )


async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomBError",
            message=exc.message,
            details=None
        ).model_dump()
    )


async def global_exception_handler(request: Request, exc: Exception):
    try:
        await log_error(request, exc, 500)
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                status_code=500,
                error_type="InternalServerError",
                message="Internal Server Error",
                details=None
            ).model_dump()      # или .dict(), если не сработает
        )
    except Exception as e:
        # Логируем собственную ошибку обработчика
        logger.exception("Ошибка внутри global_exception_handler")
        return JSONResponse(
            status_code=500,
            content={"error": "Internal Server Error", "detail": str(e)}
        )
