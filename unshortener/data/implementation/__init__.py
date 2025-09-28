from ..data_base import DataBase
from .sql import SqlData

def make_sql_data(connection_string: str) -> DataBase:
    return SqlData(connection_string)