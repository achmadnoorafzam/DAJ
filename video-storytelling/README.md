# Video metafora: "Berat Sama Dipikul"

Animasi menegak 1080×1920, 30 fps, 59.5 s. Dilukis dengan kod (Canvas 2D), muzik dan kesan bunyi disintesis
dengan NumPy. Tiada lagu, gambar stok atau sampel pihak ketiga. Fon: Plus Jakarta Sans (SIL OFL, `fonts/LICENSE`).

```bash
./build.sh kerja/ hasil.mp4      # perlukan Node + Playwright (Chromium), FFmpeg, Python 3 + NumPy
node render.js uji/ 15.5,42.8    # pratonton bingkai pada saat tertentu
```

## Payung Merah (tanpa perkataan)

62 s. Ibu memayungi anaknya sepanjang hidup; kemudian giliran berbalik. Semua kod dalam `payung/`.

```bash
./build.sh kerja/ hasil.mp4 payung
SCENE=payung/scene.html node render.js uji/ 14.6,51.5   # pratonton
```

Jalan cerita: `story()` dan `act1()`; masa babak: `CUT`; warna: `PAL`; muzik: `prog`, `theme` dalam `payung/audio.py`.

## Bangku (tanpa perkataan)

60 s. Pasangan menanam pokok dan menua bersamanya; selepas kehilangan, seorang budak kecil duduk di tempat kosong.
`./build.sh kerja/ hasil.mp4 bangku`. Lakon dalam `cast()`, langit `SKY`, kamera `CAM`, muzik `bangku/audio.py`.
Alat bunyi dikongsi dalam `synth.py`.

## Balang Cahaya (tanpa perkataan)

60 s, tema curang: cahaya balang keluarga dicuri untuk orang lain. `./build.sh kerja/ hasil.mp4 balang`.
Setiap babak ada fungsi sendiri (`A1` ... `N1`), masa dan kamera dalam `CUTS`. Rangka watak dikongsi dalam `kit.js`.

## Ubah suai "Berat Sama Dipikul"

| Mahu ubah | Di mana |
|---|---|
| Semua teks/dialog | `TXT` dalam `scene.js` |
| Label beban & masa muncul | `CLOUDS` dalam `scene.js` |
| Pergerakan kamera | `CAM` dalam `scene.js` |
| Muzik / kesan bunyi | `prog`, `mel` dalam `audio.py` |
