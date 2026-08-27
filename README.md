# Virtual Cabinet

Şirket içi el terminallerinin (Zebra Android cihazları) fiziksel bir kilit/RFID dolabı olmadan, tamamen yazılım tabanlı olarak takip edilmesini sağlayan sistem. Local ağda çalışır, internet bağlantısı gerektirmez.

## Hangi sorunu çözüyor

Sahada çalışanlara zimmetlenen el terminallerinin hangisinin kullanımda, hangisinin şarjda/müsait olduğunu takip etmek elle (kağıt, sözlü iletişim) yapıldığında karışıklığa ve kayıp/karışan cihazlara yol açar. Virtual Cabinet bu süreci otomatikleştirir:

- Çalışan bir terminali eline aldığında, terminale kendi kullanıcı bilgileriyle giriş yapar; bu cihaz o an itibarıyla "dışarıda" olarak işaretlenir.
- Terminal şarj soketine takıldığında otomatik olarak oturum kapanır, cihaz "müsait" duruma döner — çalışanın ayrıca "çıkış yap" demesine gerek kalmaz.
- Yöneticiler admin panelinden anlık olarak hangi cihazın müsait, hangisinin sahada/dışarıda olduğunu görebilir.
- Bir cihaz local ağa bağlanamıyorsa veya beklenenden uzun süredir haber alınamıyorsa, admin panelinde "bağlantısı kopmuş / ulaşılamıyor" olarak işaretlenir — böylece yönetici hangi terminalin fiziksel olarak kayıp ya da arızalı olabileceğini fark edebilir.
- Terminaller periyodik olarak konumlarını backend'e gönderir; admin panelde bir harita üzerinde her cihazın son bilinen konumu görüntülenebilir.
- Gün/vardiya sonunda, hangi cihazın kim tarafından ne zaman alınıp ne zaman iade edildiğine dair raporlar alınabilir.


## Bileşenler

| Bileşen | Teknoloji | Klasör |
|---|---|---|
| Backend API | Python (FastAPI) | [`backend/`](backend) |
| Admin Web Panel | Statik HTML/JS | [`frontend/`](frontend) |
| Mobil Uygulama | Android (Kotlin) | [`android/`](android) |

## Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

`android/` klasörünü Android Studio ile açıp çalıştırın.

## Ekran Görüntüleri

### Admin Web Panel

#### Anlık Durum
![Anlık Durum](assets/anlik_durum.png)

#### Cihaz Konumları (Harita)
![Cihaz Konumları](assets/cihaz_konumlari.png)

#### Oturum Raporları
![Oturum Raporları](assets/oturum_raporlari.png)

### Mobil Uygulama (Android)

<p align="left">
  <img src="assets/mobil_giris.png" width="30%" alt="Mobil Giriş" />
  <img src="assets/mobil_teslim.png" width="30%" alt="Mobil Teslim" />
</p>

