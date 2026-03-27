from pydantic import BaseModel, Field, field_validator, model_validator
import html


class CardCreate(BaseModel):
	front: str = Field(
		...,
		min_length=1,
		max_length=1000,
		description="Card front text",
		examples=["What is polymorphism?"],
	)
	back: str = Field(
		...,
		min_length=1,
		max_length=2000,
		description="Card back text",
		examples=["The ability of different objects to respond to the same method call."],
	)

	@field_validator("front", "back")
	@classmethod
	def validate_text_fields(cls, value: str) -> str:
		value = value.strip()
		if not value:
			raise ValueError("Card text cannot be empty or only whitespace")
		return html.escape(value)


class CardResponse(BaseModel):
	id: int
	front: str
	back: str
	deck_id: int

	model_config = {"from_attributes": True}


class CardUpdate(BaseModel):
	front: str | None = Field(
		None,
		min_length=1,
		max_length=1000,
		description="Updated card front text",
	)
	back: str | None = Field(
		None,
		min_length=1,
		max_length=2000,
		description="Updated card back text",
	)

	@field_validator("front", "back")
	@classmethod
	def validate_text_fields(cls, value: str | None) -> str | None:
		if value is None:
			return None
		value = value.strip()
		if not value:
			raise ValueError("Card text cannot be empty or only whitespace")
		return html.escape(value)

	@model_validator(mode="after")
	def validate_at_least_one_field(self) -> "CardUpdate":
		if not self.model_fields_set:
			raise ValueError("At least one field must be provided")
		return self
