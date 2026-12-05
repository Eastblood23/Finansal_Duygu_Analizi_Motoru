# Finansal Duygu Analizi Motoru

Finans haberlerini otomatik toplayan, her haberin tonunu yapay zekâ ile **olumlu / olumsuz / nötr** olarak etiketleyen ve bunu canlı piyasa fiyatlarıyla yan yana gösteren web uygulaması.

**Canlı sürüm:** https://finansduygu.duckdns.org/

> ⚠️ Bu uygulama bilgilendirme amaçlıdır. Gösterdiği skorlar, grafikler ve sohbet asistanının yanıtları **yatırım tavsiyesi değildir**.

## İçindekiler

- [Neler yapabilirsiniz?](#neler-yapabilirsiniz)
- [Sonuçlar nasıl okunur?](#sonuçlar-nasıl-okunur)
- [Nasıl çalışır?](#nasıl-çalışır)
- [Kurulum](#kurulum)
- [Ayarlar (.env)](#ayarlar-env)
- [Sık kullanılan komutlar](#sık-kullanılan-komutlar)
- [Geliştiriciler için](#geliştiriciler-için)
- [Canlıya alma ve yedekleme](#canlıya-alma-ve-yedekleme)
- [Güvenlik ve gizlilik](#güvenlik-ve-gizlilik)
- [Sorun giderme](#sorun-giderme)
- [Bilinen sınırlar](#bilinen-sınırlar)

## Neler yapabilirsiniz?

| Özellik | Ne işe yarar? | Giriş gerekir mi? |
| --- | --- | --- |
| **Canlı piyasa şeridi** | USD/TRY, EUR/TRY, ons altın, gram altın, Bitcoin ve BIST 100 değerlerini 30 günlük mini grafiklerle gösterir. | Hayır |
| **Haber akışı** | Haberleri duygu etiketiyle listeler; kategoriye (Borsa & Ekonomi, Kripto) ve duyguya göre filtrelenir. | Hayır |
| **Piyasa beklentisi** | Listelenen haberlerin genel havasını özetler. | Hayır |
| **Duygu ve fiyat grafiği** | Seçtiğiniz varlığın 30 günlük fiyatını, aynı günlerin haber duygusuyla karşılaştırır. | Hayır |
| **Takip listesi** | İlgilendiğiniz varlıkları işaretleyip yalnızca ilgili haber kategorilerini görürsünüz. | Evet |
| **Portföy** | Dolar, euro, altın ve Bitcoin miktarlarınızı girip toplam değeri dolar ve TL olarak izlersiniz. | Evet |
| **Sohbet asistanı** | Portföyünüz ve son haberler hakkında Türkçe soru sorarsınız (Google Gemini). | Evet |
| **Hesap** | E-posta doğrulamalı kayıt, giriş ve şifre değiştirme. | — |

Sayfa verileri 60 saniyede bir kendiliğinden yeniler. Yeni haberler ise varsayılan olarak 15 dakikada bir toplanır.

## Sonuçlar nasıl okunur?

### Haber etiketleri

Her haber, finans metinleri için eğitilmiş [FinBERT](https://huggingface.co/ProsusAI/finbert) modeliyle değerlendirilir.

| Etiket | Anlamı |
| --- | --- |
| **Olumlu** | Metnin tonu iyimser. |
| **Olumsuz** | Metnin tonu kötümser. |
| **Nötr** | Belirgin bir yön yok **veya** modelin güveni %70'in altında. |

Güven skoru, modelin *metnin tonundan* ne kadar emin olduğunu gösterir. Fiyatın yükselme veya düşme olasılığı **değildir**.

### Piyasa beklentisi

Ekranda listelenen haberlerde `(olumlu sayısı − olumsuz sayısı) / toplam haber` hesaplanır:

| Sonuç | Gösterilen ifade |
| --- | --- |
| 0,2'den büyük | Güçlü Boğa Piyasası |
| −0,2 ile 0,2 arası | Nötr (Durağan) |
| −0,2'den küçük | Riskli Ayı Piyasası |

### Portföy

- Miktarlar şu birimlerdedir: dolar için **USD**, euro için **EUR**, altın için **troy ons** (1 ons ≈ 31,1035 gram), Bitcoin için **BTC**. Giriş ekranında altını gram olarak, tüm varlıkları TL karşılığı olarak da yazabilirsiniz.
- Altın değeri vadeli kontrat fiyatından yaklaşık hesaplanır; kuyumcudaki alış/satış fiyatı değildir.
- BIST 100 bir endeks olduğu için portföye eklenemez.
- Bir fiyat veya kur alınamazsa uygulama eksik bir toplam göstermek yerine **"Hesaplanamadı"** yazar.
- Portföy duygu skoru, son 7 günün kategori haberlerinin varlık değerlerine göre ağırlıklı ortalamasıdır (−1 ile +1 arası). Risk ölçümü değildir.

## Nasıl çalışır?

```mermaid
flowchart LR
    subgraph Kaynaklar
        F[Finnhub]
        Y[Yahoo Finance RSS]
        C[CoinDesk RSS]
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

Ayrıntılar: [docs/EMAIL_VERIFICATION.md](docs/EMAIL_VERIFICATION.md)

### İsteğe bağlı

| Değişken | Boş bırakılırsa |
| --- | --- |
| `FINNHUB_API_KEY` | Finnhub atlanır; Yahoo ve CoinDesk haberleri toplanmaya devam eder. |
| `GEMINI_API_KEY` | Sohbet asistanı kullanılamaz. |
| `GEMINI_MODEL` | Varsayılan model kullanılır. |
| `UPDATE_INTERVAL_MINUTES` | Haberler 15 dakikada bir toplanır. |

Zaman aşımı ve bağlantı ayarlarının tam listesi [.env.example](.env.example) ve [app/config.py](app/config.py) içindedir.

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

`tests/smoke_*.py` dosyaları elle çalıştırılan kontrollerdir ve otomatik test taramasına dahil değildir. Bazıları istek sınırlarını bilerek tüketir veya ücretli olabilecek dış servis çağrısı yapar; çalıştırmadan önce dosyanın içini okuyun. Yük testleri için: [tests/performance/README.md](tests/performance/README.md)

### Katkı verirken

- Kullanıcıya görünen metinler Türkçe olmalıdır.
- Şifre ve API anahtarlarını koda yazmayın.
- Yeni bir ayar eklerken `app/config.py`, `.env.example` ve `docker-compose.coolify.yml` dosyalarının üçünü de güncelleyin.
- Veritabanı göçü (migration) sistemi yoktur: mevcut bir tabloya yeni sütun eklemek için ayrıca göç kodu yazmanız gerekir.

## Canlıya alma ve yedekleme

Canlı ortam Coolify üzerinde **yalnızca** [docker-compose.coolify.yml](docker-compose.coolify.yml) dosyasıyla çalışır; yerel `docker-compose.yml` ile birleştirilmez. Canlıda `.env` dosyası yoktur, değerler Coolify'ın *Environment Variables* ekranından girilir. Dışarıya yalnızca arayüz açılır; API, PostgreSQL ve Redis yayınlanmaz.

| Belge | Konu |
| --- | --- |
| [Coolify dağıtımı](docs/DEPLOYMENT_COOLIFY.md) | Sunucu ve yayın adımları |
| [E-posta doğrulama](docs/EMAIL_VERIFICATION.md) | SMTP kurulumu ve kayıt kuralları |
| [Yerel yedekleme (Windows)](docs/BACKUPS.md) | PowerShell ile yedek alma ve doğrulama |
| [Sunucu yedekleme (Linux)](docs/BACKUPS_LINUX.md) | Zamanlanmış, şifreli sunucu dışı yedek |
| [Yedek uyarıları](docs/BACKUP_ALERTS.md) | Başarı/hata bildirimleri |
| [Şifre değiştirme](docs/PASSWORD_CHANGE.md) | Davranış ve oturumlara etkisi |
| [Performans iyileştirmeleri](docs/PERFORMANCE_IMPROVEMENTS.md) · [Performans raporu](docs/PERFORMANCE_REPORT.md) | Ölçümler |

## Güvenlik ve gizlilik

- Şifreler açık metin olarak saklanmaz; PBKDF2 ile özetlenir. Yeni şifreler 15–128 karakter olmalıdır.
- Doğrulama kodu 10 dakika geçerlidir, tek kullanımlıktır ve 5 hatalı denemede iptal olur.
- Oturum 7 gün sürer; şifre değiştirildiğinde eski oturumların tümü geçersizleşir.
- Giriş, kayıt, sohbet ve diğer hassas işlemlerde istek sınırı uygulanır.
- **Sohbet asistanını kullandığınızda** mesajınız, portföyünüzdeki varlık ve miktarlar ile son 10 haber, yanıt üretilmesi için Google Gemini'ye gönderilir. Mesaja gizli bilgi yazmayın.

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

## Bilinen sınırlar

- Haber kaynakları İngilizcedir ve başlıklar çevrilmeden gösterilir.
- Haberler yalnızca iki kategoriye ayrılır: genel piyasa ve kripto. Örneğin altını takibe almak, altına özel değil genel piyasa haberlerini gösterir.
- Model metnin yalnızca ilk 512 karakterini değerlendirir.
- Fiyatlar ücretsiz kaynaklardan gelir; gecikmeli veya geçici olarak erişilemez olabilir.
- "Şifremi unuttum" özelliği henüz yoktur.
- Duygu ile fiyatın yan yana gösterilmesi, aralarında neden-sonuç ilişkisi olduğunu kanıtlamaz.
