# Pasang sekali
1. Deploy dulu web app versi bersih (reaf-finance-61-bersih), lalu pasang link-nya di bio.
2. Ubah @reaf.finance ke akun Business.
3. developers.facebook.com: buat app, tambah produk Instagram (API with Instagram Login), hubungkan @reaf.finance,
   generate token dengan izin instagram_business_basic dan instagram_business_content_publish. Catat IG user ID.
4. GitHub: buat repo publik, upload SEMUA isi folder ini (termasuk folder .github).
5. Settings > Pages > Source: GitHub Actions.
6. Settings > Secrets and variables > Actions: IG_TOKEN, IG_USER_ID, GH_PAT (fine-grained token khusus repo ini,
   izin Secrets: read and write, masa berlaku lebih dari 1 tahun). Opsional: TELEGRAM_TOKEN, TELEGRAM_CHAT_ID.
7. Actions > reaf-daily-post > Run workflow tanpa centang publish untuk tes. Cek hasil di URL Pages + /manifest.json.
   Lalu jalankan lagi dengan publish dicentang.
Setelah secrets terisi, posting otomatis jalan tiap hari sekitar 12.07 WIB.
