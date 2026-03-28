from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models.deck import Deck
from schemas.deck import DeckCreate, DeckUpdate
import logging

logger = logging.getLogger(__name__)

class DeckServiceError(Exception):
    pass

class DeckCreationError(DeckServiceError):
    pass


class DeckFetchError(DeckServiceError):
    pass


class DeckUpdateError(DeckServiceError):
    pass


class DeckDeleteError(DeckServiceError):
    pass


class DeckNotFoundError(DeckServiceError):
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


def list_decks(db: Session) -> list[Deck]:
    try:
        decks = db.query(Deck).order_by(Deck.created_at.desc()).all()
        logger.info(f"Fetched {len(decks)} deck(s)")
        return decks

    except SQLAlchemyError as e:
        logger.error(f"Database error fetching decks: {str(e)}")
        raise DeckFetchError("Failed to fetch decks due to database error")

    except Exception as e:
        logger.error(f"Unexpected error fetching decks: {str(e)}")
        raise DeckFetchError("Failed to fetch decks: unexpected error")


def get_deck_by_id(db: Session, deck_id: int) -> Deck:
    try:
        deck = db.get(Deck, deck_id)
        if deck is None:
            raise DeckNotFoundError("Deck not found")

        logger.info(f"Fetched deck: id={deck_id}")
        return deck

    except DeckNotFoundError:
        raise

    except SQLAlchemyError as e:
        logger.error(f"Database error fetching deck {deck_id}: {str(e)}")
        raise DeckFetchError("Failed to fetch deck due to database error")

    except Exception as e:
        logger.error(f"Unexpected error fetching deck {deck_id}: {str(e)}")
        raise DeckFetchError("Failed to fetch deck: unexpected error")


def update_deck(db: Session, deck_id: int, data: DeckUpdate) -> Deck:
    try:
        deck = db.get(Deck, deck_id)
        if deck is None:
            raise DeckNotFoundError("Deck not found")

        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(deck, field, value)

        db.flush()
        db.commit()
        db.refresh(deck)

        logger.info(f"Updated deck: id={deck.id}")
        return deck

    except DeckNotFoundError:
        db.rollback()
        raise

    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error updating deck {deck_id}: {str(e)}")
        raise DeckUpdateError("Failed to update deck: data integrity violation")

    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error updating deck {deck_id}: {str(e)}")
        raise DeckUpdateError("Failed to update deck due to database error")

    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error updating deck {deck_id}: {str(e)}")
        raise DeckUpdateError("Failed to update deck: unexpected error")


def delete_deck(db: Session, deck_id: int) -> None:
    try:
        deck = db.get(Deck, deck_id)
        if deck is None:
            raise DeckNotFoundError("Deck not found")

        db.delete(deck)
        db.flush()
        db.commit()

        logger.info(f"Deleted deck: id={deck_id}")

    except DeckNotFoundError:
        db.rollback()
        raise

    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error deleting deck {deck_id}: {str(e)}")
        raise DeckDeleteError("Failed to delete deck: data integrity violation")

    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error deleting deck {deck_id}: {str(e)}")
        raise DeckDeleteError("Failed to delete deck due to database error")

    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error deleting deck {deck_id}: {str(e)}")
        raise DeckDeleteError("Failed to delete deck: unexpected error")
