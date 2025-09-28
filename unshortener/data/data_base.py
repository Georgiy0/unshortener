from abc import ABC, abstractmethod
from ..entity import User, RegistrationCode, Link, Hit

from typing import List

class DataBase(ABC):
    @abstractmethod
    def initdb(self) -> None:
        pass

    @abstractmethod
    def use_regcode(self, code: str) -> str | None:
        pass

    @abstractmethod
    def add_regcode(self, code: str, alias: str) -> None:
        pass

    @abstractmethod
    def add_user(self, chat_id: int, alias: str) -> None:
        pass

    @abstractmethod
    def get_user(self, chat_id: int) -> None:
        pass

    @abstractmethod
    def get_link_by_name(self, name: str) -> Link | None:
        pass

    @abstractmethod
    def get_link_by_short_path(self, short_path: str) -> Link | None:
        pass

    @abstractmethod
    def add_link(self, link: Link) -> None:
        pass

    @abstractmethod
    def add_hit(self, link: Link, ip: str) -> None:
        pass

    @abstractmethod
    def get_links(self) -> List[Link]:
        pass

    @abstractmethod
    def get_hits(self) -> List[Hit]:
        pass