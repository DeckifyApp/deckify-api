from sqlalchemy.orm import Session
from models.deck import Deck
from schemas.deck import DeckCreate

def create_deck(db: Session, data: DeckCreate) -> Deck:
    deck = Deck (title=data.title, description=data.description)
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck
