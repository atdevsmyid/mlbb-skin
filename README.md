# MLBB Skin Collection Checker

Web app lokal untuk mengecek nickname Mobile Legends, menelusuri katalog 1.061 skin, memfilter berdasarkan tier/kepemilikan, dan menyimpan koleksi per akun di `localStorage` (dengan fitur export/import JSON).

## Struktur

- `server.py` — Server HTTP lokal (Python stdlib, tanpa dependency eksternal)
- `data/skins.json` — Katalog skin MLBB lokal
- `public/index.html` — Antarmuka web
- `public/i/` — Aset gambar skin (`.webp`)

## Cara Menjalankan

```bash
python3 server.py
```

Buka `http://127.0.0.1:8080` di browser. Untuk mengganti port:

```bash
PORT=8081 python3 server.py
```
