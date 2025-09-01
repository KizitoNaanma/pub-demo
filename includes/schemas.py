from pydantic import BaseModel



class CreatorSchema(BaseModel):
    id: str
    slate_id: str
    userame: str
    email: str
    
class PublisherUserTracker(BaseModel):
    id: str
    name: str
    auth_user_id: str
    
    
    