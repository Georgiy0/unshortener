from .model_base import Base, ModelMixin

from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship, mapped_column, Mapped

from typing import List

from datetime import datetime    
    
class UserModel(Base, ModelMixin):
    __tablename__ = "botuser"
    chat_id: Mapped[str] = mapped_column()
    alias: Mapped[str] = mapped_column()
    links: Mapped[List['LinkModel']] = relationship()


class LinkModel(Base, ModelMixin):
    __tablename__ = "link"
    user_id: Mapped[int] = mapped_column(ForeignKey("botuser.id"))
    user: Mapped['UserModel'] = relationship(back_populates="links")

    url: Mapped[str] = mapped_column()
    short_path: Mapped[str] = mapped_column()
    name: Mapped[str] = mapped_column()

    hits: Mapped[List['HitModel']] = relationship()


class HitModel(Base, ModelMixin):
    __tablename__ = "hit"
    link_id: Mapped[int] = mapped_column(ForeignKey("link.id"))
    link: Mapped['LinkModel'] = relationship(back_populates="hits")

    timestamp: Mapped[datetime] = mapped_column()
    ip: Mapped[str] = mapped_column()

