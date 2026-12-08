from fastapi import FastAPI
from auth import router as auth_rotuer
from users import router as users_router

app = FastAPI()

app.include_router(users_router)

app.include_router(auth_rotuer)

@app.get("/health")
def health():
    return {"status":"ok"}
