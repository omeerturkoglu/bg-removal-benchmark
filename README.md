# 🛍️ E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı

> Tekirdağ Namık Kemal Üniversitesi — Bilgisayar Mühendisliği 4. Sınıf
> **Görüntü İşleme Dersi Proje Ödevi**
>
> **Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)


---

## ⚠️ AGENT İÇİN HAZIRLIK TALİMATLARI (Hazırlık bitince bu bölüm silinecek)

Bu README'yi okuyan agent, **yalnızca proje iskeletini ve dokümantasyon hazırlıklarını** yapacak.

### ❌ Kesinlikle YAPILMAYACAKLAR
- **Hiçbir şekilde kod yazılmayacak.** `.py`, `.ipynb` veya başka bir kaynak kod dosyası oluşturulmayacak, fonksiyon/sınıf iskeleti dahi yazılmayacak.
- Model indirilmeyecek, veri seti indirilmeyecek, eğitim başlatılmayacak.
- `pip install` veya başka bir paket kurulumu yapılmayacak.
- Uzak repoya (GitHub) **push yapılmayacak**; push'u ekip kendisi yapacak.

### ✅ YAPILACAKLAR
1. Aşağıdaki **"Proje Klasör Yapısı"** bölümündeki klasörleri oluştur. Boş klasörlerin git'te görünmesi için içlerine `.gitkeep` koy. `.py` dosyalarını **oluşturma**, sadece klasörleri oluştur.
2. `requirements.txt` dosyasını aşağıdaki **"Kullanılacak Teknolojiler"** listesine göre hazırla (sadece paket adları, versiyon sabitlemeden).
3. Python projesine uygun bir `.gitignore` hazırla. Mutlaka şunlar hariç tutulsun: `data/raw/`, `data/processed/`, `models/` içindeki ağırlık dosyaları (`*.pth`, `*.pt`, `*.onnx`), `__pycache__/`, `.ipynb_checkpoints/`, sanal ortam klasörleri (`venv/`, `.venv/`), `.env`.
4. `docs/` klasörü altında şu Markdown dosyalarını hazırla:
   - `docs/yol_haritasi.md` → "Yol Haritası" bölümündeki fazları, her faz için yapılacaklar checklist'i (`- [ ]`) ile detaylandır.
   - `docs/gorev_dagilimi.md` → "Görev Dağılımı" bölümünü tablo halinde, her görev için durum sütunu (Başlamadı / Devam / Bitti) ekleyerek yaz.
   - `docs/veri_seti.md` → Kullanılacak veri setlerinin adı, ne içerdiği, neden seçildiği, nereden indirileceği (resmi kaynak araştırılıp link eklenmeli) ve lisans/kullanım koşulları.
   - `docs/metrikler.md` → IoU, Dice/F1, MAE ve çıkarım süresi metriklerinin tanımı, formülü (LaTeX) ve neyi ölçtüğünün kısa açıklaması.
   - `docs/rapor_taslagi.md` → Word raporunun bölüm başlıkları ve her başlık altında yazılacak içeriğin madde madde açıklaması ("Rapor İskeleti" bölümüne göre).
   - `docs/sunum_taslagi.md` → Sunum slaytlarının başlık listesi; içinde **DeepLabV3+ artı/eksi slaytı** mutlaka yer alsın (bkz. "Neden DeepLabV3+ Kullanmadık?").
5. `results/` altında `ornek_ciktilar/`, `grafikler/`, `tablolar/` alt klasörlerini oluştur.
6. Yerel git reposu yoksa `git init` yap ve tüm hazırlıkları **tek bir commit** ile kaydet: `chore: proje iskeleti ve dokümantasyon hazırlığı`.
7. İş bitince yapılan her şeyin kısa bir özetini ve oluşturulan dosyaların listesini ver.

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
// Şimdilik Veri Seti'ni atlamanı istiyorum daha sonra bakabiliriz buraya . 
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
- **Gradio** — web arayüzü (demo)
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
├── src/                  # Kaynak kodlar (geliştirme aşamasında eklenecek)
│                         #   grabcut.py, unet.py, postprocess.py, metrics.py, dataset.py
├── notebooks/            # Colab eğitim ve deney defterleri
├── models/               # Eğitilmiş model ağırlıkları (git'e eklenmez — demo bilgisayarına elle kopyalanır)
├── results/
│   ├── ornek_ciktilar/   # Önce / sonra görselleri (canlı demo için yedek görseller de burada)
│   ├── grafikler/        # Loss, IoU grafikleri
│   └── tablolar/         # Metrik karşılaştırma tabloları
├── docs/                 # Plan, görev dağılımı, veri seti, metrik, rapor ve sunum taslakları
└── app/                  # Gradio arayüzü (geliştirme aşamasında eklenecek)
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
| **Faz 5 — Arayüz** | Gradio: fotoğraf yükle → yöntem seç → şeffaf/beyaz arka planlı indir; yöntemleri yan yana gösteren karşılaştırma sekmesi | 2–3 gün |
| **Faz 6 — Deneyler** | Tüm yöntemlerin karşılaştırılması, hata analizi | 3–4 gün |
| **Faz 7 — Rapor & Sunum** | Word raporu, sunum slaytları, README'nin son hali | 1 hafta |

> 💡 **Kural:** GrabCut ve metrik kodları **ilk haftada** bitirilmeli. Derin öğrenme kısmı genelde beklenenden uzun sürer.

---

## 👥 Görev Dağılımı

| Görev | Sorumlu |
|---|---|
| GrabCut uygulaması | Kişi A |
| Son işlem (post-processing) | Kişi A |
| Gradio arayüzü | Kişi A |
| Veri seti hazırlığı ve etiketleme | Kişi B |
| U-Net eğitimi ve deneyleri | Kişi B |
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

> Bu bölüm geliştirme tamamlandığında doldurulacaktır.

```bash
git clone <repo-url>
cd background-removal
pip install -r requirements.txt
```

---

## 📊 Sonuçlar

> Bu bölüm deneyler tamamlandığında doldurulacaktır (metrik tablosu + önce/sonra görselleri).

---

## 📚 Kaynaklar

- Rother, C., Kolmogorov, V., & Blake, A. (2004). *"GrabCut": Interactive Foreground Extraction using Iterated Graph Cuts.* ACM SIGGRAPH.
- Ronneberger, O., Fischer, P., & Brox, T. (2015). *U-Net: Convolutional Networks for Biomedical Image Segmentation.* MICCAI.
- Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). *Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation (DeepLabV3+).* ECCV.
- Wang, L., et al. (2017). *Learning to Detect Salient Objects with Image-Level Supervision (DUTS).* CVPR.
