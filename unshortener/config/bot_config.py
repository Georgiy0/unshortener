from pydantic import BaseModel
from .conn_config import ConnectionConfig

class BotConfig(BaseModel):
    conn_config: ConnectionConfig
    token: str
    unshortener_url: str
    logs_path: str

