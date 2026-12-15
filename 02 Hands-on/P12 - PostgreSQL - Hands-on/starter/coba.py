from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import engine
from app.models import Matkul

with Session(engine) as db:
    for m in db.scalars(select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)):
        print(m.kode, m.nama, m.sks)