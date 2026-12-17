# Mail Checker — Otonom Sabah E-Posta Temizleyici

![Tests](https://img.shields.io/badge/tests-100%25-brightgreen)
![Python](https://img.shields.io/badge/Python-3-blue)
![macOS](https://img.shields.io/badge/macOS-launchd%20%2B%20Mail.app-black)

## Amaç ve Kapsam
**Mail Checker**, macOS üzerindeki Apple `Mail.app` uygulamasındaki kişisel e-posta hesaplarını (`umutocgdr@gmail.com`, `umutocgdr@hotmail.com`, `umutocgdris@gmail.com`, `umutocguder@gmail.com`, `iCloud`) her sabah **08:30**'da otomatik tarayarak reklam, kampanya, bülten ve promosyon e-postalarını Çöp Kutusu'na taşır.

## Güvenlik ve Kurumsal İzolasyon
- **Şirket Hesabı İzolasyonu:** `umut.ocguder@partner.intetra.com.tr` hesabı kod ve AppleScript katmanında çift kilitli olarak tamamen hariç tutulmuştur.
- **Korumalı İçerikler:** Bankalar, doğrulama/OTP kodları, fatura/dekont/ekstreler, resmi kurumlar (`.gov.tr`), kargo bildirimleri ve iş/mülakat e-postaları beyaz liste kalkanı ile asla silinmez.
- **Kalıcı Kayıt:** Silinen her mesajın özeti `logs/cleanup_history.jsonl` dosyasına kaydedilir ve mesajlar geri dönülebilir şekilde Çöp Kutusu'na taşınır.

## Proje Künyesi
- **Proje Dizini:** `/Users/umut/mycodespaces/mail-checker`
- **GitHub (Private):** `https://github.com/umutocguder/mail-checker`
- **Launchd Servisi:** `com.11hopem.mail-checker` (Hafta içi her gün 09:30)
- **Geliştirici:** [11Hopem](https://11hopem.com)

## Komutlar
```bash
# Testleri çalıştır
python3 -m unittest discover -s tests -v

# Silmeden önizleme (Dry-Run)
PYTHONPATH=. python3 -m src.main --dry-run

# Canlı temizlik (Çöp Kutusu'na taşıma)
PYTHONPATH=. python3 -m src.main --apply
```

---
Created by [11Hopem](https://11hopem.com) — Copyright © 2026 11Hopem. All rights reserved.
