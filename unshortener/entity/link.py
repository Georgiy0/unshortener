from pydantic import BaseModel

class Link(BaseModel):
    id: int
    user_id: int

    url: str
    short_path: str
    name: str

