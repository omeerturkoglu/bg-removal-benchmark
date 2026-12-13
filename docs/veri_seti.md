# 🗂️ Veri Seti

Projede iki veri kaynağı kullanılacaktır:

| Veri Seti | Kullanım Amacı | Görüntü Sayısı |
|---|---|---|
| **DUTS** (DUTS-TR / DUTS-TE) | U-Net eğitimi (TR) ve testi (TE) | 10.553 eğitim + 5.019 test |
| **Kendi E-Ticaret Test Setimiz** | Gerçek senaryoda değerlendirme | 50–100 |

> 📥 **Neyin nereye indirileceğinin kısa listesi:** kök dizindeki [`data_requirements.txt`](../data_requirements.txt) dosyası.

> ⚠️ Veri setleri boyutları nedeniyle **repoya eklenmez**. `data/raw/` ve `data/processed/` klasörleri `.gitignore` ile hariç tutulmuştur. Aşağıdaki talimatlarla her ekip üyesi kendi ortamına (yerel veya Colab) indirmelidir.

---

## 1. DUTS

### Ne İçeriyor?

- **Salient Object Detection** (belirgin / öne çıkan nesne tespiti) veri setidir. Her görüntüde göze çarpan bir (veya birkaç) nesne ve bu nesnenin **piksel düzeyinde elle çizilmiş ikili maskesi** bulunur.
- **DUTS-TR:** 10.553 eğitim görüntüsü. Görüntüler ImageNet DET eğitim/doğrulama setlerinden alınmıştır.
- **DUTS-TE:** 5.019 test görüntüsü. Görüntüler ImageNet DET test seti ve SUN veri setinden alınmıştır.
- Maskeler ikili formattadır: nesne = beyaz (255), arka plan = siyah (0).
- Salient object detection literatüründe en yaygın eğitim setidir. Sonuçlarımız literatürle karşılaştırılabilir olur.

### Neden Seçildi?

- **Sınıftan bağımsızdır:** Maskeler "bu nesne ne?" sorusuna değil, **"öndeki nesne hangisi?"** sorusuna göre çizilmiştir. Bu, arka plan kaldırma problemiyle birebir örtüşür. COCO / Pascal VOC gibi sınıf tabanlı veri setlerinde ayakkabı, çanta, kozmetik gibi e-ticaret ürünleri bulunmaz (bkz. README → "Neden DeepLabV3+ Kullanmadık?").
- **Yeterli büyüklüktedir:** ~10 bin eğitim görüntüsü, önceden eğitilmiş encoder (ResNet34) ile transfer learning için yeterlidir.
- **Hazır train/test ayrımı** vardır. Ayrıca bölme yapmaya gerek kalmaz, sadece DUTS-TR içinden bir doğrulama (validation) kısmı ayrılır.
- **Maskeler yüksek kalitelidir:** Nesne çevresine hassas, elle çizilmiş maskeler.

### Nereden İndirilir?

- **Resmi sayfa:** <http://saliencydetection.net/duts/>
- **DUTS-TR** (görüntüler + maskeler): <http://saliencydetection.net/duts/download/DUTS-TR.zip>
- **DUTS-TE** (görüntüler + maskeler): <http://saliencydetection.net/duts/download/DUTS-TE.zip>
- **Makale kodu:** <https://github.com/scott89/WSS>

Her zip dosyası hem görüntüleri hem maskeleri içerir. Maske klasörleri resmi sayfada `DUTS-TR/DUTS-TR-Mask` ve `DUTS-TE/DUTS-TE-MASK` olarak geçer. Zip açıldıktan sonra klasör adları kontrol edilmelidir.

> ⚠️ **Resmi sayfadaki düzeltme notu (2018-01-22):** Orijinal dosyalarda bazı hatalar bulunduğu ve veri setinin yeniden indirilmesi gerektiği belirtilmiştir. Sayfada ayrıca bazı maske dosyalarının silinmesi ve DUTS-TR-Mask içindeki üç `.jpg` maskenin `.png`'ye dönüştürülmesi gibi manuel düzeltmeler listelenmiştir. İndirme sonrasında bu liste resmi sayfadan kontrol edilip uygulanmalı, ayrıca **her görüntünün bir maskesi olduğu** doğrulanmalıdır.

### Yerleştirme

İndirilen zip dosyaları şu yapıya açılmalıdır:

```
data/
├── raw/
│   ├── DUTS-TR/
│   │   ├── DUTS-TR-Image/
│   │   └── DUTS-TR-Mask/
│   └── DUTS-TE/
│       ├── DUTS-TE-Image/
│       └── DUTS-TE-Mask/
└── processed/        # Yeniden boyutlandırılmış / ikilileştirilmiş kopyalar
```

### Lisans / Kullanım Koşulları

- Resmi sayfada **açık bir lisans (CC, MIT vb.) belirtilmemiştir.** Anotasyonlar için şu ifade yer alır: *"All rights reserved by the original authors of DUTS Image Dataset."*
- Görüntülerin kendisi ImageNet ve SUN veri setlerinden alınmıştır. Bu görüntüler kendi kullanım koşullarına tabidir (ImageNet: yalnızca araştırma / eğitim amaçlı, ticari olmayan kullanım).
- **Sonuç:** Ders projesi gibi akademik ve ticari olmayan kullanım için uygundur. **Veri seti repoda yeniden dağıtılmamalıdır.** Ticari bir üründe kullanılmadan önce hak sahipleriyle görüşülmesi gerekir.
- Resmi sayfa, veri setini kullananlardan makaleye atıf yapmalarını istemektedir:

```bibtex
@inproceedings{wang2017,
  title     = {Learning to Detect Salient Objects with Image-level Supervision},
  author    = {Wang, Lijun and Lu, Huchuan and Wang, Yifan and Feng, Mengyang and
               Wang, Dong and Yin, Baocai and Ruan, Xiang},
  booktitle = {CVPR},
  year      = {2017}
}
```

---

## 2. Kendi E-Ticaret Test Setimiz

### Ne İçeriyor?

- **50–100 adet** gerçek ürün fotoğrafı ve ekip tarafından çizilmiş ikili maskeleri.
- Ürün kategorileri (her kategoriden dengeli sayıda):
  - Ayakkabı
  - Çanta
  - Saat / takı (ince detay testi)
  - Kozmetik / parfüm (şeffaf ve yansıtıcı yüzey testi)
  - Elektronik (telefon, kulaklık, kablo vb.)
  - Giyim
- Zorluk çeşitliliği bilinçli olarak sağlanmalıdır: düz arka plan, dokulu / karmaşık arka plan, ürünle **benzer renkli** arka plan, gölgeli çekimler, şeffaf ürünler.

### Neden Gerekli?

- DUTS genel amaçlı bir veri setidir. Modelin **gerçek e-ticaret ürünlerinde** nasıl çalıştığını ölçmek için bu alana özgü bir test seti gerekir.
- Hata analizi bölümü (şeffaf ürünler, ince detaylar, benzer renkler) bu set üzerinden yapılacaktır.
- Bu set **yalnızca test** için kullanılır, eğitimde kullanılmaz.

### Nasıl Toplanacak?

- **Kullanılan yöntem:** [Openverse](https://openverse.org) üzerinden yalnızca ticari kullanım ve değiştirmeye izin veren CC lisanslı görseller (CC0, PDM, CC BY, CC BY-SA). `scripts/fetch_candidates.py` adayları indirir, `scripts/contact_sheet.py` eleme ızgarası üretir, `scripts/select_final.py` seçilen 60 görseli (6 kategori × 10, kolay/orta/zor notlu) `images/` altına taşır ve `kaynaklar.csv`'yi yazar. Görseller public repoya konmaz, Drive ile paylaşılır.
- **Alternatif:** Ekip üyelerinin kendi çektiği fotoğraflar.
- **Alternatif:** Ticari kullanıma ve değiştirmeye izin veren ücretsiz stok fotoğraf siteleri (lisans koşulları her görsel için ayrıca kontrol edilmeli).
- ❗ E-ticaret sitelerinden izinsiz görsel toplanmamalıdır (telif hakkı ve site kullanım koşulları).
- Her görselin kaynağı ve lisansı `data/ecommerce_test/kaynaklar.csv` gibi bir dosyada kayıt altına alınmalıdır.

### Etiketleme

- **Araçlar:** [CVAT](https://www.cvat.ai/) veya [Label Studio](https://labelstud.io/) (ikisi de ücretsiz, poligon / fırça ile maske çizimine uygun).
- **Etiketleme kuralları:**
  - Maske yalnızca **ürünü** kapsar. Gölge ve yansımalar arka plan kabul edilir.
  - Ürünün parçası olan askı, kordon, kablo gibi ince detaylar maskeye dahil edilir.
  - Maskeler görüntüyle **aynı ad ve çözünürlükte**, ikili PNG (ürün = 255, arka plan = 0) olarak dışa aktarılır.
- Tutarlılık için ilk 10 görüntü iki kişi tarafından birlikte etiketlenmeli, kurallar netleştirildikten sonra iş bölünmelidir.

### Yerleştirme

```
data/ecommerce_test/
├── images/     # Ürün fotoğrafları (ör. ayakkabi_01.jpg)
└── masks/      # Aynı adlı ikili maskeler (ör. ayakkabi_01.png)
```

> Kendi test setimiz küçük olduğu için repoya eklenebilir. Ancak görsellerin lisansı repoda paylaşıma izin vermiyorsa sadece kaynak listesi paylaşılmalıdır.

---

## Kontrol Listesi

- [x] DUTS-TR ve DUTS-TE resmi sayfadan indirildi ve `data/raw/` altına açıldı
- [x] Resmi sayfadaki düzeltme listesi uygulandı, görüntü–maske eşleşmesi doğrulandı
- [x] DUTS-TR içinden doğrulama (validation) kısmı ayrıldı
- [x] E-ticaret ürün fotoğrafları toplandı ve kaynakları kayıt altına alındı (60 görsel, Openverse, `kaynaklar.csv`)
- [ ] Ürün fotoğrafları etiketlendi, maskeler `data/ecommerce_test/masks/` altına kaydedildi
