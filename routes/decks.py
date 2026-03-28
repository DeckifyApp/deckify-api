from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.session import get_db
from schemas.deck import DeckCreate, DeckResponse, DeckUpdate
from services import deck_service
from services.deck_service import DeckCreationError, DeckDeleteError, DeckFetchError, DeckNotFoundError, DeckUpdateError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get(
    "/{deck_id}",
    response_model=DeckResponse,
    status_code=status.HTTP_200_OK,
    summary="Get deck metadata",
    description="Retrieve metadata for a single deck by id",
    responses={
        200: {"description": "Deck fetched successfully"},
        404: {"description": "Deck not found"},
        500: {"description": "Internal server error"}
    }
)
def get_deck(
    deck_id: int,
    db: Session = Depends(get_db)
) -> DeckResponse:
    try:
        deck = deck_service.get_deck_by_id(db, deck_id)
        return deck

    except DeckNotFoundError as e:
        logger.warning(f"Deck fetch failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    except DeckFetchError as e:
        logger.error(f"Deck fetch failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error in get_deck route: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while fetching the deck"
        )

@router.delete(
    "/{deck_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a deck",
    description="Delete a deck by its id",
    responses={
        204: {"description": "Deck deleted successfully"},
        404: {"description": "Deck not found"},
        500: {"description": "Internal server error"}
    }
)
def delete_deck(
    deck_id: int,
    db: Session = Depends(get_db)
) -> None:
    try:
        deck_service.delete_deck(db, deck_id)
        return None

    except DeckNotFoundError as e:
        logger.warning(f"Deck delete failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    except DeckDeleteError as e:
        logger.error(f"Deck delete failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error in delete_deck route: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while deleting the deck"
        )

@router.patch(
    "/{deck_id}",
    response_model=DeckResponse,
    status_code=status.HTTP_200_OK,
    summary="Update deck information",
    description="Edit deck title and/or description by deck id",
    responses={
        200: {"description": "Deck updated successfully"},
        400: {"description": "Invalid update data"},
        404: {"description": "Deck not found"},
        500: {"description": "Internal server error"}
    }
)
def edit_deck(
    deck_id: int,
    data: DeckUpdate,
    db: Session = Depends(get_db)
) -> DeckResponse:
    try:
        deck = deck_service.update_deck(db, deck_id, data)
        return deck

    except DeckNotFoundError as e:
        logger.warning(f"Deck update failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

    except DeckUpdateError as e:
        logger.warning(f"Deck update failed for id={deck_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error in edit_deck route: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while updating the deck"
        )

@router.get(
    "/",
    response_model=list[DeckResponse],
    status_code=status.HTTP_200_OK,
    summary="List all decks",
    description="Retrieve all existing flashcard decks",
    responses={
        200: {"description": "Decks fetched successfully"},
        500: {"description": "Internal server error"}
    }
)
def get_decks(
    db: Session = Depends(get_db)
) -> list[DeckResponse]:
    try:
        decks = deck_service.list_decks(db)
        return decks

    except DeckFetchError as e:
        logger.error(f"Deck fetch failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error in get_decks route: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while fetching decks"
        )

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
