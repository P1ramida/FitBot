from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import BigInteger, DateTime, func, ForeignKey, Date, String, text
import enum

class Base(DeclarativeBase):
    pass


class GoalEnum(str, enum.Enum):
    lose_weight = "lose_weight"
    gain_weight = "gain_weight"


class GenderEnum(str, enum.Enum):
    Man = 'man'
    Woman = 'woman'


class TaskTypeEnum(str, enum.Enum):
    text = 'text'
    photo = 'photo'


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True)
    username: Mapped[str]
    height: Mapped[int] = mapped_column()
    weight: Mapped[float] = mapped_column()
    age: Mapped[int] = mapped_column()
    goal: Mapped[GoalEnum] = mapped_column(String(20), nullable=False)
    gender: Mapped[GenderEnum] = mapped_column(String(5), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    points: Mapped[int] = mapped_column(default=0)
    avatar_path: Mapped[str] = mapped_column(String, nullable=True)
    
    tasks: Mapped[list["UserTask"]] = relationship(back_populates="user")


class Tasks(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    bot_answer: Mapped[str] = mapped_column(nullable=True)
    type: Mapped[TaskTypeEnum] = mapped_column(String(5), nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    points: Mapped[int] = mapped_column(nullable=False)
    is_required: Mapped[bool] = mapped_column(nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    
    user_tasks: Mapped[list["UserTask"]] = relationship(back_populates="task")


class UserTask(Base):
    __tablename__ = "user_tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"), nullable=False)
    date: Mapped[Date] = mapped_column(Date, nullable=False)

    user: Mapped["Users"] = relationship(back_populates="tasks")
    task: Mapped["Tasks"] = relationship(back_populates="user_tasks")


class ApiToken(Base):
    __tablename__ = "api_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False, default='Default token')
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=text("NOW()"),
        nullable=False,
    )
    expired_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=text("NOW() + INTERVAL '30 days' "),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False, )

    def is_expired(self) -> bool:
        return datetime.now() > self.expired_at
    
    def is_valid(self) -> bool:
        return self.is_active and not self.is_expired()