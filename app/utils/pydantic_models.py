from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BookAdditionRecord(BaseModel):
    user_profile: str
    book_id: str
    book_name: Optional[str]
    book_cover_url:Optional[str]
    categories:Optional[list]
    date: str = str(datetime.now().date())

