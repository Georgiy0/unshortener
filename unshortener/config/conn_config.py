from pydantic import BaseModel

from typing import Optional

class ConnectionConfig(BaseModel):
    sqlconn: str