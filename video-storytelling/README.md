# Video metafora: "Berat Sama Dipikul"

Animasi menegak 1080×1920, 30 fps, 59.5 s. Dilukis dengan kod (Canvas 2D), muzik dan kesan bunyi disintesis
dengan NumPy. Tiada lagu, gambar stok atau sampel pihak ketiga. Fon: Plus Jakarta Sans (SIL OFL, `fonts/LICENSE`).

```bash
./build.sh kerja/ hasil.mp4      # perlukan Node + Playwright (Chromium), FFmpeg, Python 3 + NumPy
node render.js uji/ 15.5,42.8    # pratonton bingkai pada saat tertentu
```

| Mahu ubah | Di mana |
|---|---|
| Semua teks/dialog | `TXT` dalam `scene.js` |
| Label beban & masa muncul | `CLOUDS` dalam `scene.js` |
| Pergerakan kamera | `CAM` dalam `scene.js` |
| Muzik / kesan bunyi | `prog`, `mel` dalam `audio.py` |
