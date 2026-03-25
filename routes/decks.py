from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.session import get_db
from schemas.deck import DeckCreate, DeckResponse
from services import deck_service
from services.deck_service import DeckCreationError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post(
    "/",
    response_model=DeckResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new deck",
    description="Create a new flashcard deck with title and optional description",
    responses={
        201: {"description": "Deck successfully created"},
        400: {"description": "Invalid input data"},
        500: {"description": "Internal server error"}
    }
)
def create_deck(
    data: DeckCreate,
    db: Session = Depends(get_db)
) -> DeckResponse:
    try:
        deck = deck_service.create_deck(db, data)
        return deck

    except DeckCreationError as e:
        logger.warning(f"Deck creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error in create_deck route: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while creating the deck"
        )
