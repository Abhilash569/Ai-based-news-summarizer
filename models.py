"""SQLAlchemy models for SmartNews application."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

Base = declarative_base()


class Article(Base):
    """Article model for storing news articles with summaries and metadata."""
    
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    url = Column(String(1000), nullable=False, unique=True)
    source = Column(String(200), nullable=True)
    published_at = Column(DateTime, nullable=True)
    content = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    category = Column(String(100), default='general')
    sentiment = Column(Float, default=0.0)  # -1.0 to 1.0
    image_url = Column(String(1000), nullable=True)  # Article image URL
    fetched_at = Column(DateTime, default=datetime.utcnow)
    
    # Ensure URL uniqueness
    __table_args__ = (UniqueConstraint('url', name='_url_uc'),)
    
    def __repr__(self):
        return f'<Article {self.id}: {self.title[:50]}...>'
    
    def to_dict(self):
        """Convert article to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'url': self.url,
            'source': self.source,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'content': self.content,
            'summary': self.summary,
            'category': self.category,
            'sentiment': self.sentiment,
            'image_url': self.image_url,
            'fetched_at': self.fetched_at.isoformat() if self.fetched_at else None
        }


def create_database_engine(database_url):
    """Create and return database engine."""
    engine = create_engine(database_url, echo=False)
    return engine


def create_tables(engine):
    """Create all tables in the database."""
    Base.metadata.create_all(engine)


def get_session_maker(engine):
    """Get SQLAlchemy session maker."""
    return sessionmaker(bind=engine)