from __future__ import annotations

from pathlib import Path

from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class SimpleUser(Base):
    """Среднее №10 — SQLAlchemy для одной таблицы."""

    __tablename__ = "simple_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self) -> str:
        return f"SimpleUser(id={self.id}, name={self.name!r})"


class Author(Base):
    """Повышенное №1 — первая таблица связи one-to-many."""

    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    books: Mapped[list["Book"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )


class Book(Base):
    """Повышенное №1 — вторая таблица, связанная с Author."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))

    author: Mapped[Author] = relationship(back_populates="books")


def make_engine(db_path: str | Path):
    return create_engine(f"sqlite:///{Path(db_path)}", echo=False)


def init_orm_database(db_path: str | Path) -> None:
    engine = make_engine(db_path)
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()


def one_table_demo(db_path: str | Path) -> list[SimpleUser]:
    """Создаёт и читает записи одной SQLAlchemy-таблицы."""
    engine = make_engine(db_path)
    try:
        Base.metadata.create_all(engine)

        with Session(engine) as session:
            existing = session.scalars(select(SimpleUser)).all()
            if not existing:
                session.add_all(
                    [
                        SimpleUser(name="Никита"),
                        SimpleUser(name="Анна"),
                    ]
                )
                session.commit()

            users = list(
                session.scalars(
                    select(SimpleUser).order_by(SimpleUser.id)
                )
            )

            # Загружаем нужные поля до закрытия Session.
            for user in users:
                _ = user.id, user.name

            return users
    finally:
        engine.dispose()


def relationship_demo(db_path: str | Path) -> list[tuple[str, str]]:
    """Демонстрирует связь нескольких таблиц через SQLAlchemy ORM."""
    engine = make_engine(db_path)
    try:
        Base.metadata.create_all(engine)

        with Session(engine) as session:
            existing_author = session.scalars(select(Author)).first()

            if existing_author is None:
                author = Author(
                    name="Александр Пушкин",
                    books=[
                        Book(title="Капитанская дочка"),
                        Book(title="Евгений Онегин"),
                    ],
                )
                session.add(author)
                session.commit()

            rows = session.execute(
                select(Author.name, Book.title)
                .join(Book, Book.author_id == Author.id)
                .order_by(Book.id)
            ).all()

            return [(author_name, title) for author_name, title in rows]
    finally:
        engine.dispose()
