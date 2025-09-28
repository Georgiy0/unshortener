from .model_base import Base, ModelMixin

from sqlalchemy.orm import mapped_column, Mapped

class RegistrationCodeModel(Base, ModelMixin):
    __tablename__ = "regcode"
    code: Mapped[str] = mapped_column()
    name: Mapped[str] = mapped_column()

