from pydantic import BaseModel

from datetime import datetime

class Hit(BaseModel):
    id: int
    link_id: int
    timestamp: datetime
    ip: str

    