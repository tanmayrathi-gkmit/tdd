from fastapi import FastAPI
from src.router import router

app = FastAPI(title="Notes API")

app.include_router(router)
