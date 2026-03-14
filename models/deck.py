from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from db.base import Base

class Deck(Base):
    __tablename__ = "decks"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String)
    cards = relationship("Card", back_populates="deck", cascade="all, delete")
