import os
import sys
from pathlib import Path

import pytest
import requests
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-that-is-long-enough-123")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import database

database.engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

import models
import users
from auth import hasher
from fastapi.testclient import TestClient
from main import app

PRODUCTS = [
    {"id": 4, "name": "24 inch Compact Monitor", "unit_price": 169.99},
    {"id": 37, "name": "Barcode Scanner USB", "unit_price": 69.0},
    {"id": 13, "name": "8-Port Managed Switch", "unit_price": 89.0},
]


class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"status {self.status_code}")


def fake_product_api(url, params=None, timeout=None):
    if url.endswith("/api/v1/products"):
        return FakeResponse(200, {"count": len(PRODUCTS), "results": PRODUCTS})
    product_id = url.rsplit("/", 1)[-1]
    for product in PRODUCTS:
        if str(product["id"]) == product_id:
            return FakeResponse(200, product)
    return FakeResponse(404, {"detail": "not found"})


@pytest.fixture(autouse=True)
def fresh_database(monkeypatch):
    monkeypatch.setattr(users.requests, "get", fake_product_api)

    models.Base.metadata.drop_all(database.engine)
    models.Base.metadata.create_all(database.engine)

    with Session(database.engine) as session:
        riyadh = models.Branch(name="Riyadh")
        qassim = models.Branch(name="Qassim")
        session.add_all([riyadh, qassim])
        session.flush()

        session.add(models.User(username="admin", password_hash=hasher.hash("admin123"), role="admin"))
        session.add(models.User(username="ali", password_hash=hasher.hash("1234"), role="employee", branch_id=riyadh.id))
        session.add(models.User(username="saud", password_hash=hasher.hash("1234"), role="employee", branch_id=qassim.id))

        session.add(models.Stock(branch_id=riyadh.id, product_id=4, quantity=5))
        session.add(models.Stock(branch_id=riyadh.id, product_id=37, quantity=2))
        session.add(models.Stock(branch_id=qassim.id, product_id=13, quantity=8))
        session.commit()
    yield


@pytest.fixture
def client():
    return TestClient(app)


def login(client, username, password):
    response = client.post("/login", json={"username": username, "password": password})
    return response


def auth_header(client, username, password):
    token = login(client, username, password).json()["access_token"]
    return {"Authorization": "Bearer " + token}