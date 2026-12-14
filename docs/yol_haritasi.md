# 🗺️ Yol Haritası

E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı — fazlar ve yapılacaklar listesi.

> 💡 **Kural:** GrabCut ve metrik kodları **ilk haftada** bitirilmeli. Derin öğrenme kısmı genelde beklenenden uzun sürer.

| Faz | İçerik | Tahmini Süre |
|---|---|---|
| Faz 0 — Kurulum | Repo, klasör yapısı, ortam kurulumu, Colab hazırlığı | 1–2 gün |
| Faz 1 — GrabCut | GrabCut ile uçtan uca ilk sonuç | 2–3 gün |
| Faz 2 — Veri & Metrikler | DUTS, kendi test setimiz, metrik kodları | 3–4 gün |
| Faz 3 — U-Net Eğitimi | Transfer learning ile eğitim | 1–1,5 hafta |
| Faz 4 — Son İşlem | Morfoloji, kenar yumuşatma | 2–3 gün |
| Faz 5 — Arayüz | Vitrin web sitesi (localhost) | 2–3 gün |
| Faz 6 — Deneyler | Karşılaştırma ve hata analizi | 3–4 gün |
| Faz 7 — Rapor & Sunum | Word raporu, slaytlar, README | 1 hafta |

---

## Faz 0 — Kurulum (1–2 gün)

- [x] Proje klasör yapısının oluşturulması
- [x] `requirements.txt` ve `.gitignore` dosyalarının hazırlanması
- [x] `docs/` altındaki planlama dokümanlarının hazırlanması
- [x] Yerel git reposunun başlatılması
- [x] GitHub'da public uzak repo oluşturulması ve ilk push (`omeerturkoglu/bg-removal-benchmark`)
- [x] Gizlilik kontrolü (commit e-postası noreply, gizli dosyalar `.gitignore`'da)
- [x] Rollerin paylaşılması (Kişi A: İbrahim Emir Çınkır, Kişi B: Ömer Türkoğlu)
- [x] README'deki agent hazırlık talimatları bölümünün silinmesi
- [x] İbrahim'in GitHub collaborator davetini kabul etmesi
- [ ] Her iki ekip üyesinin yerelde sanal ortam (`venv`) kurması
- [ ] `pip install -r requirements.txt` ile bağımlılıkların kurulması
- [ ] Google Colab'da GPU'lu çalışma ortamının hazırlanması (Drive bağlantısı, repo klonlama)
- [x] Branch kuralı: herkes kendi branch'inde çalışır (`Omer`, `Emir`), `main`'e doğrudan commit atılmaz; işler Pull Request ile `main`'e birleştirilir
- [ ] Kod stili kurallarının belirlenmesi

## Faz 1 — GrabCut (2–3 gün)

- [x] Görüntü okuma/yazma yardımcılarının yazılması (`src/image_io.py`)
- [x] Dikdörtgen tabanlı GrabCut uygulaması (`src/grabcut.py`)
- [x] Ön işlem: küçültme, bilateral filtre, şeffaf girdi desteği (`src/preprocess.py`)
- [x] Maskeden alfa kanalı üretilip şeffaf PNG (RGBA) kaydedilmesi
- [x] Beyaz / düz renk arka plan seçeneğinin eklenmesi
- [x] Dikdörtgenin otomatik belirlenmesi (kenarlardan %5 pay) + kullanıcı dikdörtgeni / fırça ipucu desteği
- [x] Komut satırı arayüzü (`python -m src.grabcut`) ve README'ye entegrasyon rehberi
- [x] Sentetik görüntülerle uçtan uca test (yol, bayt, NumPy, PIL, şeffaf PNG, EXIF, 16-bit girdiler)
- [ ] Gerçek fotoğraflar üzerinde uçtan uca test
- [ ] İlk önce/sonra görsellerinin `results/ornek_ciktilar/` klasörüne kaydedilmesi

## Faz 2 — Veri & Metrikler (3–4 gün)

- [ ] DUTS-TR / DUTS-TE veri setinin indirilip `data/raw/` altına yerleştirilmesi
- [ ] Veri setinin ön işlenmesi (yeniden boyutlandırma, maske ikilileştirme) → `data/processed/`
- [x] Eğitim / doğrulama ayrımının yapılması (DUTS-TR: %90 train / %10 val, seed=42)
- [x] 50–100 adet e-ticaret ürün fotoğrafının toplanması (60 adet, Openverse CC lisanslı) (ayakkabı, çanta, saat, kozmetik, elektronik vb.)
- [ ] Ürün fotoğraflarının CVAT veya Label Studio ile etiketlenmesi → `data/ecommerce_test/`
- [x] Metrik fonksiyonlarının yazılması (`src/metrics.py`): IoU, Dice/F1, MAE, çıkarım süresi
- [x] Metrik fonksiyonlarının basit örneklerle doğrulanması
- [ ] GrabCut'ın test setleri üzerinde ilk metrik sonuçlarının alınması (baseline)

## Faz 3 — U-Net Eğitimi (1–1,5 hafta)

- [x] PyTorch `Dataset` / `DataLoader` sınıflarının yazılması (`src/dataset.py`)
- [x] albumentations ile veri artırma hattının kurulması
- [x] segmentation-models-pytorch ile ResNet34 encoder'lı U-Net tanımlanması (`src/unet.py`)
- [x] Kayıp fonksiyonunun seçilmesi (ör. BCE + Dice)
- [x] Colab defterinde eğitim döngüsünün kurulması (`src/train.py`, kaldığı yerden devam eder) (`notebooks/`)
- [x] Loss ve IoU değerlerinin epoch bazında kaydedilmesi
- [x] En iyi doğrulama skoruna sahip modelin `models/` altına kaydedilmesi (Colab'dan Drive'a yedeklenmesi ve demo bilgisayarına kopyalanması)
- [ ] Hiperparametrelerin (öğrenme oranı, batch size, görüntü boyutu, epoch) kayıt altına alınması
- [x] Eğitim grafiklerinin `results/grafikler/` klasörüne kaydedilmesi

## Faz 4 — Son İşlem (2–3 gün)

- [x] Morfolojik açma / kapama uygulanması (`src/postprocess.py`)
- [x] En büyük bağlı bileşenin korunması (+ ona yakın büyüklükteki bileşenler, küçük delik doldurma)
- [x] Gaussian blur ile kenar yumuşatma (guided filter `opencv-contrib` gerektirdiği için eklenmedi)
- [x] Son işlemin GrabCut maskelerine uygulanması
- [ ] Son işlemin U-Net maskelerine uygulanması (fonksiyonlar hazır, U-Net modülü bekleniyor)
- [ ] Son işlem öncesi/sonrası metrik ve görsel karşılaştırma

## Faz 5 — Arayüz (2–3 gün)

> **Amaç:** Hocaya modellerin başarılı çalıştığını göstermek ve yöntemlerin çıktı farklarını yan yana sunmak.
> Arayüz (`app/`) model / işlem kodu içermez; tüm işlemler `src/` içindeki modüllerden çağrılır. Böylece demo ile rapordaki sonuçlar aynı koddan üretilir.

**Vitrin web sitesi (FastAPI + HTML/CSS/JS, `python -m app`)**

- [x] Sunucu (`app/main.py`) ve yöntem listesi (`app/methods.py`); yeni yöntem = tek kayıt
- [x] U-Net'in ortak sonuç tipine bağlanması (`src/unet.py` → `remove_background`, kendi akışıyla)
- [x] Fotoğraf yükleme (sürükle-bırak / tıkla, PNG-JPEG, en fazla 15 MB)
- [x] Yöntem seçimi (GrabCut / U-Net) ve tek tıkla arka plan kaldırma
- [x] Arka plan seçimi (şeffaf / beyaz / gri / renk) ve PNG indirme
- [x] "Karşılaştır": seçilmeyen yöntem de çalışır, sonuçlar yan yana + süreler (daha hızlı olan işaretlenir)
- [x] Maske görünümü; GrabCut için son işlem önce / sonra anahtarı
- [x] Vitrin kartı: sonucun e-ticaret ürün kartında önizlemesi
- [ ] Ömer'in kendi tarayıcısında denemesi
- [ ] (DeepLabV3+ yapılırsa) `app/methods.py`'ye eklenmesi
- [ ] Seçilen görüntü `data/ecommerce_test/` içindense (gerçek maskesi varsa) IoU, Dice ve MAE değerlerinin tablo halinde gösterilmesi
- [ ] İsteğe bağlı: maskelerin de (siyah-beyaz) yan yana gösterilmesi

**GrabCut girdisi**

- [ ] Otomatik dikdörtgen modu (kenarlardan sabit pay): karşılaştırma sekmesinde varsayılan
- [ ] Kullanıcının dikdörtgen çizebildiği mod (tek yöntem sekmesinde opsiyonel)

**Hazır demo örnekleri**

- [x] `data/ecommerce_test/` içinden 6 örnek seçilip arayüze hazır örnek (examples) olarak eklenmesi
- [ ] Örneklerin her kategoriyi ve bilinçli zor durumları (şeffaf şişe, ürünle benzer renkli arka plan, gölge) kapsaması

**Model ağırlıkları ve test**

- [ ] Colab'da eğitilen en iyi U-Net ağırlığının (`.pth`) indirilip demo bilgisayarında `models/` altına kopyalanması (ağırlıklar `.gitignore` nedeniyle git ile gelmez)
- [x] Ağırlık dosyası yoksa arayüzün anlaşılır bir uyarı vermesi
- [ ] Arayüzün yerelde ve Colab'da test edilmesi
- [ ] Sunum yapılacak bilgisayarda internetsiz (offline) çalıştığının test edilmesi

## Faz 6 — Deneyler (3–4 gün)

- [ ] Tüm yöntemlerin aynı test görüntüleri ve aynı metrik fonksiyonlarıyla değerlendirilmesi
- [ ] DUTS-TE ve kendi e-ticaret test setimiz için ayrı sonuç tabloları (`results/tablolar/`)
- [ ] Çıkarım süresi ölçümleri (CPU ve GPU)
- [ ] (Opsiyonel) `rembg` (U²-Net) ile referans karşılaştırma
- [ ] Hata analizi: şeffaf ürünler, ince detaylar, arka planla benzer renkler, yansıtıcı yüzeyler
- [ ] Başarılı/başarısız örneklerin görsel olarak derlenmesi

## Faz 7 — Rapor & Sunum (1 hafta)

- [ ] Word raporunun yazılması (bkz. `docs/rapor_taslagi.md`)
- [ ] Sunum slaytlarının hazırlanması (bkz. `docs/sunum_taslagi.md`)
- [ ] README'nin "Kurulum ve Kullanım" ve "Sonuçlar" bölümlerinin doldurulması
- [ ] Canlı demo bozulursa diye yedek karşılaştırma görsellerinin `results/ornek_ciktilar/` altına hazırlanması ve sunuma eklenmesi
- [ ] Demo provasının (sunum bilgisayarında, ağırlık dosyası yüklü halde) yapılması
- [ ] Son kontrol ve teslim
