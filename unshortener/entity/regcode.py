from pydantic import BaseModel

class RegistrationCode(BaseModel):
    code: str
    alias: str
    
