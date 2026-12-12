from sqlalchemy import select
from sqlalchemy.orm import Session

import database
import models
from conftest import auth_header, login


def stock_quantity(branch_name, product_id):
    with Session(database.engine) as session:
        statement = (
            select(models.Stock)
            .join(models.Branch)
            .where(models.Branch.name == branch_name, models.Stock.product_id == product_id)
        )
        row = session.scalars(statement).first()
        if row is None:
            return None
        return row.quantity


# ===== Login =====

def test_login_returns_role_and_branch(client):
    data = login(client, "ali", "1234").json()
    assert data["role"] == "employee"
    assert data["branch_name"] == "Riyadh"


def test_login_wrong_password_is_rejected(client):
    assert login(client, "ali", "wrong").status_code == 401


# ===== Stock (common user) =====

def test_employee_adds_valid_stock(client):
    headers = auth_header(client, "ali", "1234")
    response = client.post("/stock/add", json={"product_id": 4, "quantity": 3}, headers=headers)
    assert response.status_code == 200
    assert response.json()["quantity"] == 8
    assert stock_quantity("Riyadh", 4) == 8


def test_employee_adds_new_product_to_branch(client):
    headers = auth_header(client, "ali", "1234")
    response = client.post("/stock/add", json={"product_id": 13, "quantity": 2}, headers=headers)
    assert response.status_code == 200
    assert stock_quantity("Riyadh", 13) == 2


def test_employee_removes_valid_stock(client):
    headers = auth_header(client, "ali", "1234")
    response = client.post("/stock/remove", json={"product_id": 4, "quantity": 2}, headers=headers)
    assert response.status_code == 200
    assert response.json()["quantity"] == 3
    assert stock_quantity("Riyadh", 4) == 3


def test_employee_cannot_remove_more_than_available(client):
    headers = auth_header(client, "ali", "1234")
    response = client.post("/stock/remove", json={"product_id": 4, "quantity": 99}, headers=headers)
    assert response.status_code == 409
    assert stock_quantity("Riyadh", 4) == 5


def test_quantity_must_be_positive(client):
    headers = auth_header(client, "ali", "1234")
    for bad in [0, -3]:
        response = client.post("/stock/add", json={"product_id": 4, "quantity": bad}, headers=headers)
        assert response.status_code == 422
    assert stock_quantity("Riyadh", 4) == 5


def test_cannot_add_unknown_product(client):
    headers = auth_header(client, "ali", "1234")
    response = client.post("/stock/add", json={"product_id": 9999, "quantity": 1}, headers=headers)
    assert response.status_code == 404


def test_employee_cannot_operate_on_another_branch(client):
    headers = auth_header(client, "ali", "1234")

    response = client.post("/stock/remove", json={"product_id": 13, "quantity": 1}, headers=headers)
    assert response.status_code == 409
    assert stock_quantity("Qassim", 13) == 8

    client.post("/stock/add", json={"product_id": 13, "quantity": 5, "branch_id": 2}, headers=headers)
    assert stock_quantity("Qassim", 13) == 8
    assert stock_quantity("Riyadh", 13) == 5


def test_employee_sees_only_own_branch_stock(client):
    headers = auth_header(client, "ali", "1234")
    ids = [item["product_id"] for item in client.get("/stock", headers=headers).json()]
    assert sorted(ids) == [4, 37]


def test_employee_cannot_manage_users(client):
    headers = auth_header(client, "ali", "1234")
    assert client.get("/users", headers=headers).status_code == 403
    response = client.post("/users", json={"username": "x", "password": "1", "branch_id": 1}, headers=headers)
    assert response.status_code == 403


# ===== Users (admin) =====

def test_admin_creates_common_user(client):
    headers = auth_header(client, "admin", "admin123")
    response = client.post("/users", json={"username": "noura", "password": "pass", "branch_id": 1}, headers=headers)
    assert response.status_code == 200
    assert login(client, "noura", "pass").json()["role"] == "employee"


def test_admin_changes_user_branch_and_password(client):
    headers = auth_header(client, "admin", "admin123")
    users = client.get("/users", headers=headers).json()
    ali = [user for user in users if user["username"] == "ali"][0]

    response = client.patch(f"/users/{ali['id']}", json={"branch_id": 2, "password": "new"}, headers=headers)
    assert response.status_code == 200
    assert login(client, "ali", "1234").status_code == 401
    assert login(client, "ali", "new").json()["branch_name"] == "Qassim"


def test_admin_soft_deletes_user_and_user_cannot_log_in(client):
    headers = auth_header(client, "admin", "admin123")
    users = client.get("/users", headers=headers).json()
    ali = [user for user in users if user["username"] == "ali"][0]

    response = client.patch(f"/users/{ali['id']}", json={"is_active": False}, headers=headers)
    assert response.status_code == 200
    assert login(client, "ali", "1234").status_code == 401

    still_listed = [user for user in client.get("/users", headers=headers).json() if user["username"] == "ali"]
    assert len(still_listed) == 1
    assert still_listed[0]["is_active"] is False
    assert stock_quantity("Riyadh", 4) == 5


def test_admin_cannot_manage_stock(client):
    headers = auth_header(client, "admin", "admin123")
    assert client.get("/stock", headers=headers).status_code == 403
    assert client.post("/stock/add", json={"product_id": 4, "quantity": 1}, headers=headers).status_code == 403
    assert client.post("/stock/remove", json={"product_id": 4, "quantity": 1}, headers=headers).status_code == 403


def test_anonymous_user_is_rejected(client):
    assert client.get("/stock").status_code in (401, 403)
    assert client.get("/users").status_code in (401, 403)


# ===== Product data =====

def test_product_details_come_from_product_api(client):
    headers = auth_header(client, "ali", "1234")
    items = client.get("/stock", headers=headers).json()
    monitor = [item for item in items if item["product_id"] == 4][0]
    assert monitor["product_name"] == "24 inch Compact Monitor"
    assert monitor["price"] == 169.99

    columns = [column.name for column in models.Stock.__table__.columns]
    assert sorted(columns) == ["branch_id", "product_id", "quantity"]