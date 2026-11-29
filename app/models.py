from datetime import datetime, timezone
from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base


class Hall(Base):
    __tablename__ = "halls"
    __table_args__ = (
        CheckConstraint("min_temp_c <= max_temp_c", name="chk_hall_temp_range"),
        CheckConstraint("humidity_pct >= 0 AND humidity_pct <= 100", name="chk_hall_humidity"),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    min_temp_c = Column(Float, nullable=False, default=16.0)
    max_temp_c = Column(Float, nullable=False, default=24.0)
    humidity_pct = Column(Float, nullable=False, default=50.0)

    exhibits = relationship("Exhibit", back_populates="hall")


class Exhibit(Base):
    __tablename__ = "exhibits"

    id = Column(Integer, primary_key=True, index=True)
    inventory_number = Column(String(64), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    era = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    hall_id = Column(Integer, ForeignKey("halls.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    hall = relationship("Hall", back_populates="exhibits")
    transfer_acts = relationship("TransferAct", back_populates="exhibit", cascade="all, delete-orphan")


class TransferAct(Base):
    __tablename__ = "transfer_acts"

    id = Column(Integer, primary_key=True, index=True)
    act_number = Column(String(64), unique=True, nullable=False, index=True)
    exhibit_id = Column(Integer, ForeignKey("exhibits.id", ondelete="CASCADE"), nullable=False)
    source_party = Column(String(180), nullable=False)
    receiver_name = Column(String(180), nullable=False)
    storage_conditions = Column(String(255), nullable=False)
    received_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    exhibit = relationship("Exhibit", back_populates="transfer_acts")
