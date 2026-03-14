from fastapi import FastAPI
from routes.decks import router as decks_router
import models
from db.session import engine
from db.base import Base

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(decks_router, prefix="/decks", tags=["decks"])