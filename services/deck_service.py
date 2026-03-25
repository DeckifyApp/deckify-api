from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models.deck import Deck
from schemas.deck import DeckCreate
import logging

logger = logging.getLogger(__name__)

class DeckServiceError(Exception):
    pass

class DeckCreationError(DeckServiceError):
    pass

def create_deck(db: Session, data: DeckCreate) -> Deck:
    try:
        deck = Deck(
            title=data.title,
            description=data.description
        )

        db.add(deck)

        db.flush()
        db.commit()
        db.refresh(deck)

        logger.info(f"Created deck: id={deck.id}, title={deck.title}")
        return deck

    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error creating deck: {str(e)}")
        raise DeckCreationError("Failed to create deck: data integrity violation")

    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error creating deck: {str(e)}")
        raise DeckCreationError("Failed to create deck due to database error")

    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error creating deck: {str(e)}")
        raise DeckCreationError("Failed to create deck: unexpected error")
