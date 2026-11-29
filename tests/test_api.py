import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_exhibit_and_act_flow():
    hall_res = client.post(
        "/halls",
        json={"name": "Зал древней истории", "min_temp_c": 18.0, "max_temp_c": 22.0, "humidity_pct": 48.0},
    )
    assert hall_res.status_code == 201
    hall_id = hall_res.json()["id"]

    ex_res = client.post(
        "/exhibits",
        json={
            "inventory_number": "MUS-1954-001",
            "title": "Бронзовый сосуд",
            "era": "Античность",
            "description": "Найден во время экспедиции",
            "hall_id": hall_id,
        },
    )
    assert ex_res.status_code == 201
    exhibit_id = ex_res.json()["id"]

    act_res = client.post(
        "/acts",
        json={
            "act_number": "ACT-2026-01",
            "exhibit_id": exhibit_id,
            "source_party": "Кафедра археологии",
            "receiver_name": "Хранитель фондов",
            "storage_conditions": "Витрина №2, 20C, влажность 48%",
        },
    )
    assert act_res.status_code == 201


def test_integrity_duplicate_inventory_number_and_missing_hall():
    hall_res = client.post(
        "/halls",
        json={"name": "Этнография", "min_temp_c": 17.0, "max_temp_c": 21.0, "humidity_pct": 50.0},
    )
    hall_id = hall_res.json()["id"]

    payload = {
        "inventory_number": "INV-UNIQUE-77",
        "title": "Домбра XIX века",
        "era": "XIX век",
        "hall_id": hall_id,
    }
    first = client.post("/exhibits", json=payload)
    second = client.post("/exhibits", json=payload)
    assert first.status_code == 201
    assert second.status_code == 409

    bad_hall = client.post(
        "/exhibits",
        json={
            "inventory_number": "INV-BAD-HALL",
            "title": "Тест",
            "era": "XX век",
            "hall_id": 9999,
        },
    )
    assert bad_hall.status_code == 404
