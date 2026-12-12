
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.database.connection import Base


class SecurityEvent(Base):
    """Database model for security events."""

    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)

    event_type = Column(String(50), nullable=False, index=True)

    track_id = Column(Integer, nullable=False, index=True)

    label = Column(String(50), nullable=False)

    snapshot_path = Column(String(500), nullable=True)

    timestamp = Column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
