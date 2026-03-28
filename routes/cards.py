from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.session import get_db
from schemas.card import CardCreate, CardResponse, CardUpdate
from services import card_service
from services.card_service import CardCreationError, CardDeleteError, CardFetchError, CardNotFoundError, CardUpdateError, DeckNotFoundError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get(
	"/{deck_id}/cards/{card_id}",
	response_model=CardResponse,
	status_code=status.HTTP_200_OK,
	summary="Get a card",
	description="Retrieve a single card by deck id and card id",
	responses={
		200: {"description": "Card fetched successfully"},
		404: {"description": "Deck or card not found"},
		500: {"description": "Internal server error"},
	},
)
def get_card(
	deck_id: int,
	card_id: int,
	db: Session = Depends(get_db),
) -> CardResponse:
	try:
		card = card_service.get_card_in_deck(db, deck_id, card_id)
		return card

	except DeckNotFoundError as e:
		logger.warning(f"Card fetch failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardNotFoundError as e:
		logger.warning(f"Card fetch failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardFetchError as e:
		logger.error(f"Card fetch failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail=str(e),
		)

	except Exception as e:
		logger.error(f"Unexpected error in get_card route for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="An unexpected error occurred while fetching the card",
		)

@router.delete(
	"/{deck_id}/cards/{card_id}",
	status_code=status.HTTP_204_NO_CONTENT,
	summary="Delete a card",
	description="Delete a specific card by deck id and card id",
	responses={
		204: {"description": "Card deleted successfully"},
		404: {"description": "Deck or card not found"},
		500: {"description": "Internal server error"},
	},
)
def delete_card(
	deck_id: int,
	card_id: int,
	db: Session = Depends(get_db),
) -> None:
	try:
		card_service.delete_card_in_deck(db, deck_id, card_id)
		return None

	except DeckNotFoundError as e:
		logger.warning(f"Card delete failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardNotFoundError as e:
		logger.warning(f"Card delete failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardDeleteError as e:
		logger.error(f"Card delete failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail=str(e),
		)

	except Exception as e:
		logger.error(f"Unexpected error in delete_card route for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="An unexpected error occurred while deleting the card",
		)

@router.patch(
	"/{deck_id}/cards/{card_id}",
	response_model=CardResponse,
	status_code=status.HTTP_200_OK,
	summary="Update card information",
	description="Edit card front and/or back text by deck id and card id",
	responses={
		200: {"description": "Card updated successfully"},
		400: {"description": "Invalid update data"},
		404: {"description": "Deck or card not found"},
		500: {"description": "Internal server error"},
	},
)
def edit_card(
	deck_id: int,
	card_id: int,
	data: CardUpdate,
	db: Session = Depends(get_db),
) -> CardResponse:
	try:
		card = card_service.update_card_in_deck(db, deck_id, card_id, data)
		return card

	except DeckNotFoundError as e:
		logger.warning(f"Card update failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardNotFoundError as e:
		logger.warning(f"Card update failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardUpdateError as e:
		logger.warning(f"Card update failed for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail=str(e),
		)

	except Exception as e:
		logger.error(f"Unexpected error in edit_card route for deck {deck_id}, card {card_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="An unexpected error occurred while updating the card",
		)


@router.get(
	"/{deck_id}/cards",
	response_model=list[CardResponse],
	status_code=status.HTTP_200_OK,
	summary="List cards in a deck",
	description="Retrieve all cards that belong to the specified deck",
	responses={
		200: {"description": "Cards fetched successfully"},
		404: {"description": "Deck not found"},
		500: {"description": "Internal server error"},
	},
)
def get_cards_by_deck(
	deck_id: int,
	db: Session = Depends(get_db),
) -> list[CardResponse]:
	try:
		cards = card_service.list_cards_in_deck(db, deck_id)
		return cards

	except DeckNotFoundError as e:
		logger.warning(f"Card fetch failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardFetchError as e:
		logger.error(f"Card fetch failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail=str(e),
		)

	except Exception as e:
		logger.error(f"Unexpected error in get_cards_by_deck route for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="An unexpected error occurred while fetching cards",
		)


@router.post(
	"/{deck_id}/cards",
	response_model=CardResponse,
	status_code=status.HTTP_201_CREATED,
	summary="Create a card in a deck",
	description="Create a new flashcard inside the specified deck",
	responses={
		201: {"description": "Card successfully created"},
		400: {"description": "Invalid input data"},
		404: {"description": "Deck not found"},
		500: {"description": "Internal server error"},
	},
)
def create_card(
	deck_id: int,
	data: CardCreate,
	db: Session = Depends(get_db),
) -> CardResponse:
	try:
		card = card_service.create_card_in_deck(db, deck_id, data)
		return card

	except DeckNotFoundError as e:
		logger.warning(f"Card creation failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail=str(e),
		)

	except CardCreationError as e:
		logger.warning(f"Card creation failed for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail=str(e),
		)

	except Exception as e:
		logger.error(f"Unexpected error in create_card route for deck {deck_id}: {str(e)}")
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="An unexpected error occurred while creating the card",
		)
