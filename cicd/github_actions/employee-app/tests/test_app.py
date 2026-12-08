import pytest
import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test.db")

    monkeypatch.setattr(database.settings, "DATABASE", test_db)
    database.init_db()

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_add_employee(client):
    response = client.post("/add", data={
        "name": "John",
        "email": "john@example.com",
        "department": "IT"
    })

    assert response.status_code == 302

    response = client.get("/")
    assert b"John" in response.data


def test_delete_employee(client):
    database.add_employee("John", "john@example.com", "IT")

    response = client.post("/delete/1")
    assert response.status_code == 302

    employees = database.get_all_employees()
    assert len(employees) == 0


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"
