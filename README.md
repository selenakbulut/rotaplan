# RotaPlan API

Arkadaş gruplarının gezilerini birlikte planlayabildiği bir REST API: gezi oluşturma, gün gün plan, paylaşım, hava durumu ve döviz kuru entegrasyonu.

> 🚧 Geliştirme aşamasında. 

## Teknolojiler

- Python 3.12, FastAPI
- PostgreSQL 18, asyncpg (ORM yok, ham SQL)
- Pydantic Settings

## Kurulum

1. Sanal ortam oluştur: `py -3.12 -m venv .venv` ve aktive et
2. Bağımlılıkları kur: `pip install -r requirements.txt`
3. `.env.example` dosyasını `.env` olarak kopyala ve değerleri doldur
4. PostgreSQL'de veritabanını ve kullanıcıyı oluştur
5. Tabloları oluştur: `python -m app.db.migrate`
6. Sunucuyu çalıştır: `uvicorn app.main:app --reload`
7. Dokümantasyon: http://127.0.0.1:8000/docs

## Yol haritası

- [x] v0.1: Proje iskeleti, ayarlar, bağlantı havuzu, health endpoint
- [ ] v0.2: Migration sistemi, kullanıcılar, JWT ile kimlik doğrulama
- [ ] v0.3: Gezi, gün ve mekân CRUD işlemleri
- [ ] v0.4: Dış API entegrasyonları (hava durumu, döviz, konum)
- [ ] v0.5: Paylaşım ve roller
- [ ] v0.6: Docker
- [ ] v0.7: CI (GitHub Actions)
- [ ] v1.0: React frontend