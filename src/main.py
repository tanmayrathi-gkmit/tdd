from fastapi import FastAPI
from src.router import user_router, note_router, auth_router

app = FastAPI(title="Notes API")

app.include_router(user_router)
app.include_router(note_router)
app.include_router(auth_router)
