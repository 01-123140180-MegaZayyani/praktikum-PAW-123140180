from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import engine
from app.models import Matkul

with Session(engine) as db:
    ada = db.scalar(select(Matkul).where(Matkul.kode == "IF25-30002"))
    if ada:
        print("Sudah ada di basis data:", ada.kode, ada.nama)
    else:
        db.add(Matkul(kode="IF25-30002", nama="Sistem Terdistribusi", sks=3))
        # db.commit()
        print("Ditambahkan.")