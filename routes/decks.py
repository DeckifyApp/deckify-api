from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.session import get_db
from schemas.deck import DeckCreate, DeckResponse
from services import deck_service

router = APIRouter()

@router.post("/", response_model=DeckResponse, status_code=201)
def create_deck(data: DeckCreate, db: Session = Depends(get_db)):
    return deck_service.create_deck(db, data)
