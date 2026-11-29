from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import Exhibit, Hall, TransferAct

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="University Museum Exhibits Registry",
    description="ИС учета экспонатов музея университета (DevOps СӨЖ №15, вариант 42)",
    version="1.0.0",
)


class HallCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    min_temp_c: float = Field(18.0, ge=-20.0, le=50.0)
    max_temp_c: float = Field(22.0, ge=-20.0, le=50.0)
    humidity_pct: float = Field(50.0, ge=0.0, le=100.0)


class HallResponse(HallCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ExhibitCreate(BaseModel):
    inventory_number: str = Field(..., min_length=2, max_length=64)
    title: str = Field(..., min_length=2, max_length=200)
    era: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    hall_id: int


class ExhibitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    inventory_number: str
    title: str
    era: str
    description: Optional[str]
    hall_id: int


class TransferActCreate(BaseModel):
    act_number: str = Field(..., min_length=2, max_length=64)
    exhibit_id: int
    source_party: str = Field(..., min_length=2, max_length=180)
    receiver_name: str = Field(..., min_length=2, max_length=180)
    storage_conditions: str = Field(..., min_length=2, max_length=255)


class TransferActResponse(TransferActCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.get("/health", tags=["Monitoring"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "error", "database": "unreachable", "reason": str(exc)},
        )


@app.post("/halls", response_model=HallResponse, status_code=status.HTTP_201_CREATED, tags=["Halls"])
def create_hall(payload: HallCreate, db: Session = Depends(get_db)):
    if payload.min_temp_c > payload.max_temp_c:
        raise HTTPException(status_code=400, detail="min_temp_c cannot exceed max_temp_c")
    hall = Hall(**payload.model_dump())
    db.add(hall)
    try:
        db.commit()
        db.refresh(hall)
        return hall
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Hall already exists or violates constraints")


@app.get("/halls", response_model=List[HallResponse], tags=["Halls"])
def list_halls(db: Session = Depends(get_db)):
    return db.query(Hall).all()


@app.post("/exhibits", response_model=ExhibitResponse, status_code=status.HTTP_201_CREATED, tags=["Exhibits"])
def create_exhibit(payload: ExhibitCreate, db: Session = Depends(get_db)):
    hall = db.query(Hall).filter(Hall.id == payload.hall_id).first()
    if not hall:
        raise HTTPException(status_code=404, detail="Target hall not found")
    exhibit = Exhibit(**payload.model_dump())
    db.add(exhibit)
    try:
        db.commit()
        db.refresh(exhibit)
        return exhibit
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate inventory_number or integrity error")


@app.get("/exhibits", response_model=List[ExhibitResponse], tags=["Exhibits"])
def list_exhibits(era: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Exhibit)
    if era:
        query = query.filter(Exhibit.era.ilike(f"%{era}%"))
    return query.all()


@app.post("/acts", response_model=TransferActResponse, status_code=status.HTTP_201_CREATED, tags=["Transfer Acts"])
def create_transfer_act(payload: TransferActCreate, db: Session = Depends(get_db)):
    exhibit = db.query(Exhibit).filter(Exhibit.id == payload.exhibit_id).first()
    if not exhibit:
        raise HTTPException(status_code=404, detail="Exhibit not found")
    act = TransferAct(**payload.model_dump())
    db.add(act)
    try:
        db.commit()
        db.refresh(act)
        return act
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate act_number or integrity error")


@app.get("/acts", response_model=List[TransferActResponse], tags=["Transfer Acts"])
def list_transfer_acts(db: Session = Depends(get_db)):
    return db.query(TransferAct).all()
