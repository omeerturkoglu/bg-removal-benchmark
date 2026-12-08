# 📝 Rapor Taslağı (Word)

**Başlık:** E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı
**Ders:** Görüntü İşleme — Tekirdağ Namık Kemal Üniversitesi, Bilgisayar Mühendisliği 4. Sınıf
**Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)

---

## Özet (Abstract)

- Problemin tek cümlelik tanımı
- Kullanılan yöntemler (GrabCut, U-Net, son işlem)
- Kullanılan veri setleri
- Elde edilen temel sonuçlar (en iyi IoU / Dice / MAE ve çıkarım süresi)

## 1. Giriş

- E-ticarette beyaz / şeffaf arka planlı ürün fotoğraflarının neden standart olduğu
- Manuel (Photoshop vb.) arka plan kaldırmanın maliyeti ve zaman kaybı
- Problemin teknik karşılığı: ikili (binary) segmentasyon, maske ve alfa kanalı kavramları
- Projenin amacı ve katkıları
- Raporun geri kalanının organizasyonu

## 2. Literatür Taraması

- **GrabCut:** Etkileşimli ön plan çıkarımı, GMM ile renk modelleme, Graph Cut ile sınır bulma (Rother vd., 2004)
- **U-Net:** Encoder–decoder mimarisi, skip connection'lar, segmentasyondaki yeri (Ronneberger vd., 2015)
- **DeepLabV3+:** Atrous (dilated) convolution, ASPP modülü, encoder–decoder yapısı (Chen vd., 2018)
- **DeepLabV3+ neden tercih edilmedi:** Hazır modellerin COCO/VOC sınıflarına bağlı olması, semantik vs. sınıftan bağımsız ön plan ayrımı, daha yüksek hesaplama maliyeti
- **Salient object detection** kavramı ve U²-Net / `rembg` gibi hazır çözümler
- Literatürdeki yaklaşımların karşılaştırmalı kısa tablosu

## 3. Veri Seti ve Ön İşleme

- DUTS (DUTS-TR / DUTS-TE): içerik, boyut, neden seçildiği (Wang vd., 2017)
- Kendi e-ticaret test setimiz: ürün kategorileri, görüntü sayısı, toplama kaynağı
- Etiketleme süreci (CVAT / Label Studio), etiketleme kuralları
- Ön işleme adımları: yeniden boyutlandırma, normalizasyon, maske ikilileştirme
- Eğitim / doğrulama / test ayrımı
- Veri artırma (albumentations): kullanılan dönüşümler ve gerekçeleri

## 4. Yöntem ve Uygulama

- Genel sistem akışı (girdi → segmentasyon → son işlem → alfa birleştirme → çıktı) diyagramı
- **GrabCut:** dikdörtgen seçimi, iterasyon sayısı, maskenin elde edilmesi
- **U-Net:** encoder seçimi (ResNet34, ImageNet ağırlıkları), transfer learning stratejisi
- Kayıp fonksiyonu, optimizer, öğrenme oranı, batch size, epoch sayısı, görüntü boyutu (hiperparametre tablosu)
- Eğitim ortamı (Google Colab, GPU modeli, eğitim süresi)
- Şeffaf PNG ve beyaz / düz renk arka planlı çıktının üretilmesi
- Gradio arayüzünün kısa tanıtımı ve ekran görüntüsü

## 5. Son İşlem

- Model maskelerindeki tipik kusurlar (tırtıklı kenar, küçük delikler, kopuk parçalar)
- Morfolojik açma / kapama: çekirdek boyutu ve etkisi
- En büyük bağlı bileşeni koruma
- Gaussian blur / guided filter ile kenar yumuşatma
- Son işlem öncesi / sonrası metrik karşılaştırması ve görsel örnekler

## 6. Deneyler ve Sonuçlar

- Deney düzeneği: test setleri, metrikler (bkz. `docs/metrikler.md`), donanım
- Eğitim grafikleri: loss ve IoU eğrileri (eğitim / doğrulama)
- Metrik tablosu: GrabCut vs. U-Net vs. son işlemli varyantlar (vs. opsiyonel `rembg`)
- DUTS-TE ve kendi e-ticaret test setimiz için ayrı sonuçlar
- Çıkarım süresi karşılaştırması (CPU / GPU)
- Önce / sonra görsel karşılaştırmaları
- Sonuçların yorumlanması

## 7. Hata Analizi

- Hangi ürün tiplerinde hangi yöntem başarısız oldu
- Şeffaf ürünler (cam şişe, parfüm vb.)
- İnce detaylar (askılar, kablolar, saat kordonları)
- Arka planla benzer renkli ürünler (GrabCut'ın zayıf yanı)
- Gölge ve yansımaların ürün olarak algılanması
- Başarısız örneklerin görselleri ve olası nedenleri

## 8. Sınırlılıklar

- Saç / tüy gibi çok ince detaylar
- Yansıtıcı ve şeffaf yüzeyler
- Birden fazla ürün içeren fotoğraflar
- Test setinin boyutu ve çeşitliliği
- GrabCut'ın kullanıcı etkileşimine ihtiyacı
- Donanım ve eğitim süresi kısıtları

## 9. Sonuç ve Gelecek Çalışmalar

- Elde edilen sonuçların özeti ve en iyi yöntem
- Projenin e-ticaret senaryosu açısından pratik değeri
- Gelecek çalışmalar: alpha matting ile ince detay iyileştirme, daha büyük ürün veri seti, model hafifletme (ONNX, quantization), toplu işlem desteği

## 10. Kaynakça

- Rother, C., Kolmogorov, V., & Blake, A. (2004). *"GrabCut": Interactive Foreground Extraction using Iterated Graph Cuts.* ACM SIGGRAPH.
- Ronneberger, O., Fischer, P., & Brox, T. (2015). *U-Net: Convolutional Networks for Biomedical Image Segmentation.* MICCAI.
- Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). *Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation (DeepLabV3+).* ECCV.
- Wang, L., et al. (2017). *Learning to Detect Salient Objects with Image-Level Supervision (DUTS).* CVPR.
- Kullanılan kütüphaneler (OpenCV, PyTorch, segmentation-models-pytorch, albumentations, Gradio) ve diğer kaynaklar
