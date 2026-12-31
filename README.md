# Finansal Duygu Analizi Motoru

**Siteyi açın:** https://finansduygu.duckdns.org/

> ⚠️ Bu site yalnızca bilgi verir. Gösterdiği etiketler, skorlar, grafikler ve asistanın yanıtları **yatırım tavsiyesi değildir**.

## İçindekiler

- [Bu site ne işe yarar?](#bu-site-ne-işe-yarar)
- [Nasıl çalışır?](#nasıl-çalışır)
- [Ekranda neyi nereden anlarsınız?](#ekranda-neyi-nereden-anlarsınız)
- [Nasıl kullanılır?](#nasıl-kullanılır)
- [Sık sorulan sorular](#sık-sorulan-sorular)
- [Gizliliğiniz](#gizliliğiniz)
- [Geliştiriciler için](#geliştiriciler-için)

## Bu site ne işe yarar?

Her gün yüzlerce finans haberi çıkar. Hepsini okuyup "genel hava iyi mi, kötü mü?" sorusuna cevap vermek zordur. Bu site sizin yerinize:

- haberleri toplar,
- her haberi **olumlu**, **olumsuz** veya **nötr** (yönü belli değil) diye işaretler,
- dolar, euro, altın, Bitcoin ve BIST 100 fiyatlarını aynı ekranda gösterir,
- isterseniz elinizdeki dövizin, altının ve Bitcoin'in toplam değerini hesaplar.

Kısacası piyasanın **havasını** ve **fiyatını** tek bakışta görmenizi sağlar.

## Nasıl çalışır?

1. Site yaklaşık 15 dakikada bir Finnhub, Yahoo Finance, Cointelegraph ve Decrypt kaynaklarından yeni haberleri toplar.
2. Finans metinleri için eğitilmiş bir yapay zekâ (FinBERT) her haberi okur ve tonuna göre etiketler.
3. Yapay zekâ kendi kararından en az %70 emin değilse haber **Nötr** sayılır.
4. Fiyatlar Yahoo Finance'ten alınır.
5. Açık olan sayfa her 60 saniyede bir kendini yeniler. Beklemek istemezseniz **Yenile** düğmesine basın.

## Ekranda neyi nereden anlarsınız?

Sayfayı yukarıdan aşağıya anlatıyoruz.

### 1. Üst çubuk

| Gördüğünüz | Anlamı |
| --- | --- |
| **Güncelleme 14:30** | Bilgilerin en son alındığı saat. |
| **Yenile** | Bilgileri hemen yeniden getirir. |
| **Giriş Yap** | Giriş yapma veya hesap açma penceresi. |
| **Şifre Değiştir / Çıkış** | Giriş yaptıktan sonra görünür. |

### 2. Fiyat kutuları

Sırasıyla **USD/TRY**, **EUR/TRY**, **Altın (ONS)**, **Gram Altın**, **Bitcoin** ve **BIST 100**.

| Gördüğünüz | Anlamı |
| --- | --- |
| Büyük sayı | Güncel fiyat. |
| **Yeşil ▲ %1,20** | Önceki kapanışa göre %1,20 yükselmiş. |
| **Kırmızı ▼ %1,20** | Önceki kapanışa göre %1,20 düşmüş. |
| Arkadaki çizgi | Son 30 günün fiyat hareketi. |
| **＋** (kalem simgesi) | Portföyünüze ekler (varsa düzenler). |
| Yer imi simgesi | Takip listenize ekler veya çıkarır. |
| **Veri alınamadı** | Fiyat kaynağı o an cevap vermiyor. |

Gram altın fiyatı, ons altın ve dolar kurundan hesaplanan **yaklaşık** bir değerdir. Kuyumcudaki fiyattan farklı olabilir.

### 3. Yapay Zeka Piyasa Beklentisi

En son 50 habere bakarak genel havayı söyler. Seçtiğiniz filtreler bu kutuyu değiştirmez.

| Yazan | Ne demek? |
| --- | --- |
| **Güçlü Boğa Piyasası** (yeşil) | Olumlu haberler belirgin şekilde fazla. |
| **Nötr (Durağan)** (mavi) | Olumlu ve olumsuz haberler birbirine yakın. |
| **Riskli Ayı Piyasası** (kırmızı) | Olumsuz haberler belirgin şekilde fazla. |

Finans dilinde "boğa" yükseliş havasını, "ayı" düşüş havasını anlatır. Yandaki üç sayı, bu haberlerden kaçının olumlu, olumsuz ve nötr olduğunu gösterir.

"Belirgin şekilde" ölçüsü şudur: olumlu ve olumsuz haber sayıları arasındaki fark, tüm haberlerin beşte birinden büyük olmalıdır (50 haberde 10'dan fazla).

### 4. Haber Duygusu ve Fiyat Karşılaştırması (grafik)

"Fiyat değişirken haberlerin havası nasıldı?" sorusuna bakar.

- Üstteki düğmelerden varlığı (Bitcoin, BIST 100, Altın, Dolar/TL, Euro/TL), dönemi de **7 gün** veya **30 gün** olarak seçin.
- **Mavi çizgi** fiyattır.
- **Alttaki sütunlar** o günün haber havasıdır: yeşil ve yukarı doğruysa olumlu, kırmızı ve aşağı doğruysa olumsuz. Gri, nötr demektir.
- **Soluk sütun**, o gün çok az haber olduğunu gösterir; o güne fazla güvenmeyin.
- Sütunun veya çizginin üzerine gelince (telefonda dokununca) o günün ayrıntısı açılır.

Grafiğin üstündeki bilgi notu, verinin ne kadar ilgili olduğunu söyler:

| Not | Hangi varlıklar | Anlamı |
| --- | --- | --- |
| **Doğrudan haber verisi** | Bitcoin | Kripto haberlerinden hesaplanır. |
| **Dolaylı haber verisi** | Altın, BIST 100 | Bunlara özel haber yoktur; genel piyasa haberleri kullanılır. |
| **Haber duygusu uygulanamaz** | Dolar/TL, Euro/TL | Yalnızca fiyat gösterilir. |

Haber havası ile fiyatın birlikte hareket etmesi, birinin diğerine neden olduğunu göstermez.

### 5. Canlı Haber Akışı

Haberler güne göre sıralanır (Bugün, Dün, tarih). Her haber kartında:

| Gördüğünüz | Anlamı |
| --- | --- |
| Kaynak adı ve saat | Haberin nereden ve ne zaman geldiği. |
| Başlık | Haberin başlığı (İngilizce). Karta basınca haberin kendisi yeni sekmede açılır. |
| **OLUMLU / OLUMSUZ / NÖTR** | Yazının tonu. |
| **AI Güven Skoru** ve alttaki çubuk | Yapay zekânın bu etiketten ne kadar emin olduğu. |

> **Önemli:** "Olumlu, %95" demek "fiyat %95 ihtimalle yükselecek" demek **değildir**. Yalnızca yapay zekânın yazıyı olumlu bulduğundan çok emin olduğunu gösterir.

Listenin üstündeki filtrelerle yalnızca **Borsa & Ekonomi** veya **Kripto Para** haberlerini, yalnızca olumlu, olumsuz ya da nötr olanları gösterebilirsiniz. Daha eski haberler için en alttaki **Daha Fazla Yükle** düğmesine basın.

## Nasıl kullanılır?

### Giriş yapmadan

Fiyatları, haberleri, piyasa beklentisini ve grafiği hemen kullanabilirsiniz. Hesap gerekmez.

### Hesap açma (ücretsiz)

1. Sağ üstten **Giriş Yap**, ardından **Kayıt Ol** yazısına basın.
2. İsim, soyisim, e-posta ve şifrenizi yazın. Şifre **en az 15 karakter** olmalıdır. Aklınızda kalacak uzun bir cümle iyi bir seçimdir.
3. **Doğrulama Kodu Gönder** düğmesine basın.
4. E-postanıza gelen 6 haneli kodu yazıp **Doğrula ve Hesabı Aç** düğmesine basın. Kod gelmezse **spam** klasörüne bakın. Kod 10 dakika geçerlidir.

Giriş yaptığınızda 7 gün boyunca oturumunuz açık kalır. Ortak bir bilgisayarda işiniz bitince **Çıkış** yapın.

### Takip listesi

İlgilendiğiniz varlığın yer imi simgesine basın. Haber bölümünde **Sadece Takip Ettiklerim** seçeneğini açınca yalnızca ilgili haberler görünür. Bitcoin için kripto haberleri, diğer varlıklar için genel piyasa haberleri gösterilir.

### Portföy (elinizdekilerin değeri)

1. Dolar, euro, altın veya Bitcoin kutusundaki **＋** işaretine basın.
2. Elinizdeki **toplam** miktarı yazın. Yeni yazdığınız sayı eskisinin yerine geçer, üstüne eklenmez.
3. İsterseniz miktar yerine **TL Karşılığı** girin. Altın için ayrıca **Gram** seçeneği vardır.
4. **Bakiyeyi Kaydet** düğmesine basın.

Sayfanın en üstünde şunlar görünür:

- **Toplam Varlığım:** dolar olarak, altında yaklaşık TL karşılığı.
- **Varlık kartları:** her birinin miktarı ve değeri; kalem simgesiyle düzenlenir, çöp kutusuyla silinir.
- **Portföy Haber Duygusu:** elinizdeki varlıklarla ilgili son 7 günün haber havası. −1 çok olumsuz, +1 çok olumlu demektir. Bu bir risk ölçümü değildir.

**Hesaplanamadı** yazıyorsa bir fiyat alınamamıştır. Site eksik bir toplam göstermek yerine bunu söyler. BIST 100 bir endeks olduğu için portföye eklenemez.

### Portföy Asistanı (sohbet)

Giriş yapınca ekranın köşesinde sohbet simgesi belirir. Türkçe soru sorabilirsiniz, örneğin: *"Son haberlerin havası nasıl?"* Asistan portföyünüzdeki miktarları ve son 10 haberi görür; güncel fiyatları görmez. Yanıtları yanlış olabilir.

## Sık sorulan sorular

**Haberler neden İngilizce?** Kaynaklar İngilizce yayın yapıyor ve başlıklar çevrilmeden gösteriliyor.

**Altını takibe aldım ama altın haberi görmüyorum. Neden?** Haberler yalnızca iki gruba ayrılıyor: genel piyasa ve kripto. Altın, genel piyasa haberlerini gösterir.

**Kayıt kodu gelmedi.** Spam klasörüne bakın ve e-posta adresinizi kontrol edin. Aynı adrese yeni kod istemek için 60 saniye bekleyin.

**Şifremi unuttum, ne yapacağım?** Şu an "şifremi unuttum" özelliği yok.

**"Çok fazla istek" veya "Rate limit exceeded" uyarısı aldım.** Kısa sürede çok fazla deneme yapılmıştır. Biraz bekleyip tekrar deneyin.

**Fiyatlar anlık mı?** Ücretsiz kaynaklardan gelir; birkaç dakika gecikmeli olabilir. Alım satım yaparken bankanızın veya aracı kurumunuzun fiyatına bakın.

## Gizliliğiniz

- Şifreniz okunabilir halde saklanmaz.
- Şifrenizi değiştirdiğinizde eski oturumların hepsi kapanır.
- **Sohbet asistanını kullanırsanız** mesajınız, portföyünüzdeki varlık ve miktarlar ile son haberler, yanıt üretilmesi için Google Gemini'ye gönderilir. Mesaja gizli bilgi yazmayın.

## Geliştiriciler için

Arayüz React, sunucu tarafı FastAPI (Python), veriler PostgreSQL ve Redis üzerindedir.

| Belge | Konu |
| --- | --- |
| [Geliştirme ve kurulum rehberi](docs/GELISTIRME.md) | Kendi bilgisayarınızda çalıştırma, ayarlar, testler, API, sorun giderme |
| [Coolify dağıtımı](docs/DEPLOYMENT_COOLIFY.md) | Sunucu ve yayın adımları |
| [E-posta doğrulama](docs/EMAIL_VERIFICATION.md) | Kayıt kuralları ve e-posta ayarları |
| [Sunucu yedekleme](docs/BACKUPS_LINUX.md) · [Yedek uyarıları](docs/BACKUP_ALERTS.md) · [Yerel yedekleme](docs/BACKUPS.md) | Yedekler |
| [Şifre değiştirme](docs/PASSWORD_CHANGE.md) | Oturumlara etkisi |
| [Performans iyileştirmeleri](docs/PERFORMANCE_IMPROVEMENTS.md) · [Performans raporu](docs/PERFORMANCE_REPORT.md) | Ölçümler |
