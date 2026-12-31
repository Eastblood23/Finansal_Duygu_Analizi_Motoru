# Geliştirme ve kurulum rehberi

Uygulamayı kendi bilgisayarında çalıştırmak, geliştirmek veya yayınlamak isteyenler içindir. Sitenin kullanımı için [README](../README.md) dosyasına bakın.

## Nasıl çalışır?

```mermaid
flowchart LR
    subgraph Kaynaklar
        F[Finnhub]
        Y[Yahoo Finance RSS]
        C[Cointelegraph ve Decrypt RSS]
    end
    F --> W
    Y --> W
    C --> W
    W[Worker<br/>haber toplama + FinBERT] --> P[(PostgreSQL)]
    W --> R[(Redis)]
    U[Tarayıcı] --> N[Nginx<br/>React arayüzü]
    N -- /api --> A[FastAPI]
    A --> P
    A --> R
    A --> M[Yahoo Finance<br/>fiyatlar]
    A --> G[Google Gemini<br/>sohbet]
    A --> S[SMTP<br/>doğrulama e-postası]
```

1. **Worker** belirli aralıklarla haberleri çeker, aynı bağlantıya sahip olanları eler, yeni haberleri FinBERT ile puanlayıp veritabanına yazar.
2. **API** haberleri, piyasa verilerini ve kullanıcı işlemlerini sunar. Modeli yüklemez; bu yüzden hafif ve hızlı kalır.
3. **Redis** önbellek, istek sınırlama ve bekleyen kayıt kodları için kullanılır.
4. **Arayüz** tarayıcıda çalışır ve yalnızca API ile konuşur.

| Katman | Teknoloji |
| --- | --- |
| Arayüz | React 18, Vite, Recharts, Nginx |
| API | Python 3.11, FastAPI, SQLAlchemy (async) |
| Yapay zekâ | FinBERT (Transformers + PyTorch), Google Gemini |
| Veri | PostgreSQL 15, Redis 7 |
| Çalıştırma | Docker Compose; canlıda Coolify |

## Kurulum

### Gerekenler

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (veya Docker Engine + Compose)
- [Git](https://git-scm.com/)
- İnternet bağlantısı ve birkaç GB boş disk alanı (Docker imajları ve yapay zekâ modeli indirilir)

Python veya Node.js kurmanız gerekmez; her şey Docker içinde çalışır.

### 1. Projeyi indirin

```powershell
git clone https://github.com/Eastblood23/Finansal_Duygu_Analizi_Motoru.git
cd Finansal_Duygu_Analizi_Motoru
```

### 2. Ayar dosyasını oluşturun

```powershell
Copy-Item .env.example .env      # macOS / Linux: cp .env.example .env
```

`.env` dosyasını açıp en azından şu iki değeri doldurun:

- `JWT_SECRET_KEY`: en az 32 karakterlik rastgele bir değer
- `POSTGRES_PASSWORD`: veritabanı için güçlü bir parola

Rastgele değer üretmek için aşağıdaki komutu her biri için ayrı ayrı çalıştırabilirsiniz:

```powershell
docker run --rm python:3.11-slim python -c "import secrets; print(secrets.token_urlsafe(48))"
```

> **Hesap açabilmek için** SMTP ayarları da gereklidir (aşağıya bakın). Bunlar boşken haberler, fiyatlar ve grafikler çalışır, ancak yeni kayıt yapılamaz.

### 3. Uygulamayı başlatın

```powershell
docker compose up -d --build
```

İlk kurulum internet hızınıza göre uzun sürebilir. Worker ilk açılışta FinBERT modelini indirir; **ilk haberler bu indirme bittikten sonra görünür**. İlerlemeyi şöyle izleyebilirsiniz:

```powershell
docker compose logs -f worker
```

### 4. Tarayıcıda açın

| Adres | İçerik |
| --- | --- |
| http://localhost:5173 | Uygulama |
| http://localhost:8000/docs | Etkileşimli API belgeleri |
| http://localhost:8000/api/health | Sağlık kontrolü |

## Ayarlar (.env)

Tüm ayarlar `.env` dosyasından okunur. Bu dosya Git'e eklenmez; **içindeki değerleri kimseyle paylaşmayın.**

### Zorunlu

| Değişken | Açıklama |
| --- | --- |
| `JWT_SECRET_KEY` | Oturum anahtarı (en az 32 karakter). Değiştirirseniz herkesin oturumu kapanır. |
| `POSTGRES_PASSWORD` | Veritabanı parolası. Veritabanı bir kez oluştuktan sonra yalnızca bu satırı değiştirmek parolayı değiştirmez. |

### E-posta doğrulama (yeni kayıt için gerekli)

| Değişken | Açıklama |
| --- | --- |
| `SMTP_HOST`, `SMTP_PORT` | Posta sunucusu. Gmail için `smtp.gmail.com`, `465`. |
| `SMTP_SECURITY` | `ssl` veya `starttls`. |
| `SMTP_USERNAME`, `SMTP_FROM_EMAIL` | Kendi gönderici adresiniz (örnek dosyadaki adresi değiştirin). |
| `SMTP_PASSWORD` | Gmail kullanıyorsanız normal şifreniz değil, Google **uygulama şifresi**. |

Ayrıntılar: [E-posta doğrulama belgesi](EMAIL_VERIFICATION.md)

### İsteğe bağlı

| Değişken | Boş bırakılırsa |
| --- | --- |
| `FINNHUB_API_KEY` | Finnhub atlanır; Yahoo, Cointelegraph ve Decrypt haberleri toplanmaya devam eder. |
| `GEMINI_API_KEY` | Sohbet asistanı kullanılamaz. |
| `GEMINI_MODEL` | Varsayılan model kullanılır. |
| `UPDATE_INTERVAL_MINUTES` | Haberler 15 dakikada bir toplanır. |

Zaman aşımı ve bağlantı ayarlarının tam listesi [.env.example](../.env.example) ve [app/config.py](../app/config.py) içindedir.

`.env` dosyasını değiştirdikten sonra `docker compose up -d` komutunu yeniden çalıştırın.

## Sık kullanılan komutlar

```powershell
docker compose ps                    # servislerin durumu
docker compose logs -f api worker    # canlı loglar
docker compose up -d --build         # kod değişikliğinden sonra yeniden derle
docker compose stop                  # durdur (veriler korunur)
docker compose down                  # konteynerleri kaldır (veriler korunur)
```

> 🛑 `docker compose down -v` komutundaki `-v`, **veritabanını kalıcı olarak siler.** Ne yaptığınızdan emin değilseniz kullanmayın.

Yerel veritabanına pgAdmin gibi bir araçla `localhost:5433` adresinden bağlanabilirsiniz (5432 değil).

## Geliştiriciler için

### Proje yapısı

```text
app/
  main.py            FastAPI uygulaması
  worker.py          Haber toplama süreci
  config.py          Ortam değişkenleri
  models.py          Veritabanı tabloları
  schema.py          Tablo ve indeks oluşturma
  api/               HTTP uç noktaları
  services/          İş mantığı (haber, duygu, piyasa, portföy, sohbet, kayıt)
frontend/src/
  App.jsx            Ana ekran
  components/        Grafik, giriş, portföy, sohbet bileşenleri
  context/           Oturum, takip listesi ve portföy durumu
tests/               Birim/entegrasyon testleri ve performans araçları
scripts/             Yedekleme betikleri
docs/                Ayrıntılı belgeler
```

### Arayüzü geliştirme modunda çalıştırma

Node.js gerekir. API'nin `127.0.0.1:8000` adresinde çalışıyor olması gerekir.

```powershell
docker compose up -d postgres redis api worker
docker compose stop frontend         # 5173 portunu boşaltır
cd frontend
npm ci
npm run dev                          # üretim derlemesi için: npm run build
```

### Backend'i Docker dışında çalıştırma

Python 3.11 gerekir. Önce `.env` içinde `POSTGRES_PORT=5433` yapın.

```powershell
docker compose up -d postgres redis
docker compose stop api worker       # Docker'daki kopyalar çalışıyorsa durdurun
python -m venv venv
.\venv\Scripts\Activate.ps1          # macOS / Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload        # API (tabloları açılışta oluşturur)
python -m app.worker                 # ayrı bir terminalde
```

### API özeti

| Yöntem ve yol | Açıklama | Oturum |
| --- | --- | --- |
| `GET /api/sentiment/latest` | Haberler (filtreleme ve sayfalama) | — |
| `GET /api/market/ticker` | Piyasa verileri (60 sn önbellekli) | — |
| `GET /api/correlation/{symbol}` | 30 günlük fiyat ve duygu | — |
| `POST /api/auth/register` | Kayıt başlatır, kod gönderir | — |
| `POST /api/auth/verify-email` | Kodu doğrular, hesabı açar | — |
| `POST /api/auth/login` | Giriş, erişim anahtarı verir | — |
| `GET /api/auth/me` | Oturumdaki kullanıcı | ✔ |
| `POST /api/auth/change-password` | Şifre değiştirir | ✔ |
| `GET, POST /api/watchlist/` · `DELETE /api/watchlist/{id}` | Takip listesi | ✔ |
| `GET, POST /api/portfolio/` · `DELETE /api/portfolio/{symbol}` | Portföy | ✔ |
| `GET /api/portfolio/report` | Değerleme ve duygu raporu | ✔ |
| `POST /api/chatbot/chat` | Sohbet asistanı | ✔ |

Desteklenen semboller: `USD_TRY`, `EUR_TRY`, `GOLD`, `BTC`, `BIST100`. Oturum gerektiren isteklerde `Authorization: Bearer <anahtar>` başlığı gönderilir. Parametrelerin tamamı için `/docs` sayfasına bakın.

### Testler

Testler gerçek PostgreSQL ve Redis kullanır; bu yüzden ana kurulumdan ayrı, geçici bir Docker projesinde çalıştırılır. Test imajı uygulama imajını temel aldığı için önce onu derleyin (ve `requirements.txt` her değiştiğinde yineleyin). Proje klasörünün adı `Finansal_Duygu_Analizi_Motoru` olarak kalmalıdır.

```powershell
docker compose build api
docker compose -p finans-email-check -f tests/email-verification.compose.yml run --build --rm tests python -m unittest discover -s tests -v

# Temizlik: -v yalnızca bu geçici proje adıyla kullanılmalı
docker compose -p finans-email-check -f tests/email-verification.compose.yml down -v
```

`tests/smoke_*.py` dosyaları elle çalıştırılan kontrollerdir ve otomatik test taramasına dahil değildir. Bazıları istek sınırlarını bilerek tüketir veya ücretli olabilecek dış servis çağrısı yapar; çalıştırmadan önce dosyanın içini okuyun. Yük testleri için: [tests/performance/README.md](../tests/performance/README.md)

### Katkı verirken

- Kullanıcıya görünen metinler Türkçe olmalıdır.
- Şifre ve API anahtarlarını koda yazmayın.
- Yeni bir ayar eklerken `app/config.py`, `.env.example` ve `docker-compose.coolify.yml` dosyalarının üçünü de güncelleyin.
- Veritabanı göçü (migration) sistemi yoktur: mevcut bir tabloya yeni sütun eklemek için ayrıca göç kodu yazmanız gerekir.

## Canlıya alma ve yedekleme

Canlı ortam Coolify üzerinde **yalnızca** [docker-compose.coolify.yml](../docker-compose.coolify.yml) dosyasıyla çalışır; yerel `docker-compose.yml` ile birleştirilmez. Canlıda `.env` dosyası yoktur, değerler Coolify'ın *Environment Variables* ekranından girilir. Dışarıya yalnızca arayüz açılır; API, PostgreSQL ve Redis yayınlanmaz.

| Belge | Konu |
| --- | --- |
| [Coolify dağıtımı](DEPLOYMENT_COOLIFY.md) | Sunucu ve yayın adımları |
| [E-posta doğrulama](EMAIL_VERIFICATION.md) | SMTP kurulumu ve kayıt kuralları |
| [Yerel yedekleme (Windows)](BACKUPS.md) | PowerShell ile yedek alma ve doğrulama |
| [Sunucu yedekleme (Linux)](BACKUPS_LINUX.md) | Zamanlanmış, şifreli sunucu dışı yedek |
| [Yedek uyarıları](BACKUP_ALERTS.md) | Başarı/hata bildirimleri |
| [Şifre değiştirme](PASSWORD_CHANGE.md) | Davranış ve oturumlara etkisi |
| [Performans iyileştirmeleri](PERFORMANCE_IMPROVEMENTS.md) · [Performans raporu](PERFORMANCE_REPORT.md) | Ölçümler |

## Sorun giderme

| Belirti | Olası neden ve çözüm |
| --- | --- |
| `JWT_SECRET_KEY` veya `POSTGRES_PASSWORD` hatası | `.env` dosyasında bu alanlar boş ya da anahtar 32 karakterden kısa. |
| Haber listesi boş | Worker henüz modeli indiriyor veya ilk turu bitirmedi. `docker compose logs -f worker` ile izleyin. |
| Kayıtta "E-posta doğrulama servisi henüz hazır değil" | SMTP ayarları eksik. |
| Doğrulama kodu gelmiyor | Spam klasörüne ve SMTP ayarlarına bakın. Aynı adrese yeni kod için 60 saniye bekleyin. |
| Sohbet "henüz yapılandırılmadı" diyor | `GEMINI_API_KEY` boş. |
| Fiyat yerine "Veri alınamadı" | Yahoo Finance geçici olarak yanıt vermiyor; bir süre sonra yenileyin. |
| "Veri servisi geçici olarak kullanılamıyor" (503) | PostgreSQL veya Redis'e ulaşılamıyor ya da yoğunluk var. `docker compose ps` ile kontrol edin. |
| 429 hatası (`Rate limit exceeded`) | İstek sınırına takıldınız; bir süre bekleyin. |
| Port kullanımda hatası | 5173, 8000, 5433 veya 6379 portunu başka bir program kullanıyor; onu kapatın. |
