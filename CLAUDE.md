# Projek ini

- `stickman-video/`: siri video cerita stickman 9:16. Untuk apa-apa permintaan video stickman (video baharu, sambungan, versi pendek,
  versi iklan, pembetulan), guna skill **stickman-video** dalam `.claude/skills/`. Pemilik projek mahu reka bentuk, gerakan, suara dan
  kualiti yang sama setiap kali; yang berubah hanya cerita.
- Sesi baharu tidak ingat perbualan lama. Sebelum buat sambungan, atau cerita dengan watak yang sama, baca buku siri
  `.claude/skills/stickman-video/references/series.md`: siapa setiap watak, apa sudah berlaku, apa yang pemilik suka. Selepas setiap filem, kemas kini buku itu.
- Sesi baharu bermula dari versi utama repo ini. Filem, buku siri atau skill yang hanya ada di cabang kerja tidak dijumpai oleh sesi seterusnya. Jadi selepas
  setiap filem siap dan disimpan, minta izin pemilik untuk memasukkannya ke versi utama. Kalau buku siri tidak menyebut filem yang pemilik maksudkan, cari dahulu di
  cabang lain (`git ls-remote --heads origin`).
- Ada dua siri yang berasingan: "Satu Payung" (satu keluarga, bersuara) dan "Dua Pilihan" (motivasi gaya perbandingan: skrin atas A dan bawah B, orang yang sama,
  30 hingga 60 saat, muzik dan teks sahaja). Siri kedua ada dalam bahagian 8 buku siri, dan episod baharunya bermula sebagai salinan `stickman-video/episodes/rm5_sehari`.
  Pemilik minta "kurangkan distraction", jadi siri itu sentiasa tenang: latar kosong, kamera diam, satu gerakan dan satu ayat pada satu masa.
- Suara asal tidak ada dalam repo. Ambil dari fail `stickman-video.skill` dalam folder Drive "Dokumentasi Stickman" > "Skill" (caranya dalam skill, langkah 0).
- `stickman-video/panduan/buat_panduan.py` membina panduan bergambar untuk pemilik (Google Doc dalam folder Drive "Dokumentasi Stickman").
  Kalau watak, barang, latar atau suara bertambah, bina semula panduan itu supaya sentiasa sama dengan skill.
- `video-pipeline/`: projek video yang berasingan. Jangan ubah untuk kerja stickman.
- Balas dalam Bahasa Melayu yang ringkas, tanpa istilah teknikal.
- Repo ini awam: jangan commit video, rakaman suara, pautan peribadi atau kunci rahsia.
