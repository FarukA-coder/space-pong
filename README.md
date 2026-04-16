<div align="center">
  <img src="assets/icon.ico" alt="Logo" width="80" height="80">
  <h1> Space Pong: Efsanevi Masa Tenisi</h1>
</div>

Uzay temalı, nesne yönelimli (OOP) mimariyle Python ve Pygame kullanılarak tasarlanmış modern, kaotik ve eğlenceli bir Pong (Masa Tenisi) klonu! Klasik pong mekaniklerini Karadelikler, Solucandelikleri, Meteorlar ve Çılgın Güçlendirmelerle (Powerups) bir araya getiriyor.

---

##  Özellikler

- **Gelişmiş Fizik ve Aksiyon**: Yüksek hızda hareket eden "Güneş" topu, rakete vurulan yöne göre kavis ve hız artışı alır.
- **Harita Sistemi & Engeller**: Sadece düz bir alan değil! 3 farklı harita ile oyunun gidişatı dinamikleşir:
  -  **Klasik Uzay**: Rekabetçi ve engelsiz.
  -  **Asteroid Kuşağı**: Ekranda rastgele süzülen kayalar, topun yönünü hiç beklemediğiniz anda değiştirir.
  -  **Kuantum Alanı**: Merkezdeki güçlü yörünge çekimine sahip *Karadelik* ve ışınlanma sağlayan *Portallar* (Wormholes).
- **Yapay Zeka (AI)**: Tek Oyunculu modda size meydan okuyan, zorluk seviyesine (Kolay, Orta, Zor) göre tepki süresi ve hızı adapte olan bir robot rakip!
- **Güçlendirmeler (Power-Up Kristalleri)**: 
  - `+` **Büyük Kalkan:** Raketinizi büyütür.
  - `>` **Hız Artışı:** Raketinizi inanılmaz hızlandırır.
  - `*` **Yavaş Top:** Güneşin hızını aniden keser.
  - `oo` **Çoklu Top Kaosu:** Ortaya ilave 2 top saçar ve oyunu bir mermi cehennemine çevirir!
- **Ses ve Görsel Efektler**: Sarsıntılar (Screen Shake), Çarpışma Partikülleri, Kayan Yıldızlar ve Neon arayüz ile tatmin edici geri dönüş (Feedback).

##  Kurulum ve Çalıştırma

Bilgisayarınızda Python kuruluysa, oyunu kaynak koddan kolayca başlatabilirsiniz.

### 1) Gereksinimlerin Kurulması
Pygame ve NumPy kütüphanelerini kurmanız gerekmektedir:
```bash
pip install pygame numpy
```

### 2) Oyunu Başlatma
Projesini dizininde terminali açıp scripti çalıştırın:
```bash
python main.py
```

###  Kontroller
- **Menüler**: Tıklama ve Gezinme işlemleri Fareden/Mouse'tan yapılır.
- **1. Oyuncu (Sol - Mavi Raket)**: `W` (Yukarı) / `S` (Aşağı)
- **2. Oyuncu (Sağ - Pembe Raket)**: `YUKARI OK` / `AŞAĞI OK`
- **Sesi Aç/Kapat (Mute)**: `M` tuşu
- **Oyunu Duraklatma / Geri Dönme**: `ESC` tuşu

##  Kendi Exe'ni Üretme (Derleme)

Eğer oyunu arkadaşlarına `.exe` formatında göndermek istiyorsan proje içinde **PyInstaller** ayarları kullanıma hazırdır:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="MasaTenisi" --clean --icon=assets/icon.ico main.py
```
Oluşan çalıştırılabilir dosya `dist/` klasörünün içerisinde `MasaTenisi.exe` olarak bulunacaktır. Gelişmiş bir kurulum dosyası hazırlamak için projede bulunan `installer/setup.iss` Inno Setup scriptini kullanabilirsiniz.

---
*Bu proje, Python OOP mantığı üzerine geliştirilmiş bir oyun programlama pratik çalışmasıdır.*
