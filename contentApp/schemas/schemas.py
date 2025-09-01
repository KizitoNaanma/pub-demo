from pydantic import BaseModel
from typing import Optional



class StandardCommonSchema(BaseModel):
    id: str
    name: str 


class SequenceSchema(BaseModel):
    number: int
    label: Optional[str]


