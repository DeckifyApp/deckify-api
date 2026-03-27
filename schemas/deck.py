from pydantic import BaseModel, Field, field_validator, model_validator
from datetime import datetime
import html

class DeckCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Deck title",
        examples=["My Python Flashcards"]
    )
    description: str | None = Field(
        None,
        max_length=1000,
        description="Optional deck description"
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty or only whitespace")
        v = html.escape(v)
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            v = html.escape(v) if v else None
        return v if v else None

class DeckResponse(BaseModel):
    id: int
    title: str
    description: str | None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class DeckUpdate(BaseModel):
    title: str | None = Field(
        None,
        min_length=1,
        max_length=200,
        description="Updated deck title",
        examples=["Advanced Python Flashcards"],
    )
    description: str | None = Field(
        None,
        max_length=1000,
        description="Updated deck description (set null to clear)",
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty or only whitespace")
        return html.escape(v)

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return html.escape(v) if v else None

    @model_validator(mode="after")
    def validate_at_least_one_field(self) -> "DeckUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self
