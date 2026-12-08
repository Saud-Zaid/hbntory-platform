from schemas import CreateUserRequest, UpdateUser
from fastapi import FastAPI, HTTPException, APIRouter,Depends
from models import User, Branch, Stock
from auth import require_admin, require_user
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import engine
from auth import hasher
import requests

router = APIRouter()

@router.post("/users")
def create_user(user_data: CreateUserRequest, admin: User=Depends(require_admin)):
    with Session(engine) as session:
        branch = session.get(Branch, user_data.branch_id)
        if branch is None:
            raise HTTPException(status_code = 404, detail= "Branch not found.")
        statement = select(User).where(User.username == user_data.username)
        user = session.scalars(statement).first()
        if user:
            raise HTTPException(status_code=409, detail= "Username is already exists")
        password_hash = hasher.hash(user_data.password)
        new_user = User(
             username=user_data.username,
             password_hash=password_hash,
             branch_id=branch.id,
             role="employee",
             is_active=True,
        )
        session.add(new_user)
        session.commit()
        return {
            "username": new_user.username,
            "branch_id": new_user.branch_id,
            "role": "employee"
        }

@router.get("/users")
def show_users(admin: User=Depends(require_admin)):
    with Session(engine) as session:
        statement = select(User)
        users = session.scalars(statement).all()
        response = []
        for user in users:
            response.append({
                "id": user.id,
                "username": user.username,
                "role": user.role,
                "branch_id": user.branch_id,
                "is_active": user.is_active,
            })
        return response

@router.patch("/users/{user_id}")
def Update_user(user_id: int,user_data: UpdateUser, admin: User=Depends(require_admin)):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        if user.role != "employee":
            raise HTTPException(status_code=403, detail="only employee can be updated")
        if user_data.branch_id is not None:
            branch = session.get(Branch, user_data.branch_id)
            if branch is None:
                raise HTTPException(status_code=404, detail= "branch not found")
            user.branch_id = branch.id
        if user_data.password is not None:
            user.password_hash = hasher.hash(user_data.password)
        if user_data.is_active is not None:
            user.is_active = user_data.is_active
        session.commit()

        return {
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "branch_id": user.branch_id,
            "is_active": user.is_active
        }
@router.get("/stock")
def list_stock(employee: User = Depends(require_user)):
    with Session(engine) as session:
        statement = select(Stock).where(
            Stock.branch_id == employee.branch_id,
            Stock.quantity > 0,
        )
        stocks = session.scalars(statement).all()
        product_info = requests.get(
            "http://localhost:5001/api/v1/products",
            params={"limit": 100},
            timeout=5,
        )
        product_info.raise_for_status()
        products = product_info.json()["results"]
        product_names = {}
        for product in products:
            product_names[product["id"]] = product["name"]
        stock_response = []
        for stock in stocks:
            stock_response.append({
                "product_id": stock.product_id,
                "product_name": product_names.get(stock.product_id),
                "quantity": stock.quantity
            })
        return stock_response

