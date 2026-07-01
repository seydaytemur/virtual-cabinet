# Virtual Cabinet

Fiziksel kilit/RFID mekanizması olmadan çalışan, tamamen yazılım tabanlı el terminali (Zebra Android cihazları) takip ve yönetim sistemi. Local ağda çalışır, internet bağlantısı gerektirmez.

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

## Frontend

`frontend/index.html` dosyasını backend'in servis ettiği veya doğrudan bir tarayıcıda açarak admin paneline erişilebilir.

## Android

`android/` klasörünü Android Studio ile açıp çalıştırın.
