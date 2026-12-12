from fastapi import FastAPI
from auth import router as auth_rotuer
from users import router as users_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(users_router)

app.include_router(auth_rotuer)

@app.get("/health")
def health():
    return {"status":"ok"}
