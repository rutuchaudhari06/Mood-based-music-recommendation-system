"""
SQLAlchemy models for Songs, Users, and UserFeedback.
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=True)

    # Relationships
    feedback = relationship("UserFeedback", back_populates="user", cascade="all, delete-orphan")


class Song(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    artist = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    vibe = Column(String, nullable=False, index=True)
    popularity_score = Column(Float, default=0.0)

    # Relationships
    feedback = relationship("UserFeedback", back_populates="song", cascade="all, delete-orphan")


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    song_id = Column(Integer, ForeignKey("songs.id", ondelete="CASCADE"), nullable=False)
    action = Column(String, nullable=False)  # 'like' or 'dislike'

    # Relationships
    user = relationship("User", back_populates="feedback")
    song = relationship("Song", back_populates="feedback")

    # Add unique constraint so a user can only have one feedback action per song
    __table_args__ = (
        UniqueConstraint('user_id', 'song_id', name='_user_song_feedback_uc'),
    )
