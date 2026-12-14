# 🛍️ E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı

> Tekirdağ Namık Kemal Üniversitesi — Bilgisayar Mühendisliği 4. Sınıf
> **Görüntü İşleme Dersi Proje Ödevi**
>
> **Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)


---

## 📌 Proje Hakkında

E-ticaret sitelerinde ürün fotoğraflarının **beyaz veya şeffaf arka plan** üzerinde sunulması standart bir gerekliliktir. Bu iş genelde Photoshop gibi araçlarla elle yapılır ve çok zaman alır.

Bu projede, **ürün fotoğraflarından arka planı otomatik olarak kaldıran** ve ürünü öne çıkaran bir araç geliştiriyoruz. Aracın çıktısı:
- Şeffaf arka planlı **PNG** (RGBA),
- İstenirse **beyaz / düz renk** arka planlı görsel.

### Problemin Teknik Karşılığı: Segmentasyon
Arka plan kaldırma, aslında bir **ikili (binary) segmentasyon** problemidir: Görüntüdeki her piksel için *"bu piksel ürüne mi ait, arka plana mı?"* sorusu cevaplanır. Bu cevabın sonucu bir **maske**dir (ürün = 1 / beyaz, arka plan = 0 / siyah). Maske, orijinal görüntünün **alfa kanalı** olarak kullanılarak şeffaf PNG elde edilir.

```
Girdi Fotoğraf ──► Segmentasyon (GrabCut / U-Net) ──► Ham Maske
                                                          │
                                                          ▼
         Şeffaf PNG ◄── Alfa Kanalı Birleştirme ◄── Son İşlem (morfoloji, kenar yumuşatma)
```

---

## 🧠 Kullanılan Yöntemler

### 1. GrabCut (Klasik Görüntü İşleme)
- OpenCV içinde hazır bulunan, **eğitim gerektirmeyen** bir yöntem.
- Kullanıcı ürünün etrafına bir dikdörtgen çizer; dikdörtgenin dışı "kesin arka plan" kabul edilir.
- Ön plan ve arka planın renk dağılımlarını **Gaussian Mixture Model (GMM)** ile modeller, sınırı **Graph Cut** algoritmasıyla bulur.
- **Rolü:** Projenin *baseline* (temel karşılaştırma) yöntemi ve ders içeriğiyle doğrudan bağlantı.
- **Zayıf yanı:** Ürün ile arka plan renkleri benzerse başarısız olur, kullanıcı etkileşimi ister.

### 2. U-Net (Derin Öğrenme — Ana Yöntem)
- Encoder–decoder mimarisine sahip, **skip connection**'lar sayesinde ince detayları koruyan bir segmentasyon ağı.
- Hazır sınıflara bağlı değildir; **"ürün / arka plan"** şeklinde ikili maske üretmek için **bizim tarafımızdan eğitilecek**.
- Sıfırdan eğitilmeyecek; ImageNet üzerinde önceden eğitilmiş bir encoder (ör. ResNet34) kullanılarak **transfer learning** yapılacak.
- **Rolü:** Projenin ana, tamamen otomatik yöntemi.

### 3. Son İşlem (Post-processing — Klasik Görüntü İşleme)
Model maskeleri kenarlarda tırtıklı ve küçük delikli olabilir. Bunun için:
- **Morfolojik açma / kapama** → küçük gürültü ve delikleri temizleme,
- **Gaussian blur / guided filter** → kenar yumuşatma (daha doğal kesim),
- **En büyük bağlı bileşeni koruma** → ürün dışındaki küçük parçaları atma.

### (Opsiyonel) Referans Karşılaştırma
Zaman kalırsa, hazır bir arka plan kaldırma modeli (ör. U²-Net tabanlı `rembg`) **sadece karşılaştırma amaçlı** sonuç tablosuna eklenebilir.

---

## 🤔 Neden DeepLabV3+ Kullanmadık?
Hocamızın önerdiği yöntemlerden biri olan DeepLabV3+'ı değerlendirdik ancak uygulamaya dahil etmedik. Bu konu sunumda **ayrı bir slaytta** anlatılacaktır.

| ➕ Artıları | ➖ Eksileri (bizim senaryomuz için) |
|---|---|
| Atrous (dilated) convolution ile çok ölçekli bağlamı iyi yakalar | Hazır modeller **COCO / Pascal VOC sınıflarıyla** (insan, araba, kedi vb.) eğitilmiştir; ayakkabı, çanta, kozmetik gibi **e-ticaret ürünleri bu sınıflarda yok** |
| ASPP modülü sayesinde farklı boyuttaki nesneleri iyi ayırır | Semantik segmentasyon yapar ("bu ne?"), bizim ihtiyacımız ise sınıftan bağımsız **"öndeki nesne hangisi?"** sorusu |
| Hazır önceden eğitilmiş ağırlıklarla hızlı başlangıç | Daha ağır bir model; fine-tune için daha fazla GPU ve süre ister |
| Literatürde güçlü bir referans | Ürünler için U-Net'e göre belirgin bir avantaj sağlamadan daha fazla karmaşıklık getirir |

---

## 🗂️ Veri Seti

| Veri Seti | Kullanım Amacı | Açıklama |
|---|---|---|
| **DUTS** (DUTS-TR / DUTS-TE) | U-Net eğitimi ve testi | "Salient object detection" veri seti: her görüntüde öne çıkan bir nesne ve elle çizilmiş maskesi var. Sınıftan bağımsız olduğu için ürün senaryosuna uygun. |
| **Kendi E-Ticaret Test Setimiz** | Gerçek senaryoda değerlendirme | 50–100 adet ürün fotoğrafı (ayakkabı, çanta, saat, kozmetik, elektronik vb.), maskeleri ekip tarafından etiketlenecek (ör. CVAT veya Label Studio ile). |

> Veri setleri boyutları nedeniyle **repoya eklenmez**; indirme talimatları `docs/veri_seti.md` dosyasındadır.

---

## 📏 Değerlendirme Metrikleri

| Metrik | Ne Ölçer? |
|---|---|
| **IoU (Intersection over Union)** | Tahmin edilen maske ile gerçek maskenin örtüşme oranı |
| **Dice / F1 Skoru** | Örtüşmenin alternatif ölçüsü; küçük nesnelerde daha dengeli |
| **MAE (Mean Absolute Error)** | Piksel bazında ortalama hata |
| **Çıkarım Süresi** | Görüntü başına işlem süresi (ms) — e-ticarette toplu işlem için kritik |

Tüm yöntemler **aynı test görüntüleri** ve **aynı metrik fonksiyonlarıyla** değerlendirilecektir.

---

## 🛠️ Kullanılacak Teknolojiler

- **Python 3.10+**
- **OpenCV** (`opencv-python`) — GrabCut, morfolojik işlemler, görüntü okuma/yazma
- **NumPy**
- **PyTorch** + **torchvision** — U-Net eğitimi
- **segmentation-models-pytorch** — hazır U-Net mimarisi ve önceden eğitilmiş encoder'lar
- **albumentations** — veri artırma (data augmentation)
- **matplotlib** — grafikler ve görsel karşılaştırmalar
- **pandas** — sonuç tabloları
- **tqdm** — ilerleme çubukları
- **FastAPI + uvicorn** — web sitesi (Vitrin, localhost); arayüz düz HTML / CSS / JS, internet gerektirmez
- **Google Colab** — GPU ile model eğitimi

---

## 📁 Proje Klasör Yapısı

```
background-removal/
├── README.md
├── backup.md             # Projeyi sıfırdan aynı hale getirme rehberi (kararlar + gerekçeler)
├── requirements.txt      # Python paketleri
├── data_requirements.txt # İndirilecek / hazırlanacak veriler (pip ile kullanılmaz)
├── .gitignore
├── data/
│   ├── raw/              # İndirilen ham veri (git'e eklenmez)
│   │   ├── DUTS-TR/
│   │   └── DUTS-TE/
│   ├── processed/        # Ön işlenmiş veri (git'e eklenmez)
│   └── ecommerce_test/   # Kendi e-ticaret test setimiz
│       ├── images/       #   Ürün fotoğrafları
│       └── masks/        #   Aynı adlı ikili maskeler (demoda metrik göstermek için de kullanılır)
├── src/                  # Kaynak kodlar (bkz. "GrabCut Modülü — Kullanım ve Entegrasyon")
│                         #   Hazır: image_io.py, preprocess.py, postprocess.py, result.py, grabcut.py
│                         #   Eklenecek: unet.py, metrics.py, dataset.py
├── notebooks/            # Colab eğitim ve deney defterleri
├── models/               # Eğitilmiş model ağırlıkları (git'e eklenmez — demo bilgisayarına elle kopyalanır)
├── results/
│   ├── ornek_ciktilar/   # Önce / sonra görselleri (canlı demo için yedek görseller de burada)
│   ├── grafikler/        # Loss, IoU grafikleri
│   └── tablolar/         # Metrik karşılaştırma tabloları
├── docs/                 # Plan, görev dağılımı, veri seti, metrik, rapor ve sunum taslakları
└── app/                  # Vitrin web sitesi: FastAPI sunucu (main.py) + yöntem listesi (methods.py) + static/ (HTML/CSS/JS)
                          #   Sekme 1: Tek yöntem → şeffaf/beyaz arka planlı indir
                          #   Sekme 2: Karşılaştırma → tüm yöntemler yan yana + süre + IoU/Dice/MAE
                          #   Model kodu içermez; src/ modüllerini çağırır
```

---

## 🗺️ Yol Haritası

| Faz | İçerik | Tahmini Süre |
|---|---|---|
| **Faz 0 — Kurulum** | Repo, klasör yapısı, ortam kurulumu, Colab hazırlığı | 1–2 gün |
| **Faz 1 — GrabCut** | GrabCut ile uçtan uca ilk sonuç (fotoğraf → şeffaf PNG) | 2–3 gün |
| **Faz 2 — Veri & Metrikler** | DUTS'u indirme, kendi test setini toplama ve etiketleme, metrik kodları | 3–4 gün |
| **Faz 3 — U-Net Eğitimi** | Transfer learning ile eğitim, loss/IoU takibi, en iyi modeli kaydetme | 1–1,5 hafta |
| **Faz 4 — Son İşlem** | Morfoloji, kenar yumuşatma, önce/sonra karşılaştırması | 2–3 gün |
| **Faz 5 — Arayüz** | Vitrin web sitesi: fotoğraf yükle → yöntem seç → arka planı kaldır → "Karşılaştır" ile diğer yöntem yan yana | 2–3 gün |
| **Faz 6 — Deneyler** | Tüm yöntemlerin karşılaştırılması, hata analizi | 3–4 gün |
| **Faz 7 — Rapor & Sunum** | Word raporu, sunum slaytları, README'nin son hali | 1 hafta |

> 💡 **Kural:** GrabCut ve metrik kodları **ilk haftada** bitirilmeli. Derin öğrenme kısmı genelde beklenenden uzun sürer.

---

## 👥 Görev Dağılımı

| Görev | Sorumlu |
|---|---|
| GrabCut uygulaması | İbrahim Emir Çınkır |
| Son işlem (post-processing) | İbrahim Emir Çınkır |
| Web sitesi (Vitrin) | Ömer Türkoğlu |
| Veri seti hazırlığı ve etiketleme | Ömer Türkoğlu |
| U-Net eğitimi ve deneyleri | Ömer Türkoğlu |
| Metrik kodları | **Birlikte** (sonuçların karşılaştırılabilir olması için) |
| Deneyler ve hata analizi | **Birlikte** |
| Rapor ve sunum | **Birlikte** |

---

## 📝 Rapor İskeleti (Word)

1. **Giriş** — Problem tanımı, e-ticaretteki önemi, projenin amacı
2. **Literatür Taraması** — GrabCut (GMM + Graph Cut), U-Net (encoder-decoder, skip connection), DeepLabV3+ (atrous convolution, ASPP) ve neden tercih edilmediği
3. **Veri Seti ve Ön İşleme** — DUTS, kendi test setimiz, etiketleme süreci, veri artırma
4. **Yöntem ve Uygulama** — Her yöntemin uygulama detayları, eğitim ayarları (hiperparametreler)
5. **Son İşlem** — Morfolojik işlemler ve kenar yumuşatmanın etkisi
6. **Deneyler ve Sonuçlar** — Metrik tabloları, eğitim grafikleri, görsel karşılaştırmalar
7. **Hata Analizi** — Hangi ürünlerde hangi yöntem neden başarısız oldu (şeffaf ürünler, ince detaylar, arka planla benzer renkler vb.)
8. **Sınırlılıklar** — Saç/tüy gibi ince detaylar, yansıtıcı ve şeffaf yüzeyler
9. **Sonuç ve Gelecek Çalışmalar**
10. **Kaynakça**

---

## 🚀 Kurulum ve Kullanım

```bash
git clone https://github.com/omeerturkoglu/bg-removal-benchmark.git
cd bg-removal-benchmark
pip install -r requirements.txt
```

> GrabCut modülü yalnızca `opencv-python` ve `numpy` ister. Tüm komutlar ve `import`'lar **proje kök klasöründen** çalıştırılmalıdır (`from src.grabcut import ...`).

### Web sitesi (Vitrin)

```bash
python -m app          # http://127.0.0.1:8000 adresinde açılır, tarayıcı otomatik başlar (kapatmak: Ctrl+C)
```

- U-Net için `models/best.pth` gerekir (git'te yok, Drive'dan kopyalanır). Dosya yoksa site çalışır, U-Net kartı "kullanılamıyor" görünür.
- Örnek ürün fotoğrafları `data/ecommerce_test/images/` klasöründen gelir (git'te yok, Drive'dan kopyalanır). Yoksa sadece yükleme alanı görünür.
- Akış: fotoğraf yükle (veya örneğe tıkla) → GrabCut / U-Net seç → **Arka Planı Kaldır** → **Karşılaştır** ile diğer yöntem yan yana.
  Görünümler: *Sonuç* (şeffaf / beyaz / gri / renkli zemin), *Maske* (GrabCut için son işlem önce/sonra), *Vitrin kartı* (ürün kartı önizlemesi). PNG olarak indirilebilir.
- Model sunucu açılırken bir kez RAM'e yüklenir ve **bilgisayarın kendi işlemcisinde (CPU)** çalışır: internet, GPU veya Colab gerekmez.
- Yeni yöntem eklemek (ör. DeepLabV3+): `app/methods.py` içindeki `METHODS` sözlüğüne bir kayıt eklemek yeterli.

---

## ✂️ GrabCut Modülü — Kullanım ve Entegrasyon

Resim alır, arka planı silinmiş resim verir. Web sitesi, Gradio, Flask/FastAPI, Colab defteri veya komut satırından aynı şekilde çağrılır. Arayüz kodu modelin içine, model kodu arayüzün içine girmez.

### Dosyalar

| Dosya | Görevi | Kim kullanır? |
|---|---|---|
| `src/image_io.py` | Her türlü girdiyi okur (yol, bayt, NumPy, PIL), RGBA / düz renk kompozisyon, PNG/JPG kodlama | Tüm yöntemler + web sitesi |
| `src/preprocess.py` | Ön işlem: küçültme (uzun kenar 640 px), bilateral filtre, şeffaf girdiyi kesin arka plan yapma | GrabCut |
| `src/grabcut.py` | `segment()` (sadece GrabCut), `remove_background()` (uçtan uca), komut satırı | Web sitesi |
| `src/postprocess.py` | Son işlem: açma/kapama, küçük parçaları atma, küçük delik doldurma, büyütme, kenar yumuşatma | GrabCut **ve U-Net** (yöntemden bağımsız) |
| `src/result.py` | Ortak sonuç tipi `BackgroundRemovalResult` | Tüm yöntemler + web sitesi |

### İşlem hattı

```
girdi (JPG/PNG yolu, dosya baytları, NumPy, PIL)
  → load_image      : BGR'ye çevir, EXIF yönünü uygula, (varsa) alfa kanalını ayır
  → ÖN İŞLEM        : uzun kenarı 640 px'e küçült → bilateral filtre → şeffaf alanları "kesin arka plan" yap
  → cv2.grabCut     : dikdörtgen (varsayılan: kenarlardan %5 pay) + isteğe bağlı fırça ipuçları, 5 iterasyon
  → SON İŞLEM       : açma → kapama → küçük parçaları at → küçük delikleri doldur
  → orijinal boyuta büyüt → kenarı yumuşat (feather) → alfa kanalı
  → BackgroundRemovalResult  (.rgba / .on_color() / .to_bytes() / .save())
```

### 1) Python'dan kullanım

```python
from src.grabcut import remove_background

sonuc = remove_background("foto.jpg")          # yol, bayt, NumPy dizisi veya PIL.Image olabilir

sonuc.save("foto_seffaf.png")                  # şeffaf arka plan (PNG)
sonuc.save("foto_beyaz.jpg", background="white")  # beyaz arka plan ("#RRGGBB" de olur)

png_bayt = sonuc.to_bytes()                    # web yanıtı için PNG baytları
rgba     = sonuc.rgba                          # (H, W, 4) RGBA uint8 NumPy dizisi
maske    = sonuc.mask                          # (H, W) uint8, 0/255 → metrik hesabı için
print(sonuc.timings_ms)                        # {'preprocess', 'segmentation', 'postprocess', 'total'} ms
```

### 2) Komut satırından kullanım

```bash
python -m src.grabcut foto.jpg                         # → foto_nobg.png (şeffaf)
python -m src.grabcut foto.jpg -o cikti.jpg --bg white # beyaz arka plan
python -m src.grabcut data/ecommerce_test/images -o results/grabcut --save-mask   # klasörün tamamı + maskeler
python -m src.grabcut foto.jpg --rect 100,50,800,600   # kendi dikdörtgenin (x,y,genişlik,yükseklik)
python -m src.grabcut --help                           # tüm seçenekler
```

### 3) Girdi / çıktı sözleşmesi

| | Tip | Ayrıntı |
|---|---|---|
| **Girdi** | `str` / `Path` | JPG, PNG, BMP, WEBP, TIFF. Türkçe karakterli yollar desteklenir. |
| | `bytes` | Web sitesine yüklenen dosyanın ham baytları (format otomatik anlaşılır). |
| | `numpy.ndarray` | **Varsayılan kanal düzeni RGB** (Gradio / PIL / matplotlib). `cv2.imread` ile okuduysan `color_order="bgr"` ver. Gri, 16-bit ve float (0–1) diziler de kabul edilir. |
| | `PIL.Image` | Her mod kabul edilir. |
| | Şeffaf PNG | Şeffaf alanlar otomatik olarak arka plan sayılır, çıktıda da şeffaf kalır. |
| **Çıktı** | `BackgroundRemovalResult` | Aşağıdaki alanlar. Dışarı verilen tüm görüntüler **RGB / RGBA** düzenindedir. |

| Alan / metot | Döndürdüğü |
|---|---|
| `.rgba` | Şeffaf sonuç, `(H, W, 4)` RGBA `uint8` |
| `.on_color("white")` | Düz renk arka planlı sonuç, `(H, W, 3)` RGB `uint8` |
| `.to_bytes(background=None, ext=".png")` | Dosya baytları. `background=None` → şeffaf PNG |
| `.save(yol, background=None)` / `.save_mask(yol, raw=False)` | Diske yazar |
| `.mask` / `.raw_mask` | Son işlem **sonrası / öncesi** ikili maske, `(H, W)` `uint8` 0/255 |
| `.alpha` | Kenarı yumuşatılmış alfa, `(H, W)` `uint8` 0–255 |
| `.timings_ms` | Aşama süreleri ve toplam süre (ms) |
| `.info` | Kullanılan dikdörtgen, işleme çözünürlüğü, iterasyon sayısı |

> ⚠️ **Şeffaf çıktı her zaman PNG olmalı.** JPEG şeffaflığı desteklemez; `.jpg` ile kaydedilecekse `background=` verilmelidir. Maskeler de PNG kaydedilir (JPEG sıkıştırması maske kenarlarını bozar).

Hatalı girdide (boş dosya, görüntü olmayan dosya, 8 px'ten küçük görüntü) `ValueError` türünden bir hata fırlatılır (`ImageReadError` da bunun alt sınıfıdır); web tarafında yakalanıp kullanıcıya mesaj gösterilmelidir.

### 4) Web sitesine bağlama

Web sitesi sadece **"bayt al → `remove_background` → bayt ver"** yapar. Örnek (FastAPI; Flask'ta da aynı mantık):

```python
from fastapi import FastAPI, UploadFile, Response
from src.grabcut import remove_background

app = FastAPI()

@app.post("/remove-bg/grabcut")
async def grabcut_endpoint(file: UploadFile, bg: str | None = None):
    try:
        sonuc = remove_background(await file.read())
    except ValueError as e:
        return Response(str(e), status_code=400)
    return Response(sonuc.to_bytes(background=bg), media_type="image/png",
                    headers={"X-Time-Ms": f"{sonuc.timings_ms['total']:.0f}"})
```

Gradio ile (görüntü NumPy RGB olarak gelir):

```python
import gradio as gr
from src.grabcut import remove_background

def calistir(img):                     # img: (H, W, 3) RGB
    return remove_background(img).rgba # (H, W, 4) RGBA → Gradio şeffaf gösterir

gr.Interface(calistir, gr.Image(type="numpy"), gr.Image(type="numpy", format="png")).launch()
```

**Kullanıcının dikdörtgen çizmesi / fırçayla düzeltme** (opsiyonel): arayüz bu bilgileri orijinal görüntü pikselleri cinsinden verir:

```python
remove_background(img, rect=(x, y, genislik, yukseklik))   # dikdörtgenin dışı kesin arka plan
remove_background(img, sure_fg=on_plan_firca, sure_bg=arka_plan_firca)  # (H, W) bool maskeler
```

### 5) Karşılaştırma ekranı ve U-Net'in aynı yapıya bağlanması

Karşılaştırma ekranının tek kodla çalışması için **her yöntem aynı şeyi döndürmelidir**: `BackgroundRemovalResult`.

**Karar:** Yöntemlerin aynı ön / son işlemden geçmesi gerekmez. GrabCut kendi hattıyla (ön işlem → GrabCut → son işlem) çalışır. U-Net (`src/unet.py` → `remove_background`) kendi akışıyla çalışır:

1. Girdiyi `src.image_io.load_image(source)` ile okur → `(bgr, alpha)`,
2. Modelin kendi ön işlemi (320 px + ImageNet normalizasyonu) ile olasılık haritası üretir,
3. `alpha` = modelin yumuşak kenarlı olasılığı, `mask` = 0.5 eşiğiyle 0/255; son işlem uygulanmaz (`raw_mask = mask`),
4. `BackgroundRemovalResult(method="unet", ...)` döndürür.

Böylece web sitesi yöntemleri bir sözlükte toplar:

```python
from src.grabcut import remove_background as grabcut
from src.unet import remove_background as unet

YONTEMLER = {"GrabCut": grabcut, "U-Net": unet}   # sitede: app/methods.py
sonuclar = {ad: f(girdi) for ad, f in YONTEMLER.items()}
# her sonuç için: .rgba, .mask, .timings_ms["total"]  → yan yana göster
```

**Metrikler** (`src/metrics.py`, birlikte yazılacak) yalnızca `sonuc.mask` ile gerçek maskeyi (`data/ecommerce_test/masks/<ad>.png`) karşılaştırır; maskeler aynı boyutta ve 0/255'tir. Son işlemin etkisini ölçmek için `sonuc.raw_mask` kullanılır.

### 6) Ayarlar

```python
from src.grabcut import remove_background, GrabCutConfig
from src.preprocess import PreprocessConfig
from src.postprocess import PostprocessConfig

ayar = GrabCutConfig(
    iterations=5,          # GrabCut iterasyonu
    margin=0.05,           # otomatik dikdörtgen payı (kenarların %5'i)
    seed=0,                # sabit tohum → aynı girdi her zaman aynı sonuç
    preprocess=PreprocessConfig(max_side=640, denoise=True),
    postprocess=PostprocessConfig(),   # None → son işlem kapalı ("önce/sonra" karşılaştırması için)
)
sonuc = remove_background("foto.jpg", config=ayar)
```

| Ayar | Varsayılan | Etkisi |
|---|---|---|
| `max_side` | 640 | İşleme çözünürlüğü. Büyütmek kaliteyi az artırır, süreyi çok artırır. Çıktı her zaman orijinal boyuttadır. |
| `denoise` | `True` | Bilateral filtre; dokulu arka planlarda renk modelini temizler. |
| `min_component_ratio` | 0.15 | En büyük parçanın %15'inden küçük kopuk parçalar silinir (birden fazla nesne korunur). |
| `max_hole_ratio` | 0.01 | Nesne alanının %1'inden küçük delikler doldurulur; çanta sapı içi gibi büyük boşluklar korunur. |
| `feather_sigma_ratio` | 0.0015 | Kenar yumuşatma miktarı; 0 → keskin kenar. |

### 7) Bilinen sınırlılıklar (rapor / hata analizi için)

- **Otomatik dikdörtgen**, nesnenin ortada olduğunu ve görüntü kenarına değmediğini varsayar. Nesne kenara taşıyorsa taşan kısım kesilir → `rect` veya fırça ipucu verilmelidir.
- Nesne ile arka plan **renkleri benzerse** GrabCut (renk modeli) başarısız olur.
- Saç, tüy, şeffaf cam gibi **yarı saydam** bölgeler ikili maskeyle tam ayrılamaz.
- Hız: 640 px işleme çözünürlüğünde görüntü başına yaklaşık 1–2 sn (CPU). Sürenin çoğu `cv2.grabCut` çağrısıdır.

---

## 📊 Sonuçlar

> Bu bölüm deneyler tamamlandığında doldurulacaktır (metrik tablosu + önce/sonra görselleri).

---

## 📚 Kaynaklar

- Rother, C., Kolmogorov, V., & Blake, A. (2004). *"GrabCut": Interactive Foreground Extraction using Iterated Graph Cuts.* ACM SIGGRAPH.
- Ronneberger, O., Fischer, P., & Brox, T. (2015). *U-Net: Convolutional Networks for Biomedical Image Segmentation.* MICCAI.
- Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). *Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation (DeepLabV3+).* ECCV.
- Wang, L., et al. (2017). *Learning to Detect Salient Objects with Image-Level Supervision (DUTS).* CVPR.
