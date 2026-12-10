from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

# NIM 123140180 digit terakhir 0, maka A = 5
A = 5

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22030"])
    nama: str = Field(min_length=3, examples=["Kecerdasan Buatan"])
    sks: int = Field(ge=1, le=6, examples=[3])


def cari(kode: str) -> dict | None:
    return next((m for m in DATA if m["kode"] == kode), None)

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

nama = "Mega"
@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}! Selamat datang di API KRS"}

# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)

@app.get("/matkul", response_model=list[MatkulIn])
def daftar_matkul(
    sks: Annotated[int | None, Query(ge=1, le=6)] = None,
    batas: Annotated[int, Query(ge=1)] = 5 + A,
):
    hasil = DATA if sks is None else [m for m in DATA if m["sks"] == sks]
    return hasil[:batas]
# TODO 2: GET /matkul/{kode}, 404 bila tidak ada

@app.get("/matkul/{kode}", response_model=MatkulIn)
def detail_matkul(kode: str):
    matkul = cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")
    return matkul
# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)

@app.post("/matkul", response_model=MatkulIn, status_code=status.HTTP_201_CREATED)
def tambah_matkul(data: MatkulIn):
    if cari(data.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {data.kode} sudah ada")
    baru = data.model_dump()
    DATA.append(baru)
    return baru
# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)

@app.put("/matkul/{kode}", response_model=MatkulIn)
def ubah_matkul(kode: str, data: MatkulIn):
    matkul = cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")
    if data.kode != kode:
        raise HTTPException(status_code=400, detail="Kode pada body harus sama dengan kode pada URL")
    matkul.update(data.model_dump())
    return matkul

@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str, data: MatkulIn):
    matkul = cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")
    if data.kode != kode or data.nama != matkul["nama"]:
        raise HTTPException(status_code=400, detail="Kode dan nama pada body harus sama dengan data yang mau dihapus")
    DATA.remove(matkul)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
