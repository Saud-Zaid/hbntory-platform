from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import CheckConstraint, ForeignKey

class Base(DeclarativeBase):
    pass

class Branch(Base):
    __tablename__ = "branches"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    users: Mapped[list["User"]] = relationship(back_populates="branch")
    stock_items: Mapped[list["Stock"]] = relationship(back_populates="branch")


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "(role = 'admin' AND branch_id IS NULL) OR "
            "(role = 'employee' AND branch_id IS NOT NULL)",
            name = "ck_users_role_branch",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    role: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    branch_id: Mapped[int | None] = mapped_column(ForeignKey("branches.id"), nullable=True)
    branch: Mapped[Branch | None] = relationship(back_populates="users")

class Stock(Base):
    __tablename__ = "stock"

    __table_args__ = (
        CheckConstraint(
            "quantity >= 0",
            name = "ck_stock_quantity_nonnegative"
        ),
    )

    product_id: Mapped[int] = mapped_column(primary_key=True)
    quantity: Mapped[int] = mapped_column(nullable=False)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False, primary_key=True)
    branch: Mapped[Branch] = relationship(back_populates="stock_items")
