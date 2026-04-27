from app.handlers import http_exception_handler
from fastapi import HTTPException
from app.middleware import RequestIDMiddleware
from app.handlers import validation_exception_handler
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from app.config import settings
from app.routers import test_router, users_router
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.handlers import (
    custom_exception_a_handler,
    custom_exception_b_handler,
    global_exception_handler,
)

app = FastAPI(title=settings.app_name)

app.include_router(test_router)
app.include_router(users_router)

app.add_exception_handler(CustomExceptionA, custom_exception_a_handler)
app.add_exception_handler(CustomExceptionB, custom_exception_b_handler)
app.add_exception_handler(
    Exception, global_exception_handler)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_middleware(RequestIDMiddleware)
app.add_exception_handler(HTTPException, http_exception_handler)
