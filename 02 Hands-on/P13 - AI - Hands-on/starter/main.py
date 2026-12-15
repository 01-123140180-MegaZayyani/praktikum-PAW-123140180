import json
import os
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

MODE = os.environ.get("LLM_MODE", "tiruan").strip().lower()
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "").strip()
LLM_API_KEY = os.environ.get("LLM_API_KEY", "").strip()
LLM_MODEL = os.environ.get("LLM_MODEL", "gemini-2.5-flash").strip()

app = FastAPI(title="API Ringkas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

KategoriRingkasan = Literal["teknologi", "edukasi", "bisnis", "kesehatan", "umum"]

SISTEM_PROMPT = (
    "Kamu adalah asisten peringkas teks. Ringkas teks pengguna secara akurat dan objektif. "
    "Balas HANYA dalam format JSON valid tanpa teks tambahan maupun blok markdown, dengan struktur persis:\n"
    '{"poin": ["poin 1", "poin 2"], "kategori": "umum"}\n'
    "Aturan:\n"
    "- 'poin' berupa array string berisi minimal 1 dan maksimal 3 poin utama.\n"
    "- 'kategori' harus salah satu dari: teknologi, edukasi, bisnis, kesehatan, umum."
)


class TeksIn(BaseModel):
    teks: str = Field(..., min_length=50, max_length=4100)


class Ringkasan(BaseModel):
    poin: list[str] = Field(..., min_length=1, max_length=3)
    kategori: KategoriRingkasan


def _bersihkan_json(konten: str) -> str:
    teks = konten.strip()
    if teks.startswith("```"):
        baris = teks.splitlines()
        if baris and baris[0].startswith("```"):
            baris = baris[1:]
        if baris and baris[-1].strip() == "```":
            baris = baris[:-1]
        teks = "\n".join(baris).strip()
    return teks


async def tanya_llm(sistem: str, isi: str) -> Ringkasan:
    if not LLM_BASE_URL or not LLM_API_KEY:
        raise HTTPException(
            status_code=502,
            detail="Konfigurasi LLM_BASE_URL atau LLM_API_KEY di .env belum lengkap.",
        )

    url = f"{LLM_BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LLM_API_KEY}",
    }
    payload = {
        "model": LLM_MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": isi},
        ],
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        konten_mentah = data["choices"][0]["message"]["content"]
        if not isinstance(konten_mentah, str):
            raise ValueError("Konten respons LLM bukan string.")

        json_str = _bersihkan_json(konten_mentah)
        return Ringkasan.model_validate_json(json_str)

    except HTTPException:
        raise
    except (
        httpx.HTTPError,
        KeyError,
        IndexError,
        TypeError,
        json.JSONDecodeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Gagal memproses respons LLM: {exc}",
        ) from exc


@app.post("/ringkas", response_model=Ringkasan)
async def buat_ringkasan(payload: TeksIn) -> Ringkasan:
    if MODE == "tiruan":
        return Ringkasan(
            poin=[
                "Ringkasan tiruan poin pertama dari teks yang dikirimkan.",
                "Ringkasan tiruan poin kedua sebagai contoh respons.",
            ],
            kategori="umum",
        )
    return await tanya_llm(SISTEM_PROMPT, payload.teks)