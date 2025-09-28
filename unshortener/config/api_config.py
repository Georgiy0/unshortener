from pydantic import BaseModel
from .conn_config import ConnectionConfig

class ApiConfig(BaseModel):
    conn_config: ConnectionConfig
    logs_path: str

