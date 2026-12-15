"use client";

import { useEffect, useRef, useState } from "react";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/ringkas";

const KATEGORI_OPSI = [
  "teknologi",
  "edukasi",
  "bisnis",
  "kesehatan",
  "umum",
];

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [detikBerjalan, setDetikBerjalan] = useState(0);
  const [hasilPoin, setHasilPoin] = useState([]);
  const [kategori, setKategori] = useState("umum");
  const [dariAi, setDariAi] = useState(false);
  const [galat, setGalat] = useState("");

  const controllerRef = useRef(null);

  useEffect(() => {
    if (!memuat) {
      setDetikBerjalan(0);
      return;
    }

    const timer = setInterval(() => {
      setDetikBerjalan((prev) => prev + 1);
    }, 1000);

    return () => clearInterval(timer);
  }, [memuat]);

  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  const perkiraanTotalDetik = Math.max(
    4,
    Math.min(20, Math.round(teks.trim().length / 250) + 4)
  );

  async function handleRingkas(e) {
    e.preventDefault();
    setGalat("");

    if (teks.trim().length < 50) {
      setGalat("Masukkan teks minimal 50 karakter agar bisa diringkas.");
      return;
    }

    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;

    setMemuat(true);
    setDetikBerjalan(0);

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });

      if (res.status === 502) {
        let detail502 = "Layanan AI sedang bermasalah atau gagal memproses respons (502).";
        try {
          const errBody = await res.json();
          if (errBody?.detail) {
            detail502 = `Galat 502: ${errBody.detail}`;
          }
        } catch {
          // abaikan jika body 502 bukan JSON
        }
        setGalat(detail502);
        return;
      }

      if (!res.ok) {
        let detailLain = `Gagal meringkas teks (kode status ${res.status}).`;
        try {
          const errBody = await res.json();
          if (errBody?.detail) {
            detailLain =
              typeof errBody.detail === "string"
                ? errBody.detail
                : "Input tidak valid, periksa panjang teks (50–4100 karakter).";
          }
        } catch {
          // abaikan jika gagal parse JSON
        }
        setGalat(detailLain);
        return;
      }

      const data = await res.json();
      setHasilPoin(Array.isArray(data.poin) ? data.poin : []);
      setKategori(data.kategori || "umum");
      setDariAi(true);
    } catch (err) {
      if (err?.name === "AbortError") {
        setGalat("Proses peringkasan dibatalkan.");
      } else {
        setGalat(
          "Tidak dapat terhubung ke server ringkasan. Pastikan backend FastAPI sedang berjalan."
        );
      }
    } finally {
      setMemuat(false);
      controllerRef.current = null;
    }
  }

  function handleBatal() {
    controllerRef.current?.abort();
  }

  function handleUbahPoin(index, nilaiBaru) {
    setHasilPoin((prev) =>
      prev.map((item, idx) => (idx === index ? nilaiBaru : item))
    );
  }

  function handleTambahPoin() {
    if (hasilPoin.length >= 3) return;
    setHasilPoin((prev) => [...prev, ""]);
  }

  function handleHapusPoin(index) {
    setHasilPoin((prev) => prev.filter((_, idx) => idx !== index));
  }

  return (
    <main style={{ maxWidth: 760, margin: "2rem auto", padding: "0 1rem" }}>
      <h1>Ringkas pengumuman</h1>

      <form onSubmit={handleRingkas}>
        <label htmlFor="teks-pengumuman" style={{ display: "block", marginBottom: 8 }}>
          Teks pengumuman (50 – 4.100 karakter)
        </label>
        <textarea
          id="teks-pengumuman"
          rows={7}
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          disabled={memuat}
          placeholder="Tempel isi pengumuman atau artikel di sini..."
          style={{ width: "100%", padding: 10, boxSizing: "border-box" }}
        />
        <div style={{ fontSize: 13, marginTop: 4, marginBottom: 12 }}>
          Jumlah karakter: {teks.length}
        </div>

        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <button type="submit" disabled={memuat}>
            {memuat ? "Memproses..." : "Ringkas"}
          </button>

          {memuat && (
            <button type="button" onClick={handleBatal}>
              Batalkan
            </button>
          )}
        </div>
      </form>

      {memuat && (
        <p role="status" style={{ marginTop: 12 }}>
          Sedang memproses ringkasan... berjalan {detikBerjalan} detik (perkiraan
          sekitar {perkiraanTotalDetik} detik).
        </p>
      )}

      {galat && (
        <div
          role="alert"
          style={{
            marginTop: 14,
            padding: 12,
            border: "1px solid #d32f2f",
            borderRadius: 6,
          }}
        >
          {galat}
        </div>
      )}

      {hasilPoin.length > 0 && (
        <section style={{ marginTop: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 12 }}>
            <h2 style={{ margin: 0, fontSize: 20 }}>Hasil Ringkasan</h2>
            {dariAi && (
              <span
                style={{
                  fontSize: 12,
                  padding: "2px 8px",
                  borderRadius: 999,
                  border: "1px solid #555",
                }}
              >
                Dibuat AI
              </span>
            )}
          </div>

          <div style={{ marginBottom: 14 }}>
            <label htmlFor="kategori-ringkasan" style={{ marginRight: 8 }}>
              Kategori:
            </label>
            <select
              id="kategori-ringkasan"
              value={kategori}
              onChange={(e) => setKategori(e.target.value)}
            >
              {KATEGORI_OPSI.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {hasilPoin.map((poin, idx) => (
              <div key={idx} style={{ display: "flex", gap: 8, alignItems: "flex-start" }}>
                <span style={{ paddingTop: 8 }}>{idx + 1}.</span>
                <textarea
                  rows={2}
                  value={poin}
                  onChange={(e) => handleUbahPoin(idx, e.target.value)}
                  style={{ flex: 1, padding: 8 }}
                />
                {hasilPoin.length > 1 && (
                  <button type="button" onClick={() => handleHapusPoin(idx)}>
                    Hapus
                  </button>
                )}
              </div>
            ))}
          </div>

          {hasilPoin.length < 3 && (
            <button
              type="button"
              onClick={handleTambahPoin}
              style={{ marginTop: 10 }}
            >
              + Tambah poin
            </button>
          )}
        </section>
      )}
    </main>
  );
}