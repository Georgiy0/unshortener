from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import mapped_column, Mapped

Base = declarative_base()

class ModelMixin:
    id: Mapped[int] = mapped_column(primary_key=True)

    