import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

project_root = Path(__file__).resolve().parent.parent
load_dotenv(project_root / ".env")

database_url = URL.create(
    drivername="postgresql+psycopg",
    username="hbintory",
    password=os.environ["POSTGRES_PASSWORD"],
    host="127.0.0.1",
    port=5432,
    database="hbintory_dev",
)

engine = create_engine(database_url)
