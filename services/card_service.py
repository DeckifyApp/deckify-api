from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models.card import Card
from models.deck import Deck
from schemas.card import CardCreate, CardUpdate
import logging

logger = logging.getLogger(__name__)


class CardServiceError(Exception):
	pass


class CardCreationError(CardServiceError):
	pass


class CardFetchError(CardServiceError):
	pass


class CardUpdateError(CardServiceError):
	pass


class CardDeleteError(CardServiceError):
	pass


class CardNotFoundError(CardServiceError):
	pass


class DeckNotFoundError(CardServiceError):
	pass


def get_card_in_deck(db: Session, deck_id: int, card_id: int) -> Card:
	try:
		deck = db.get(Deck, deck_id)
		if deck is None:
			raise DeckNotFoundError("Deck not found")

		card = db.query(Card).filter(Card.id == card_id, Card.deck_id == deck_id).first()
		if card is None:
			raise CardNotFoundError("Card not found in deck")

		logger.info(f"Fetched card: id={card_id}, deck_id={deck_id}")
		return card

	except (DeckNotFoundError, CardNotFoundError):
		raise

	except SQLAlchemyError as e:
		logger.error(f"Database error fetching card {card_id} in deck {deck_id}: {str(e)}")
		raise CardFetchError("Failed to fetch card due to database error")

	except Exception as e:
		logger.error(f"Unexpected error fetching card {card_id} in deck {deck_id}: {str(e)}")
		raise CardFetchError("Failed to fetch card: unexpected error")


def delete_card_in_deck(db: Session, deck_id: int, card_id: int) -> None:
	try:
		deck = db.get(Deck, deck_id)
		if deck is None:
			raise DeckNotFoundError("Deck not found")

		card = db.query(Card).filter(Card.id == card_id, Card.deck_id == deck_id).first()
		if card is None:
			raise CardNotFoundError("Card not found in deck")

		db.delete(card)
		db.flush()
		db.commit()

		logger.info(f"Deleted card: id={card_id}, deck_id={deck_id}")

	except (DeckNotFoundError, CardNotFoundError):
		db.rollback()
		raise

	except IntegrityError as e:
		db.rollback()
		logger.error(f"Integrity error deleting card {card_id} in deck {deck_id}: {str(e)}")
		raise CardDeleteError("Failed to delete card: data integrity violation")

	except SQLAlchemyError as e:
		db.rollback()
		logger.error(f"Database error deleting card {card_id} in deck {deck_id}: {str(e)}")
		raise CardDeleteError("Failed to delete card due to database error")

	except Exception as e:
		db.rollback()
		logger.error(f"Unexpected error deleting card {card_id} in deck {deck_id}: {str(e)}")
		raise CardDeleteError("Failed to delete card: unexpected error")


def update_card_in_deck(db: Session, deck_id: int, card_id: int, data: CardUpdate) -> Card:
	try:
		deck = db.get(Deck, deck_id)
		if deck is None:
			raise DeckNotFoundError("Deck not found")

		card = db.query(Card).filter(Card.id == card_id, Card.deck_id == deck_id).first()
		if card is None:
			raise CardNotFoundError("Card not found in deck")

		updates = data.model_dump(exclude_unset=True)
		for field, value in updates.items():
			setattr(card, field, value)

		db.flush()
		db.commit()
		db.refresh(card)

		logger.info(f"Updated card: id={card.id}, deck_id={card.deck_id}")
		return card

	except (DeckNotFoundError, CardNotFoundError):
		db.rollback()
		raise

	except IntegrityError as e:
		db.rollback()
		logger.error(f"Integrity error updating card {card_id} in deck {deck_id}: {str(e)}")
		raise CardUpdateError("Failed to update card: data integrity violation")

	except SQLAlchemyError as e:
		db.rollback()
		logger.error(f"Database error updating card {card_id} in deck {deck_id}: {str(e)}")
		raise CardUpdateError("Failed to update card due to database error")

	except Exception as e:
		db.rollback()
		logger.error(f"Unexpected error updating card {card_id} in deck {deck_id}: {str(e)}")
		raise CardUpdateError("Failed to update card: unexpected error")


def list_cards_in_deck(db: Session, deck_id: int) -> list[Card]:
	try:
		deck = db.get(Deck, deck_id)
		if deck is None:
			raise DeckNotFoundError("Deck not found")

		cards = db.query(Card).filter(Card.deck_id == deck_id).order_by(Card.id.asc()).all()
		logger.info(f"Fetched {len(cards)} card(s) for deck_id={deck_id}")
		return cards

	except DeckNotFoundError:
		raise

	except SQLAlchemyError as e:
		logger.error(f"Database error fetching cards for deck {deck_id}: {str(e)}")
		raise CardFetchError("Failed to fetch cards due to database error")

	except Exception as e:
		logger.error(f"Unexpected error fetching cards for deck {deck_id}: {str(e)}")
		raise CardFetchError("Failed to fetch cards: unexpected error")


def create_card_in_deck(db: Session, deck_id: int, data: CardCreate) -> Card:
	try:
		deck = db.get(Deck, deck_id)
		if deck is None:
			raise DeckNotFoundError("Deck not found")

		card = Card(
			front=data.front,
			back=data.back,
			deck_id=deck.id,
		)

		db.add(card)
		db.flush()
		db.commit()
		db.refresh(card)

		logger.info(f"Created card: id={card.id}, deck_id={card.deck_id}")
		return card

	except DeckNotFoundError:
		db.rollback()
		raise

	except IntegrityError as e:
		db.rollback()
		logger.error(f"Integrity error creating card in deck {deck_id}: {str(e)}")
		raise CardCreationError("Failed to create card: data integrity violation")

	except SQLAlchemyError as e:
		db.rollback()
		logger.error(f"Database error creating card in deck {deck_id}: {str(e)}")
		raise CardCreationError("Failed to create card due to database error")

	except Exception as e:
		db.rollback()
		logger.error(f"Unexpected error creating card in deck {deck_id}: {str(e)}")
		raise CardCreationError("Failed to create card: unexpected error")
