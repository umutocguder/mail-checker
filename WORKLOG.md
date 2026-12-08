# WORKLOG — Mail Checker

## 2026-12-08 14:32
- **Görev ve Amaç:** Her sabah otomatik olarak kişisel e-posta gelen kutularını tarayıp reklam ve gereksiz bültenleri Çöp Kutusu'na taşıyan Mail Checker botunun kurulması.
- **Teknik Kararlar:**
  - Sıfır harici bağımlılık için Python 3 standart kütüphanesi + Apple `Mail.app` AppleScript köprüsü + macOS `launchd` (`08:30`) tercih edildi.
  - Şirket hesabı (`umut.ocguder@partner.intetra.com.tr`) hem sınıflandırıcıda hem AppleScript katmanında hariç tutuldu.
  - Banka, OTP, fatura, mülakat ve resmi kurum e-postaları için korumalı beyaz liste eklendi.
- **Etkilenen Dosyalar:**
  - [config.py](file:///Users/umut/mycodespaces/mail-checker/src/config.py)
  - [classifier.py](file:///Users/umut/mycodespaces/mail-checker/src/classifier.py)
  - [mail_bridge.py](file:///Users/umut/mycodespaces/mail-checker/src/mail_bridge.py)
  - [main.py](file:///Users/umut/mycodespaces/mail-checker/src/main.py)
  - [test_classifier.py](file:///Users/umut/mycodespaces/mail-checker/tests/test_classifier.py)
- **Doğrulama:**
  - `python3 -m unittest discover -s tests -v` çalıştırılacak ve `launchd` servisi yüklenecek.
