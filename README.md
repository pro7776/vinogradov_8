Моа-231, Виноградов А.В.


Задание 0. Подготовительный этап: создание проекта и первого коммита 



1. Создайте новую директорию для проекта, назовите её фамилия_инициалы_error_handling (например, ivanov_ii_error_handling) и перейдите в неё. 2. Инициализируйте git-репозиторий: git init 3. Создайте файл .gitignore и добавьте стандартные исключения для Pythonпроектов. 4. Инициализируйте проект при помощи uv: uv init 5. Создайте виртуальное окружение и установите необходимые пакеты: uv venv # активация для Linux/macOS: source .venv/bin/activate # активация для Windows: .venv\Scripts\activate uv add fastapi uvicorn pydantic pydantic-settings loguru Проверьте файл pyproject.toml – зависимости должны появиться в [project.dependencies]. 6. Создайте структуру директорий: app/ ├── __init__.py ├── main.py ├── config.py ├── exceptions.py # пользовательские исключения ├── handlers.py # обработчики ошибок ├── logging_config.py # настройка логгера ├── schemas.py # Pydantic-модели для запросов/ответов └── routers/ ├── __init__.py ├── users.py # эндпоинты для проверки └── test_routes.py # эндпоинты для генерации ошибок 7. В app/config.py создайте минимальный класс настроек: from pydantic_settings import BaseSettings, SettingsConfigDict class Settings(BaseSettings): app_name: str = "FastAPI Error Handling Lab" log_level: str = "INFO" log_file: str = "app.log" model_config = SettingsConfigDict(env_file=".env") 8. В app/main.py создайте минимальное приложение FastAPI: from fastapi import FastAPI from app.config import settings from app.routers import users_router, test_router app = FastAPI(title=settings.app_name) app.include_router(users_router) app.include_router(test_router) @app.get("/") async def root(): return {"message": "Hello, Error Handling Lab!"} 9. Запустите приложение и проверьте, что оно работает: uvicorn app.main:app --reload Откройте http://127.0.0.1:8000/docs – документация должна быть доступна. 



![alt text](image-18.png)




10. Сделайте первый коммит: git add .gitignore pyproject.toml uv.lock .python-version app/ git commit -m "init: базовое FastAPI приложение" 

![alt text](image-17.png)


Задание 1. Пользовательские исключения и их обработчики Цель: Создать собственные классы исключений, зарегистрировать обработчики и обеспечить единообразный формат ответа об ошибке. 


1. В файле app/exceptions.py определите два пользовательских исключения: class CustomExceptionA(Exception): """Исключение для сценария A (например, конфликт данных).""" def __init__(self, message: str = "Custom A error", status_code: int self.message = message self.status_code = status_code super().__init__(self.message) class CustomExceptionB(Exception): """Исключение для сценария B (например, ресурс не найден).""" def __init__(self, message: str = "Custom B error", status_code: int self.message = message self.status_code = status_code super().__init__(self.message) 2. В файле app/schemas.py создайте единую модель ответа об ошибке (согласованный формат): from pydantic import BaseModel from typing import Any, Optional class ErrorResponse(BaseModel): status_code: int error_type: str message: str details: Optional[Any] = None 3. В файле app/handlers.py зарегистрируйте обработчики для ваших исключений: from fastapi import Request, status from fastapi.responses import JSONResponse from app.exceptions import CustomExceptionA, CustomExceptionB from app.schemas import ErrorResponse async def custom_exception_a_handler(request: Request, exc: CustomExcept return JSONResponse( status_code=exc.status_code, content=ErrorResponse( status_code=exc.status_code, error_type="CustomAError", message=exc.message, details=None ).model_dump() ) async def custom_exception_b_handler(request: Request, exc: CustomExcept return JSONResponse( status_code=exc.status_code, content=ErrorResponse( status_code=exc.status_code, error_type="CustomBError", message=exc.message, details=None ).model_dump() ) 4. Подключите обработчики в app/main.py: from app.exceptions import CustomExceptionA, CustomExceptionB from app.handlers import custom_exception_a_handler, custom_exception_b_app.add_exception_handler(CustomExceptionA, custom_exception_a_handler) app.add_exception_handler(CustomExceptionB, custom_exception_b_handler) 5. Создайте тестовые эндпоинты в app/routers/test_routes.py: from fastapi import APIRouter, HTTPException from app.exceptions import CustomExceptionA, CustomExceptionB router = APIRouter(prefix="/test", tags=["error tests"]) @router.get("/a/{value}") async def trigger_a(value: int): if value < 0: raise CustomExceptionA("Value cannot be negative (CustomA)") return {"message": f"OK, value={value}"} @router.get("/b/{item_id}") async def trigger_b(item_id: int): if item_id > 100: raise CustomExceptionB(f"Item {item_id} not found") return {"message": f"Item {item_id} exists"} 6. В app/routers/__init__.py экспортируйте роутеры: from .test_routes import router as test_router from .users import router as users_router # пока пустой 7. Проверьте работу: • GET /test/a/-5 → ожидаем 409 с телом ErrorResponse • GET /test/b/200 → ожидаем 404 с телом ErrorResponse 






















![alt text](image-16.png)
















![alt text](image-15.png)















8. Сделайте коммит: git add app/exceptions.py app/schemas.py app/handlers.py app/routers/tesgit commit -m "feat: добавлены пользовательские исключения и их обр





![alt text](image-14.png)







Задание 2. Логирование ошибок с Loguru Цель: Настроить централизованное логирование ошибок с полным контекстом запроса, маскированием чувствительных данных и записью в файл с ротацией. 




1. Создайте файл app/logging_config.py: import sys from loguru import logger from app.config import settings import re # Список чувствительных заголовков и полей для маскирования SENSITIVE_HEADERS = {"authorization", "cookie", "set-cookie", "x-api-keySENSITIVE_BODY_FIELDS = {"password", "token", "refresh_token", "secret",def mask_sensitive_data(data: dict, mask: str = "***") -> dict: """Рекурсивно маскирует чувствительные поля в словаре.""" if not isinstance(data, dict): return data result = {} for key, value in data.items(): key_lower = key.lower() if key_lower in SENSITIVE_BODY_FIELDS: result[key] = mask elif isinstance(value, dict): result[key] = mask_sensitive_data(value, mask) elif isinstance(value, list): result[key] = [mask_sensitive_data(v, mask) if isinstance(v, else: result[key] = value return result def mask_headers(headers: dict) -> dict: """Маскирует значения чувствительных заголовков.""" masked = {} for key, value in headers.items(): key_lower = key.lower() if key_lower in SENSITIVE_HEADERS: masked[key] = "***" else: masked[key] = value return masked def setup_logging(): # Удаляем стандартный обработчик logger.remove() # Вывод в stdout с форматированием для разработки logger.add( sys.stdout, format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name} | level=settings.log_level, colorize=True ) # Вывод в файл с ротацией (каждый день, хранить 7 дней) logger.add( settings.log_file, rotation="1 day", retention="7 days", compression="gz", serialize=True, # JSON-формат для структурированного лога level="ERROR", enqueue=True # асинхронная запись ) # Инициализируем логгер при импорте setup_logging() 2. Создайте функцию для безопасного извлечения тела запроса (с ограничением размера) в app/logging_config.py: from fastapi import Request import json async def get_request_body(request: Request, max_bytes: int = 2048) -> s """Извлекает тело запроса, обрезая при превышении размера.""" try: body = await request.body() if len(body) > max_bytes: return f"[TRUNCATED] {body[:max_bytes].decode('utf-8', error return body.decode('utf-8', errors='replace') except Exception: return "[UNABLE TO READ BODY]" 3. Создайте вспомогательную функцию для логирования ошибок в app/ logging_config.py: import uuid from fastapi import Request from loguru import logger from app.logging_config import mask_headers, mask_sensitive_data, get_reasync def log_error(request: Request, exc: Exception, status_code: int, """Логирует ошибку с полным контекстом запроса.""" if request_id is None: request_id = request.headers.get("X-Request-ID", str(uuid.uuid4( # Безопасное извлечение данных запроса try: method = request.method url = str(request.url) client_host = request.client.host if request.client else None client_port = request.client.port if request.client else None headers = mask_headers(dict(request.headers)) query_params = dict(request.query_params) path_params = dict(request.path_params) cookies = dict(request.cookies) if request.cookies else {} # Получаем тело (только для методов, где тело ожидается) body = None if method in ("POST", "PUT", "PATCH"): body = await get_request_body(request) # Пытаемся распарсить JSON для маскирования полей if body and not body.startswith("[TRUNCATED]") and not body. try: body_json = json.loads(body) body_masked = mask_sensitive_data(body_json) body = json.dumps(body_masked, ensure_ascii=False) except: pass except Exception as e: # Фолбэк – не даём упасть логгеру method = url = client_host = client_port = headers = query_param logger.error(f"Failed to extract request context: {e}") # Логируем с привязкой контекста logger.bind( request_id=request_id, method=method, path=url, client_host=client_host, client_port=client_port, query_params=query_params, path_params=path_params, headers=headers, cookies=cookies, body=body, content_type=request.headers.get("content-type") if request.head status_code=status_code, error_type=type(exc).__name__, error_message=str(exc) ).opt(exception=exc).error("Request error") 4. Интегрируйте логгер в обработчики ошибок в app/handlers.py: from fastapi import Request, HTTPException from fastapi.responses import JSONResponse from app.exceptions import CustomExceptionA, CustomExceptionB from app.schemas import ErrorResponse from app.logging_config import log_error import asyncio async def custom_exception_a_handler(request: Request, exc: CustomExcept await log_error(request, exc, exc.status_code) return JSONResponse( status_code=exc.status_code, content=ErrorResponse( status_code=exc.status_code, error_type="CustomAError", message=exc.message, details=None ).model_dump() ) async def custom_exception_b_handler(request: Request, exc: CustomExcept await log_error(request, exc, exc.status_code) return JSONResponse( status_code=exc.status_code, content=ErrorResponse( status_code=exc.status_code, error_type="CustomBError", message=exc.message, details=None ).model_dump() ) async def global_exception_handler(request: Request, exc: Exception): await log_error(request, exc, 500) return JSONResponse( status_code=500, content=ErrorResponse( status_code=500, error_type="InternalServerError", message="Internal Server Error", details=None ).model_dump() ) 5. Добавьте обработчик глобальных исключений в app/main.py: from app.handlers import global_exception_handler app.add_exception_handler(Exception, global_exception_handler) 6. Создайте тестовые маршруты для проверки логирования: # в app/routers/test_routes.py добавить: from fastapi import Request @router.get("/boom") async def boom(): raise RuntimeError("Unexpected internal error") @router.post("/echo") async def echo(request: Request): # просто возвращаем то, что получили return await request.json() 7. Проверьте: • GET /test/boom → должен залогироваться трейсбек с контекстом (метод, путь, заголовки) в консоль и файл. • POST /test/echo с телом {"password": "secret", "data": "test"} → в логах поле password должно быть заменено на ***.















![alt text](image-13.png)



















8. Сделайте коммит: git add app/logging_config.py app/handlers.py app/routers/test_routes.pygit commit -m "feat: добавлено логирование ошибок с контекстом и маски






![alt text](image-12.png)











Задание 3. Валидация данных и кастомная обработка ошибок валидации Цель: Создать Pydantic-модель с валидационными ограничениями, переопределить обработчик RequestValidationError для возврата информативных сообщений. 


1. В app/schemas.py добавьте модель пользователя: from pydantic import BaseModel, EmailStr, constr, conint, Field from typing import Optional class UserCreate(BaseModel): username: str = Field(..., min_length=3, max_length=50) age: conint(gt=18) # больше 18 email: EmailStr password: constr(min_length=8, max_length=16) phone: Optional[str] = 'Unknown' 2. В app/handlers.py создайте обработчик для RequestValidationError: from fastapi.exceptions import RequestValidationError from fastapi.responses import JSONResponse from app.schemas import ErrorResponse async def validation_exception_handler(request: Request, exc: RequestVal await log_error(request, exc, 422) # Формируем детальные ошибки по полям errors = [] for error in exc.errors(): errors.append({ "field": ".".join(str(loc) for loc in error["loc"]), "message": error["msg"], "type": error["type"] }) return JSONResponse( status_code=422, content=ErrorResponse( status_code=422, error_type="ValidationError", message="Request validation failed", details=errors ).model_dump() ) 3. Подключите обработчик в app/main.py: from fastapi.exceptions import RequestValidationError from app.handlers import validation_exception_handler app.add_exception_handler(RequestValidationError, validation_exception_h4. Создайте эндпоинт для регистрации пользователя в app/routers/users.py: from fastapi import APIRouter, HTTPException from app.schemas import UserCreate router = APIRouter(prefix="/users", tags=["users"]) @router.post("/register") async def register(user: UserCreate): # Здесь могла бы быть логика сохранения пользователя return {"username": user.username, "email": user.email} 5. Проверьте: • Отправьте валидный JSON: {"username": "alice", "age": 25, "email": "alice@example.com", "password": "securepwd", "phone": "+7999..."} → успех. • Отправьте невалидный: {"username": "a", "age": 17, "email": "not-email", "password": "short"} → должен вернуться JSON с details, содержащим список ошибок. 



















![alt text](image-11.png)




















![alt text](image-10.png)







6. Сделайте коммит: git add app/schemas.py app/handlers.py app/routers/users.py app/main.py git commit -m "feat: валидация данных и кастомный обработчик RequestV











![alt text](image-9.png)











Задание 4. Problem Details для ошибок валидации (422) Цель: Реализовать стандарт RFC 9457 (Problem Details) для ответов с кодом 422, задокументировать в OpenAPI. 




1. В app/schemas.py добавьте модель ProblemDetails: from typing import List, Optional class ValidationErrorDetail(BaseModel): field: str message: str code: str class ProblemDetails(BaseModel): type: str = "https://example.com/problems/validation-error" title: str = "Validation Error" status: int = 422 detail: str = "The request body failed validation." instance: str errors: Optional[List[ValidationErrorDetail]] = None 2. Модифицируйте обработчик validation_exception_handler в app/ handlers.py, чтобы возвращать ProblemDetails: from app.schemas import ProblemDetails, ValidationErrorDetail async def validation_exception_handler(request: Request, exc: RequestVal await log_error(request, exc, 422) errors = [] for error in exc.errors(): errors.append(ValidationErrorDetail( field=".".join(str(loc) for loc in error["loc"]), message=error["msg"], code=error["type"] )) problem = ProblemDetails( instance=str(request.url), errors=errors if errors else None ) return JSONResponse( status_code=422, content=problem.model_dump(), headers={"Content-Type": "application/problem+json"} ) 3. Добавьте документацию для эндпоинта POST /users/register с указанием возможного ответа 422. В app/routers/users.py: from fastapi import APIRouter, HTTPException, status from app.schemas import UserCreate, ProblemDetails router = APIRouter(prefix="/users", tags=["users"]) @router.post( "/register", responses={ 422: { "description": "Validation Error", "content": { "application/problem+json": { "schema": ProblemDetails.model_json_schema(), "example": { "type": "https://example.com/problems/validation "title": "Validation Error", "status": 422, "detail": "The request body failed validation.", "instance": "/users/register", "errors": [ {"field": "age", "message": "ensure this val {"field": "email", "message": "value is not ] } } } } } ) async def register(user: UserCreate): return {"username": user.username, "email": user.email} 4. Проверьте в Swagger UI: у эндпоинта POST /users/register должен быть описан ответ 422 с примером. 











![alt text](image-8.png)













5. Сделайте коммит: git add app/schemas.py app/handlers.py app/routers/users.py git commit -m "feat: реализован Problem Details для 422 и документаци 



![alt text](image-7.png)







Задание 5. Самостоятельная работа Каждый пункт должен быть отдельным коммитом с соответствующим префиксом. 






1. Добавьте middleware для генерации и прокидывания X-Request-ID • Создайте middleware, который генерирует уникальный ID для каждого запроса, добавляет его в request.state.request_id и в ответ в заголовок X-Request-ID. • Используйте этот ID в логах.

middleware.py 


import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response




















![alt text](image-6.png)













![alt text](image-5.png)

















2. Добавьте обработчик HTTPException • Переопределите обработчик для HTTPException, чтобы логировать такие ошибки и возвращать единый формат ErrorResponse.



from fastapi import HTTPException

async def http_exception_handler(request: Request, exc: HTTPException):
    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="HTTPException",
            message=exc.detail,
            details=None
        ).model_dump()
    )







app.add_exception_handler(HTTPException, http_exception_handler)



![alt text](image-4.png)









3. Добавьте валидацию сложных паролей • Используйте @field_validator в Pydantic модели для проверки, что пароль содержит цифру и специальный символ.







@field_validator("password")
    @classmethod
    def validate_password_complexity(cls, v: str) -> str:
        if not any(char.isdigit() for char in v):
            raise ValueError("Password must contain at least one digit")
        if not any(char in "!@#$%^&*()-_=+[]{}|;:,.<>?/" for char in v):
            raise ValueError(
                "Password must contain at least one special character")
        return v


















![alt text](image-3.png)












![alt text](image-2.png)











4. Напишите тесты для проверки обработки ошибок • Установите pytest, httpx. Напишите тесты для каждого типа ошибок (CustomExceptionA, CustomExceptionB, ValidationError, неожиданное исключение). • Проверьте, что логи попадают в файл.





(8) PS D:\Laba\Razrabotka\semsetr_2\8> uv run pytest tests/ -v
======================================================================================================================== test session starts ========================================================================================================================
platform win32 -- Python 3.13.2, pytest-9.0.3, pluggy-1.6.0 -- D:\Laba\Razrabotka\semsetr_2\8\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\Laba\Razrabotka\semsetr_2\8
configfile: pyproject.toml
plugins: anyio-4.13.0
collected 6 items                                                                                                                                                                                                                                                    

tests/test_errors.py::test_custom_exception_a PASSED                                                                                                                                                                                                           [ 16%]
tests/test_errors.py::test_custom_exception_b PASSED                                                                                                                                                                                                           [ 33%]
tests/test_errors.py::test_unhandled_exception FAILED                                                                                                                                                                                                          [ 50%]
tests/test_errors.py::test_validation_error PASSED                                                                                                                                                                                                             [ 66%]
tests/test_errors.py::test_complex_password_validation FAILED                                                                                                                                                                                                  [ 83%]
tests/test_errors.py::test_successful_register FAILED                                                                                                                                                                                                          [100%]

============================================================================================================================= FAILURES ==============================================================================================================================
_____________________________________________________________________________________________________________________ test_unhandled_exception ______________________________________________________________________________________________________________________

    def test_unhandled_exception():
        try:
>           response = client.get("/test/boom")
                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_errors.py:26: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
.venv\Lib\site-packages\starlette\testclient.py:473: in get
    return super().get(
.venv\Lib\site-packages\httpx\_client.py:1053: in get
    return self.request(
.venv\Lib\site-packages\starlette\testclient.py:445: in request
    return super().request(
.venv\Lib\site-packages\httpx\_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\httpx\_client.py:914: in send
    response = self._send_handling_auth(
.venv\Lib\site-packages\httpx\_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
.venv\Lib\site-packages\httpx\_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\httpx\_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\starlette\testclient.py:348: in handle_request
    raise exc
.venv\Lib\site-packages\starlette\testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
.venv\Lib\site-packages\anyio\from_thread.py:334: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
D:\Laba\Python\Lib\concurrent\futures\_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
D:\Laba\Python\Lib\concurrent\futures\_base.py:401: in __get_result
    raise self._exception
.venv\Lib\site-packages\anyio\from_thread.py:259: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\fastapi\applications.py:1159: in __call__
    await super().__call__(scope, receive, send)
.venv\Lib\site-packages\starlette\applications.py:90: in __call__
    await self.middleware_stack(scope, receive, send)
.venv\Lib\site-packages\starlette\middleware\errors.py:186: in __call__
    raise exc
.venv\Lib\site-packages\starlette\middleware\errors.py:164: in __call__
    await self.app(scope, receive, _send)
.venv\Lib\site-packages\starlette\middleware\base.py:191: in __call__
    with recv_stream, send_stream, collapse_excgroups():
                                   ^^^^^^^^^^^^^^^^^^^^
D:\Laba\Python\Lib\contextlib.py:162: in __exit__
    self.gen.throw(value)
.venv\Lib\site-packages\starlette\_utils.py:87: in collapse_excgroups
    raise exc
.venv\Lib\site-packages\starlette\middleware\base.py:193: in __call__
    response = await self.dispatch_func(request, call_next)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
app\middleware.py:10: in dispatch
    response: Response = await call_next(request)
                         ^^^^^^^^^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\starlette\middleware\base.py:168: in call_next
    raise app_exc from app_exc.__cause__ or app_exc.__context__
.venv\Lib\site-packages\starlette\middleware\base.py:144: in coro
    await self.app(scope, receive_or_disconnect, send_no_error)
.venv\Lib\site-packages\starlette\middleware\exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
.venv\Lib\site-packages\starlette\_exception_handler.py:53: in wrapped_app
    raise exc
.venv\Lib\site-packages\starlette\_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
.venv\Lib\site-packages\starlette\routing.py:660: in __call__
    await self.middleware_stack(scope, receive, send)
.venv\Lib\site-packages\starlette\routing.py:680: in app
    await route.handle(scope, receive, send)
.venv\Lib\site-packages\starlette\routing.py:276: in handle
    await self.app(scope, receive, send)
.venv\Lib\site-packages\fastapi\routing.py:134: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
.venv\Lib\site-packages\starlette\_exception_handler.py:53: in wrapped_app
    raise exc
.venv\Lib\site-packages\starlette\_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
.venv\Lib\site-packages\fastapi\routing.py:120: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
.venv\Lib\site-packages\fastapi\routing.py:674: in app
    raw_response = await run_endpoint_function(
.venv\Lib\site-packages\fastapi\routing.py:328: in run_endpoint_function
    return await dependant.call(**values)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

    @router.get("/boom")
    async def boom():
>       raise RuntimeError("Unexpected internal error")
E       RuntimeError: Unexpected internal error

app\routers\test_routes.py:24: RuntimeError

During handling of the above exception, another exception occurred:

    def test_unhandled_exception():
        try:
            response = client.get("/test/boom")
        except RuntimeError:
            # Если обработчик не сработал, считаем, что исключение поднялось – это ошибка
>           pytest.fail("Исключение не было обработано глобальным обработчиком")
E           Failed: Исключение не было обработано глобальным обработчиком

tests\test_errors.py:29: Failed
----------------------------------------------------------------------------------------------------------------------- Captured stdout call ------------------------------------------------------------------------------------------------------------------------
2026-04-27 23:09:31.804 | ERROR    | Request error
Traceback (most recent call last):

  File "D:\Laba\Python\Lib\threading.py", line 1012, in _bootstrap
    self._bootstrap_inner()
    │    └ <function Thread._bootstrap_inner at 0x0000026B4E660E00>
    └ <Thread(asyncio-portal-26b52055090, started daemon 21876)>
  File "D:\Laba\Python\Lib\threading.py", line 1041, in _bootstrap_inner
    self.run()
    │    └ <function Thread.run at 0x0000026B4E660B80>
    └ <Thread(asyncio-portal-26b52055090, started daemon 21876)>
  File "D:\Laba\Python\Lib\threading.py", line 992, in run
    self._target(*self._args, **self._kwargs)
    │    │        │    │        │    └ {}
    │    │        │    │        └ <Thread(asyncio-portal-26b52055090, started daemon 21876)>
    │    │        │    └ ()
    │    │        └ <Thread(asyncio-portal-26b52055090, started daemon 21876)>
    │    └ <function start_blocking_portal.<locals>.run_blocking_portal at 0x0000026B520272E0>
    └ <Thread(asyncio-portal-26b52055090, started daemon 21876)>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\from_thread.py", line 532, in run_blocking_portal
    run_eventloop(
    └ <function run at 0x0000026B4F0CAB60>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_core\_eventloop.py", line 77, in run
    return async_backend.run(func, args, {}, backend_options)
           │             │   │     │         └ {}
           │             │   │     └ ()
           │             │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B520274C0>
           │             └ <classmethod(<function AsyncIOBackend.run at 0x0000026B514177E0>)>
           └ <class 'anyio._backends._asyncio.AsyncIOBackend'>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2358, in run
    return runner.run(wrapper())
           │      │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B52027CE0>
           │      └ <function Runner.run at 0x0000026B5139B9C0>
           └ <asyncio.runners.Runner object at 0x0000026B520547D0>
  File "D:\Laba\Python\Lib\asyncio\runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           │    │     │                  └ <Task pending name='anyio.from_thread.start_blocking_portal.<locals>.run_portal' coro=<start_blocking_portal.<locals>.run_por...
           │    │     └ <function BaseEventLoop.run_until_complete at 0x0000026B51399440>
           │    └ <ProactorEventLoop running=True closed=False debug=False>
           └ <asyncio.runners.Runner object at 0x0000026B520547D0>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 712, in run_until_complete
    self.run_forever()
    │    └ <function BaseEventLoop.run_forever at 0x0000026B513993A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 683, in run_forever
    self._run_once()
    │    └ <function BaseEventLoop._run_once at 0x0000026B5139B1A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 2040, in _run_once
    handle._run()
    │      └ <function Handle._run at 0x0000026B50B0CD60>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Python\Lib\asyncio\events.py", line 89, in _run
    self._context.run(self._callback, *self._args)
    │    │            │    │           │    └ <member '_args' of 'Handle' objects>
    │    │            │    │           └ <Handle Task.task_wakeup()>
    │    │            │    └ <member '_callback' of 'Handle' objects>
    │    │            └ <Handle Task.task_wakeup()>
    │    └ <member '_context' of 'Handle' objects>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\from_thread.py", line 259, in _call_func
    retval = await retval_or_awaitable
                   └ <coroutine object FastAPI.__call__ at 0x0000026B51FF3010>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\applications.py", line 1159, in __call__
    await super().__call__(scope, receive, send)
                           │      │        └ <function _TestClientTransport.handle_request.<locals>.send at 0x0000026B520271A0>
                           │      └ <function _TestClientTransport.handle_request.<locals>.receive at 0x0000026B52027240>
                           └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\applications.py", line 90, in __call__
    await self.middleware_stack(scope, receive, send)
          │    │                │      │        └ <function _TestClientTransport.handle_request.<locals>.send at 0x0000026B520271A0>
          │    │                │      └ <function _TestClientTransport.handle_request.<locals>.receive at 0x0000026B52027240>
          │    │                └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <starlette.middleware.errors.ServerErrorMiddleware object at 0x0000026B52041940>
          └ <fastapi.applications.FastAPI object at 0x0000026B51F0F620>
> File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
    await self.app(scope, receive, _send)
          │    │   │      │        └ <function ServerErrorMiddleware.__call__.<locals>._send at 0x0000026B52027D80>
          │    │   │      └ <function _TestClientTransport.handle_request.<locals>.receive at 0x0000026B52027240>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>
          └ <starlette.middleware.errors.ServerErrorMiddleware object at 0x0000026B52041940>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 191, in __call__
    with recv_stream, send_stream, collapse_excgroups():
         │            │            └ <function collapse_excgroups at 0x0000026B51A76200>
         │            └ MemoryObjectSendStream(_state=_MemoryObjectStreamState(max_buffer_size=0, buffer=deque([]), open_send_channels=0, open_receiv...
         └ MemoryObjectReceiveStream(_state=_MemoryObjectStreamState(max_buffer_size=0, buffer=deque([]), open_send_channels=0, open_rec...
  File "D:\Laba\Python\Lib\contextlib.py", line 162, in __exit__
    self.gen.throw(value)
    │    │   │     └ ExceptionGroup('unhandled errors in a TaskGroup', [RuntimeError('Unexpected internal error')])
    │    │   └ <method 'throw' of 'generator' objects>
    │    └ <generator object collapse_excgroups at 0x0000026B520C01E0>
    └ <contextlib._GeneratorContextManager object at 0x0000026B51FAB4D0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_utils.py", line 87, in collapse_excgroups
    raise exc
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 193, in __call__
    response = await self.dispatch_func(request, call_next)
                     │    │             │        └ <function BaseHTTPMiddleware.__call__.<locals>.call_next at 0x0000026B52027E20>
                     │    │             └ <starlette.middleware.base._CachedRequest object at 0x0000026B520551D0>
                     │    └ <bound method RequestIDMiddleware.dispatch of <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>>
                     └ <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>

  File "D:\Laba\Razrabotka\semsetr_2\8\app\middleware.py", line 10, in dispatch
    response: Response = await call_next(request)
                               │         └ <starlette.middleware.base._CachedRequest object at 0x0000026B520551D0>
                               └ <function BaseHTTPMiddleware.__call__.<locals>.call_next at 0x0000026B52027E20>

  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 168, in call_next
    raise app_exc from app_exc.__cause__ or app_exc.__context__
          │            │       │            │       └ <attribute '__context__' of 'BaseException' objects>
          │            │       │            └ RuntimeError('Unexpected internal error')
          │            │       └ <attribute '__cause__' of 'BaseException' objects>
          │            └ RuntimeError('Unexpected internal error')
          └ RuntimeError('Unexpected internal error')
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 144, in coro
    await self.app(scope, receive_or_disconnect, send_no_error)
          │    │   │      │                      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B520276A0>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
          │                            │    │    │     │      │        └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B520276A0>
          │                            │    │    │     │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │                            │    │    │     └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │                            │    │    └ <starlette.requests.Request object at 0x0000026B52035350>
          │                            │    └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
          │                            └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 660, in __call__
    await self.middleware_stack(scope, receive, send)
          │    │                │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │    │                │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │    │                └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <bound method Router.app of <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>>
          └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 680, in app
    await route.handle(scope, receive, send)
          │     │      │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │     │      │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │     │      └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │     └ <function Route.handle at 0x0000026B51AF20C0>
          └ APIRoute(path='/test/boom', name='boom', methods=['GET'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 276, in handle
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │    └ <function request_response.<locals>.app at 0x0000026B52026020>
          └ APIRoute(path='/test/boom', name='boom', methods=['GET'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 134, in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
          │                            │    │        │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B52061D00>
          │                            │    │        │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │                            │    │        └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          │                            │    └ <starlette.requests.Request object at 0x0000026B52031C70>
          │                            └ <function request_response.<locals>.app.<locals>.app at 0x0000026B52060220>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
    raise exc
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B520600E0>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B520279C0>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'GET', 'path': '/test/boom', 'raw_path': b'/test/boom', 'root_path': '', 's...
          └ <function request_response.<locals>.app.<locals>.app at 0x0000026B52060220>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 120, in app
    response = await f(request)
                     │ └ <starlette.requests.Request object at 0x0000026B52031C70>
                     └ <function get_request_handler.<locals>.app at 0x0000026B520260C0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 674, in app
    raw_response = await run_endpoint_function(
                         └ <function run_endpoint_function at 0x0000026B51B2C0E0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 328, in run_endpoint_function
    return await dependant.call(**values)
                 │         │      └ {}
                 │         └ <function boom at 0x0000026B52025440>
                 └ Dependant(path_params=[], query_params=[], header_params=[], cookie_params=[], body_params=[], dependencies=[], name=None, ca...

  File "D:\Laba\Razrabotka\semsetr_2\8\app\routers\test_routes.py", line 24, in boom
    raise RuntimeError("Unexpected internal error")

RuntimeError: Unexpected internal error
_________________________________________________________________________________________________________________ test_complex_password_validation __________________________________________________________________________________________________________________

    def test_complex_password_validation():
        payload = {
            "username": "validuser",
            "age": 25,
            "email": "user@example.com",
            "password": "weak"
        }
        response = client.post("/users/register", json=payload)
        assert response.status_code == 422
        data = response.json()
        # Ищем сообщение об ошибке пароля
        errors = data.get("errors", data.get("details", []))
        password_error = any("password" in str(e) and (
            "digit" in str(e) or "special" in str(e)) for e in errors)
>       assert password_error
E       assert False

tests\test_errors.py:64: AssertionError
----------------------------------------------------------------------------------------------------------------------- Captured stdout call ------------------------------------------------------------------------------------------------------------------------
2026-04-27 23:09:32.078 | ERROR    | Request error
Traceback (most recent call last):

  File "D:\Laba\Python\Lib\threading.py", line 1012, in _bootstrap
    self._bootstrap_inner()
    │    └ <function Thread._bootstrap_inner at 0x0000026B4E660E00>
    └ <Thread(asyncio-portal-26b52037e10, started daemon 13032)>
  File "D:\Laba\Python\Lib\threading.py", line 1041, in _bootstrap_inner
    self.run()
    │    └ <function Thread.run at 0x0000026B4E660B80>
    └ <Thread(asyncio-portal-26b52037e10, started daemon 13032)>
  File "D:\Laba\Python\Lib\threading.py", line 992, in run
    self._target(*self._args, **self._kwargs)
    │    │        │    │        │    └ {}
    │    │        │    │        └ <Thread(asyncio-portal-26b52037e10, started daemon 13032)>
    │    │        │    └ ()
    │    │        └ <Thread(asyncio-portal-26b52037e10, started daemon 13032)>
    │    └ <function start_blocking_portal.<locals>.run_blocking_portal at 0x0000026B53220E00>
    └ <Thread(asyncio-portal-26b52037e10, started daemon 13032)>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\from_thread.py", line 532, in run_blocking_portal
    run_eventloop(
    └ <function run at 0x0000026B4F0CAB60>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_core\_eventloop.py", line 77, in run
    return async_backend.run(func, args, {}, backend_options)
           │             │   │     │         └ {}
           │             │   │     └ ()
           │             │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B532213A0>
           │             └ <classmethod(<function AsyncIOBackend.run at 0x0000026B514177E0>)>
           └ <class 'anyio._backends._asyncio.AsyncIOBackend'>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2358, in run
    return runner.run(wrapper())
           │      │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B51EB2980>
           │      └ <function Runner.run at 0x0000026B5139B9C0>
           └ <asyncio.runners.Runner object at 0x0000026B52036C40>
  File "D:\Laba\Python\Lib\asyncio\runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           │    │     │                  └ <Task pending name='anyio.from_thread.start_blocking_portal.<locals>.run_portal' coro=<start_blocking_portal.<locals>.run_por...
           │    │     └ <function BaseEventLoop.run_until_complete at 0x0000026B51399440>
           │    └ <ProactorEventLoop running=True closed=False debug=False>
           └ <asyncio.runners.Runner object at 0x0000026B52036C40>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 712, in run_until_complete
    self.run_forever()
    │    └ <function BaseEventLoop.run_forever at 0x0000026B513993A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 683, in run_forever
    self._run_once()
    │    └ <function BaseEventLoop._run_once at 0x0000026B5139B1A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 2040, in _run_once
    handle._run()
    │      └ <function Handle._run at 0x0000026B50B0CD60>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Python\Lib\asyncio\events.py", line 89, in _run
    self._context.run(self._callback, *self._args)
    │    │            │    │           │    └ <member '_args' of 'Handle' objects>
    │    │            │    │           └ <Handle Task.task_wakeup()>
    │    │            │    └ <member '_callback' of 'Handle' objects>
    │    │            └ <Handle Task.task_wakeup()>
    │    └ <member '_context' of 'Handle' objects>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 144, in coro
    await self.app(scope, receive_or_disconnect, send_no_error)
          │    │   │      │                      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B53222020>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
          │                            │    │    │     │      │        └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B53222020>
          │                            │    │    │     │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │                            │    │    │     └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │                            │    │    └ <starlette.requests.Request object at 0x0000026B53271050>
          │                            │    └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
          │                            └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 660, in __call__
    await self.middleware_stack(scope, receive, send)
          │    │                │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │    │                │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │    │                └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <bound method Router.app of <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>>
          └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 680, in app
    await route.handle(scope, receive, send)
          │     │      │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │     │      │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │     │      └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │     └ <function Route.handle at 0x0000026B51AF20C0>
          └ APIRoute(path='/users/register', name='register', methods=['POST'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 276, in handle
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <function request_response.<locals>.app at 0x0000026B520265C0>
          └ APIRoute(path='/users/register', name='register', methods=['POST'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 134, in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
          │                            │    │        │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53222160>
          │                            │    │        │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │                            │    │        └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │                            │    └ <starlette.requests.Request object at 0x0000026B531FD220>
          │                            └ <function request_response.<locals>.app.<locals>.app at 0x0000026B532220C0>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
> File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B532225C0>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53221F80>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          └ <function request_response.<locals>.app.<locals>.app at 0x0000026B532220C0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 120, in app
    response = await f(request)
                     │ └ <starlette.requests.Request object at 0x0000026B531FD220>
                     └ <function get_request_handler.<locals>.app at 0x0000026B52026520>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 723, in app
    raise validation_error
          └ RequestValidationError([{'type': 'string_too_short', 'loc': ('body', 'password'), 'msg': 'String should have at least 8 chara...

fastapi.exceptions.RequestValidationError: 1 validation error:
  {'type': 'string_too_short', 'loc': ('body', 'password'), 'msg': 'String should have at least 8 characters', 'input': 'weak', 'ctx': {'min_length': 8}}

  File "D:\Laba\Razrabotka\semsetr_2\8\app\routers\users.py", line 7, in register
    POST /users/register
_____________________________________________________________________________________________________________________ test_successful_register ______________________________________________________________________________________________________________________

    def test_successful_register():
        payload = {
            "username": "alice",
            "age": 30,
            "email": "alice@example.com",
            "password": "Secr3t!",
            "phone": "+123456789"
        }
        response = client.post("/users/register", json=payload)
>       assert response.status_code == 200
E       assert 422 == 200
E        +  where 422 = <Response [422 Unprocessable Entity]>.status_code

tests\test_errors.py:76: AssertionError
----------------------------------------------------------------------------------------------------------------------- Captured stdout call ------------------------------------------------------------------------------------------------------------------------
2026-04-27 23:09:32.088 | ERROR    | Request error
Traceback (most recent call last):

  File "D:\Laba\Python\Lib\threading.py", line 1012, in _bootstrap
    self._bootstrap_inner()
    │    └ <function Thread._bootstrap_inner at 0x0000026B4E660E00>
    └ <Thread(asyncio-portal-26b520315b0, started daemon 7508)>
  File "D:\Laba\Python\Lib\threading.py", line 1041, in _bootstrap_inner
    self.run()
    │    └ <function Thread.run at 0x0000026B4E660B80>
    └ <Thread(asyncio-portal-26b520315b0, started daemon 7508)>
  File "D:\Laba\Python\Lib\threading.py", line 992, in run
    self._target(*self._args, **self._kwargs)
    │    │        │    │        │    └ {}
    │    │        │    │        └ <Thread(asyncio-portal-26b520315b0, started daemon 7508)>
    │    │        │    └ ()
    │    │        └ <Thread(asyncio-portal-26b520315b0, started daemon 7508)>
    │    └ <function start_blocking_portal.<locals>.run_blocking_portal at 0x0000026B532219E0>
    └ <Thread(asyncio-portal-26b520315b0, started daemon 7508)>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\from_thread.py", line 532, in run_blocking_portal
    run_eventloop(
    └ <function run at 0x0000026B4F0CAB60>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_core\_eventloop.py", line 77, in run
    return async_backend.run(func, args, {}, backend_options)
           │             │   │     │         └ {}
           │             │   │     └ ()
           │             │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B53220EA0>
           │             └ <classmethod(<function AsyncIOBackend.run at 0x0000026B514177E0>)>
           └ <class 'anyio._backends._asyncio.AsyncIOBackend'>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 2358, in run
    return runner.run(wrapper())
           │      │   └ <function start_blocking_portal.<locals>.run_portal at 0x0000026B532218A0>
           │      └ <function Runner.run at 0x0000026B5139B9C0>
           └ <asyncio.runners.Runner object at 0x0000026B520329F0>
  File "D:\Laba\Python\Lib\asyncio\runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           │    │     │                  └ <Task pending name='anyio.from_thread.start_blocking_portal.<locals>.run_portal' coro=<start_blocking_portal.<locals>.run_por...
           │    │     └ <function BaseEventLoop.run_until_complete at 0x0000026B51399440>
           │    └ <ProactorEventLoop running=True closed=False debug=False>
           └ <asyncio.runners.Runner object at 0x0000026B520329F0>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 712, in run_until_complete
    self.run_forever()
    │    └ <function BaseEventLoop.run_forever at 0x0000026B513993A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 683, in run_forever
    self._run_once()
    │    └ <function BaseEventLoop._run_once at 0x0000026B5139B1A0>
    └ <ProactorEventLoop running=True closed=False debug=False>
  File "D:\Laba\Python\Lib\asyncio\base_events.py", line 2040, in _run_once
    handle._run()
    │      └ <function Handle._run at 0x0000026B50B0CD60>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Python\Lib\asyncio\events.py", line 89, in _run
    self._context.run(self._callback, *self._args)
    │    │            │    │           │    └ <member '_args' of 'Handle' objects>
    │    │            │    │           └ <Handle Task.task_wakeup()>
    │    │            │    └ <member '_callback' of 'Handle' objects>
    │    │            └ <Handle Task.task_wakeup()>
    │    └ <member '_context' of 'Handle' objects>
    └ <Handle Task.task_wakeup()>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\base.py", line 144, in coro
    await self.app(scope, receive_or_disconnect, send_no_error)
          │    │   │      │                      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B53220FE0>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <app.middleware.RequestIDMiddleware object at 0x0000026B520417F0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
          │                            │    │    │     │      │        └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.send_no_error at 0x0000026B53220FE0>
          │                            │    │    │     │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │                            │    │    │     └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │                            │    │    └ <starlette.requests.Request object at 0x0000026B531FD5E0>
          │                            │    └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
          │                            └ <starlette.middleware.exceptions.ExceptionMiddleware object at 0x0000026B520416A0>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
          └ <fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware object at 0x0000026B52041550>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 660, in __call__
    await self.middleware_stack(scope, receive, send)
          │    │                │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │    │                │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │    │                └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <bound method Router.app of <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>>
          └ <fastapi.routing.APIRouter object at 0x0000026B51E1EFD0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 680, in app
    await route.handle(scope, receive, send)
          │     │      │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │     │      │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │     │      └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │     └ <function Route.handle at 0x0000026B51AF20C0>
          └ APIRoute(path='/users/register', name='register', methods=['POST'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\routing.py", line 276, in handle
    await self.app(scope, receive, send)
          │    │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │    │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │    │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │    └ <function request_response.<locals>.app at 0x0000026B520265C0>
          └ APIRoute(path='/users/register', name='register', methods=['POST'])
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 134, in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
          │                            │    │        │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221260>
          │                            │    │        │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │                            │    │        └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          │                            │    └ <starlette.requests.Request object at 0x0000026B532BC9F0>
          │                            └ <function request_response.<locals>.app.<locals>.app at 0x0000026B532214E0>
          └ <function wrap_app_handling_exceptions at 0x0000026B51AF09A0>
> File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
    await app(scope, receive, sender)
          │   │      │        └ <function wrap_app_handling_exceptions.<locals>.wrapped_app.<locals>.sender at 0x0000026B53221580>
          │   │      └ <function BaseHTTPMiddleware.__call__.<locals>.call_next.<locals>.receive_or_disconnect at 0x0000026B53222200>
          │   └ {'type': 'http', 'http_version': '1.1', 'method': 'POST', 'path': '/users/register', 'raw_path': b'/users/register', 'root_pa...
          └ <function request_response.<locals>.app.<locals>.app at 0x0000026B532214E0>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 120, in app
    response = await f(request)
                     │ └ <starlette.requests.Request object at 0x0000026B532BC9F0>
                     └ <function get_request_handler.<locals>.app at 0x0000026B52026520>
  File "D:\Laba\Razrabotka\semsetr_2\8\.venv\Lib\site-packages\fastapi\routing.py", line 723, in app
    raise validation_error
          └ RequestValidationError([{'type': 'string_too_short', 'loc': ('body', 'password'), 'msg': 'String should have at least 8 chara...

fastapi.exceptions.RequestValidationError: 1 validation error:
  {'type': 'string_too_short', 'loc': ('body', 'password'), 'msg': 'String should have at least 8 characters', 'input': 'Secr3t!', 'ctx': {'min_length': 8}}

  File "D:\Laba\Razrabotka\semsetr_2\8\app\routers\users.py", line 7, in register
    POST /users/register
====================================================================================================================== short test summary info ======================================================================================================================
FAILED tests/test_errors.py::test_unhandled_exception - Failed: Исключение не было обработано глобальным обработчиком
FAILED tests/test_errors.py::test_complex_password_validation - assert False
FAILED tests/test_errors.py::test_successful_register - assert 422 == 200
==================================================================================================================== 3 failed, 3 passed in 0.73s ====================================================================================================================
(8) PS D:\Laba\Razrabotka\semsetr_2\8> 



![alt text](image-1.png)




5. Добавьте ротацию логов по размеру файла • В конфигурации Loguru добавьте ротацию при достижении 10 МБ (в дополнение к ежедневной). 

logger.add(settings.log_file, rotation="10 MB", retention="7 days", compression="gz", serialize=True, level="ERROR", enqueue=True)



![alt text](image.png)


