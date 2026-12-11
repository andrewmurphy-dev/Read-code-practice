from datetime import date

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Entry(Base):
    __tablename__ = "entries"
    __table_args__ = (UniqueConstraint("source", "read_on"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(200))
    takeaway: Mapped[str] = mapped_column(String(1000))
    minutes: Mapped[int]
    read_on: Mapped[date] = mapped_column(index=True)
