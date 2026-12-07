from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Chat(Base):
    __tablename__ = 'bot'

    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column()
    is_active: Mapped[bool] = mapped_column(default=False)
    