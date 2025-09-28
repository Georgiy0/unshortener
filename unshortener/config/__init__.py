from .conn_config import ConnectionConfig
from .bot_config import BotConfig
from .api_config import ApiConfig

import os

def read_bot_config(path: str) -> BotConfig:
    if not os.path.isfile(path):
        raise ValueError(f"Invalid file path")
    with open(path, 'rb') as fp:
        raw = fp.read()
        return BotConfig.model_validate_json(raw)
    
def read_api_config(path: str) -> ApiConfig:
    if not os.path.isfile(path):
        raise ValueError(f"Invalid file path")
    with open(path, 'rb') as fp:
        raw = fp.read()
        return ApiConfig.model_validate_json(raw)