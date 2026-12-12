from sqlalchemy.orm import Session
from sqlalchemy import select

from getpass import getpass
from pwdlib import PasswordHash

from database import engine
from models import Branch,User,Stock

branch_names = ["Riyadh", "Qassim", "Jeddah"]

with Session(engine) as session:
    for branch_name in branch_names:
        statement = select(Branch).where(Branch.name == branch_name)
        existing_branch = session.scalars(statement).first()
        if existing_branch is None:
            session.add(Branch(name=branch_name))
            print("Branch added.")
        else:
            print("Branch already exists")
    session.commit()
    statement = select(User).where(User.username == "admin")
    existing_admin = session.scalars(statement).first()
    if existing_admin is None:
        password = getpass("Admin password: ")
        if not password:
            raise SystemExit("Admin password cannot be empty.")
        hasher = PasswordHash.recommended()
        admin = User(
            username = "admin",
            password_hash=hasher.hash(password),
            role="admin",
            is_active=True,
        )
        session.add(admin)
        session.commit()
        print("Admin account created.")
    else:
        print("Admin account already exists.")
    stock_rows = [
        ("Riyadh", 4, 5),
        ("Riyadh", 37, 2),
        ("Jeddah", 3, 2),
        ("Jeddah", 29, 6),
        ("Qassim", 13, 8),
        ("Qassim", 40, 4),
    ]
    for branch_name, product_id, quantity in stock_rows:
        branch = session.scalars(
            select(Branch).where(Branch.name == branch_name)
        ).one()
        existing_stock = session.scalars(
            select(Stock).where(
                Stock.branch_id == branch.id,
                Stock.product_id == product_id,
            )
        ).one_or_none()
        if existing_stock is None:
            session.add(
                Stock(
                    branch_id=branch.id,
                    product_id=product_id,
                    quantity=quantity,
                )
            )
        session.commit()
