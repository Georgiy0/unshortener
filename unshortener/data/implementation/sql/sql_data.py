from ...data_base import DataBase

from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import sessionmaker, Session

from .alchemy_data import Base, UserModel, RegistrationCodeModel, LinkModel, HitModel
from ....entity import *

from datetime import datetime
from datetime import timezone

class SqlData(DataBase):
    def __init__(self, conn: str) -> None:
        super().__init__()
        self.__connection_string = conn
        self.__engine = create_engine(self.__connection_string)
        self.__session_maker = sessionmaker(autoflush=False, bind=self.__engine)

    def initdb(self):
        Base.metadata.create_all(self.__engine)

    def use_regcode(self, code) -> str | None:
        with self.__session_maker() as session:
            stmt = select(RegistrationCodeModel).where(RegistrationCodeModel.code == code)
            result = session.execute(stmt)
            result = list(result.scalars())
            print(result)
            if len(result) != 1:
                return None
            
            regcode = result[0]
            session.delete(regcode)
            session.commit()

            return regcode.name

    def add_regcode(self, code, alias):
        with self.__session_maker() as session:
            regcode = RegistrationCodeModel()
            regcode.name = alias
            regcode.code = code
            session.add(regcode)
            session.commit()

    def add_user(self, chat_id, alias):
        with self.__session_maker() as session:
            user = UserModel()
            user.chat_id = str(chat_id)
            user.alias = alias
            session.add(user)
            session.commit()

    def get_user(self, chat_id):
        with self.__session_maker() as session:
            stmt = select(UserModel).where(UserModel.chat_id == str(chat_id))
            result = session.execute(stmt)
            result = list(result.scalars())
            if len(result) != 1:
                return None
            user_model = result[0]
            return User(id=user_model.id, chat_id=int(user_model.chat_id), alias=user_model.alias)

    def get_link_by_name(self, name):
        with self.__session_maker() as session:
            stmt = select(LinkModel).where(LinkModel.name == name)
            result = session.execute(stmt)
            result = list(result.scalars())
            if len(result) == 1:
                return result[0]
            return None

    def get_link_by_short_path(self, short_path):
        with self.__session_maker() as session:
            stmt = select(LinkModel).where(LinkModel.short_path == short_path)
            result = session.execute(stmt)
            result = list(result.scalars())
            if len(result) == 1:
                return result[0]
            return None

    def add_link(self, link):
        with self.__session_maker() as session:
            link_model = LinkModel()
            link_model.user_id = link.user_id
            link_model.name = link.name
            link_model.short_path = link.short_path
            link_model.url = link.url

            session.add(link_model)
            session.commit()

    def add_hit(self, link, ip):
        with self.__session_maker() as session:
            hit_model = HitModel()
            hit_model.link_id = link.id
            hit_model.timestamp = datetime.now(timezone.utc)
            hit_model.ip = ip

            session.add(hit_model)
            session.commit()

    def get_links(self):
        with self.__session_maker() as session:
            stmt = select(LinkModel)
            
            result = list(session.execute(stmt).scalars())
            return [Link(id=l.id, name=l.name, url=l.url, short_path=l.short_path, user_id=l.user_id) for l in result]

    def get_hits(self):
        with self.__session_maker() as session:
            stmt = select(HitModel).order_by(HitModel.timestamp)
            
            result = list(session.execute(stmt).scalars())

            return [Hit(id=h.id, timestamp=h.timestamp, ip=h.ip, link_id=h.link_id) for h in result]

