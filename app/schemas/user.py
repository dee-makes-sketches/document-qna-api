from pydantic import BaseModel, EmailStr, ConfigDict

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id:int
    email:EmailStr
