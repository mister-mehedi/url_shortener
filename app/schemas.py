from pydantic import BaseModel

# Schema for receiving data (User sends this)
class URLCreate(BaseModel):
    url: str

# Schema for sending data back (User receives this)
class URLResponse(BaseModel):
    short_code: str
    original_url: str

    class Config:
        from_attributes = True