from sqlalchemy import Column, Integer, String, BigInteger
from .database import Base

class URLItem(Base):
    __tablename__ = "urls"

    # The unique ID for the database row
    id = Column(Integer, primary_key=True, index=True)
    
    # The real URL (e.g., https://google.com)
    original_url = Column(String, nullable=False)
    
    # The short version (e.g., "abc123")
    short_code = Column(String, unique=True, index=True)
    
    # How many times it was visited
    click_count = Column(BigInteger, default=0)