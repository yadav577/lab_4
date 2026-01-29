"""Simple SQLAlchemy demo — safe to run repeatedly.

Behaviours:
- creates `data.db` (SQLite) in the workspace root
- avoids inserting duplicate users (checks by email)
- Windows-console safe (handles encoding)
"""
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
import sys
from typing import Iterable


def safe_print(*args, sep: str = " ", end: str = "\n", file=None) -> None:
    if file is None:
        file = sys.stdout
    text = sep.join(str(a) for a in args) + end
    enc = getattr(file, "encoding", None) or "utf-8"
    try:
        file.buffer.write(text.encode(enc, errors="replace"))
    except Exception:
        file.write(text.encode(enc, errors="replace").decode(enc))
    try:
        file.flush()
    except Exception:
        pass

DB_URL = 'sqlite:///data.db'
engine = create_engine(DB_URL, echo=False, future=True)
Base = declarative_base()


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    course = Column(String)


def ensure_tables() -> None:
    Base.metadata.create_all(engine)


def upsert_users(session, users: Iterable[dict]) -> None:
    """Insert users if they don't exist (by email)."""
    for u in users:
        if not session.query(User).filter_by(email=u['email']).first():
            session.add(User(**u))


def print_all(session) -> None:
    for user in session.query(User).order_by(User.id).all():
        safe_print(user.id, user.name, user.email, user.course)


def main() -> int:
    ensure_tables()
    Session = sessionmaker(bind=engine)
    session = Session()

    default_users = [
        {"name":"BE Computer","email":"be@ncit.edu","course":"Engineering"},
        {"name":"BSc CSIT","email":"csit@ncit.edu","course":"Science"},
        {"name":"BIT","email":"bit@ncit.edu","course":"IT"},
    ]

    try:
        upsert_users(session, default_users)
        session.commit()

        safe_print("\n✅ All Users:")
        print_all(session)

        # Update one
        user = session.query(User).filter_by(name='BIT').first()
        if user:
            user.course = "Information Technology"
            session.commit()

        safe_print("\n🔧 After Update:")
        safe_print(session.query(User).filter_by(name='BIT').first().course)

        # Delete one
        user = session.query(User).filter_by(name='BSc CSIT').first()
        if user:
            session.delete(user)
            session.commit()

        safe_print("\n🗑️ After Deletion:")
        print_all(session)

    except Exception as exc:
        safe_print("❌ Unexpected error:", exc, file=sys.stderr)
        return 1

    return 0


if __name__ == '__main__':
    raise SystemExit(main())