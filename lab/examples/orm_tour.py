"""The same patient table through SQLAlchemy's ORM, and through psycopg2 on Postgres."""

import os

from sqlalchemy import ForeignKey, create_engine, select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
    selectinload,
)


class Base(DeclarativeBase):
    pass


class Patient(Base):
    __tablename__ = "orm_patient"
    patient_id: Mapped[str] = mapped_column(primary_key=True)
    visits: Mapped[list["Visit"]] = relationship(order_by="Visit.day")


class Visit(Base):
    __tablename__ = "orm_visit"
    patient_id: Mapped[str] = mapped_column(
        ForeignKey("orm_patient.patient_id"), primary_key=True
    )
    day: Mapped[int] = mapped_column(primary_key=True)
    ecog: Mapped[int]


engine = create_engine("sqlite://")
Base.metadata.create_all(engine)
with Session(engine) as db:
    db.add(Patient(patient_id="Leela", visits=[Visit(day=0, ecog=1), Visit(day=56, ecog=2)]))
    db.commit()
    # selectinload fetches all visits in one extra query, not one query per patient
    for p in db.scalars(select(Patient).options(selectinload(Patient.visits))):
        print("ORM:", p.patient_id, [(v.day, v.ecog) for v in p.visits])

if url := os.environ.get("POSTGRES_URL"):
    import psycopg2

    nasty = "x'; DROP TABLE patient; --"
    with psycopg2.connect(url) as link, link.cursor() as cur:
        cur.execute("SELECT %s::text", (nasty,))  # a value, never part of the command
        print("psycopg2:", cur.fetchone()[0])
