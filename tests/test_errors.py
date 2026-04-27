import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_custom_exception_a():
    response = client.get("/test/a/-5")
    assert response.status_code == 409
    data = response.json()
    assert data["error_type"] == "CustomAError"
    assert "cannot be negative" in data["message"]


def test_custom_exception_b():
    response = client.get("/test/b/200")
    assert response.status_code == 404
    data = response.json()
    assert data["error_type"] == "CustomBError"
    assert "not found" in data["message"]


def test_unhandled_exception():
    try:
        response = client.get("/test/boom")
    except RuntimeError:
        # Если обработчик не сработал, считаем, что исключение поднялось – это ошибка
        pytest.fail("Исключение не было обработано глобальным обработчиком")
    else:
        assert response.status_code == 500
        data = response.json()
        assert data["error_type"] == "InternalServerError"


def test_validation_error():
    payload = {
        "username": "a",
        "age": 17,
        "email": "not-email",
        "password": "short"
    }
    response = client.post("/users/register", json=payload)
    assert response.status_code == 422
    data = response.json()
    # Проверяем, что есть поле errors или details
    assert "errors" in data or "details" in data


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
    assert password_error


def test_successful_register():
    payload = {
        "username": "alice",
        "age": 30,
        "email": "alice@example.com",
        "password": "Secr3t!",
        "phone": "+123456789"
    }
    response = client.post("/users/register", json=payload)
    assert response.status_code == 200
    assert response.json()["username"] == "alice"
