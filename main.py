from fastapi import FastAPI
from contextlib import asynccontextmanager
from routes.decks import router as decks_router
from routes.cards import router as cards_router
import models
from db.session import engine
from db.base import Base
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    try:
        logger.info("Creating database tables if they don't exist...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables are ready")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

    yield

    logger.info("Shutting down application...")

app = FastAPI(lifespan=lifespan)

app.include_router(decks_router, prefix="/decks", tags=["decks"])
app.include_router(cards_router, prefix="/decks", tags=["cards"])