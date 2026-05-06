from fastapi import FastAPI
from .database import engine, Base
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Tanning Salon API")

@app.get("/health")
def health_check():
    return {"status": "ok"}
