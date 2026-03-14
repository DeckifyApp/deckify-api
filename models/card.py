from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db.base import Base

class Card(Base):
    __tablename__ = "cards"
    id = Column(Integer, primary_key=True)
    front = Column(String, nullable=False)
    back = Column(String, nullable=False)
    deck_id = Column(Integer, ForeignKey("decks.id"), nullable=False)
    deck = relationship("Deck", back_populates="cards")
