from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.document import DocumentStatus

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id:int
    filename:str
    status:DocumentStatus
    created_at:datetime