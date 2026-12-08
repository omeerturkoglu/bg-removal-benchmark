# 📏 Değerlendirme Metrikleri

Tüm yöntemler (GrabCut, U-Net, son işlemli varyantlar ve opsiyonel `rembg`) **aynı test görüntüleri** ve **aynı metrik fonksiyonlarıyla** değerlendirilecektir.

**Gösterim:**

- $P$: tahmin edilen maskede ön plan (ürün) olarak işaretlenen pikseller kümesi
- $G$: gerçek (ground truth) maskede ön plan olan pikseller kümesi
- $TP$, $FP$, $FN$: doğru pozitif, yanlış pozitif, yanlış negatif piksel sayıları
- $\hat{y}_i \in [0, 1]$: $i$. pikselin tahmin değeri, $y_i \in \{0, 1\}$: gerçek değeri
- $N = H \times W$: görüntüdeki toplam piksel sayısı

> IoU ve Dice ikili (binary) maske üzerinde hesaplanır; tahmin maskesi bir eşik değeriyle (ör. $0.5$) ikilileştirilir. MAE ise eşiklenmemiş (sürekli) maske üzerinde de hesaplanabilir. Tüm metrikler görüntü başına hesaplanıp test seti üzerinde ortalaması alınır.

---

## 1. IoU (Intersection over Union / Jaccard İndeksi)

$$
\mathrm{IoU} = \frac{|P \cap G|}{|P \cup G|} = \frac{TP}{TP + FP + FN}
$$

**Ne ölçer?** Tahmin edilen maske ile gerçek maskenin örtüşme oranını. $0$ (hiç örtüşme yok) ile $1$ (birebir aynı) arasında değer alır. Hem fazla seçilen (arka planın ürün sanılması) hem de eksik seçilen (ürünün kesilmesi) pikselleri cezalandırır. **Yüksek olması iyidir.**

## 2. Dice Katsayısı / F1 Skoru

$$
\mathrm{Dice} = \frac{2\,|P \cap G|}{|P| + |G|} = \frac{2\,TP}{2\,TP + FP + FN}
$$

Piksel bazında Precision ve Recall cinsinden:

$$
\mathrm{Precision} = \frac{TP}{TP + FP}, \qquad
\mathrm{Recall} = \frac{TP}{TP + FN}, \qquad
F_1 = \frac{2 \cdot \mathrm{Precision} \cdot \mathrm{Recall}}{\mathrm{Precision} + \mathrm{Recall}}
$$

İkili maskelerde $F_1 = \mathrm{Dice}$ olur. IoU ile arasında $\mathrm{Dice} = \dfrac{2\,\mathrm{IoU}}{1 + \mathrm{IoU}}$ ilişkisi vardır.

**Ne ölçer?** Örtüşmenin alternatif bir ölçüsüdür. Kesişimi iki kez saydığı için IoU'ya göre daha "yumuşak"tır ve küçük nesnelerde daha dengeli sonuç verir. $0$–$1$ arasında değer alır. **Yüksek olması iyidir.**

## 3. MAE (Mean Absolute Error)

$$
\mathrm{MAE} = \frac{1}{N} \sum_{i=1}^{N} \left| \hat{y}_i - y_i \right|
$$

**Ne ölçer?** Tahmin maskesi ile gerçek maske arasındaki piksel bazında ortalama mutlak hatayı. Salient object detection literatüründe (DUTS vb.) standart metriktir. Sürekli (olasılık) maskelerle de kullanılabildiği için kenar yumuşatmanın etkisini de yansıtır. $0$–$1$ arasında değer alır. **Düşük olması iyidir.**

## 4. Çıkarım Süresi (Inference Time)

$$
\bar{t} = \frac{1}{M} \sum_{j=1}^{M} t_j \quad [\mathrm{ms/görüntü}]
$$

Burada $M$ test görüntüsü sayısı, $t_j$ ise $j$. görüntünün girdiden son maskeye kadar işlenme süresidir. İsteğe bağlı olarak saniyedeki görüntü sayısı $\mathrm{FPS} = 1000 / \bar{t}$ şeklinde raporlanabilir.

**Ne ölçer?** Görüntü başına işlem süresini. E-ticarette binlerce ürünün toplu işlenmesi gerektiğinden kritik bir pratik ölçüttür. **Düşük olması iyidir.**

**Ölçüm kuralları:**

- Ölçümler aynı donanımda yapılmalı; donanım (CPU/GPU modeli) raporda belirtilmeli.
- GPU ölçümlerinden önce birkaç "ısınma" (warm-up) çalıştırması yapılmalı ve süre ölçümünden önce GPU senkronize edilmeli.
- Son işlemin süresi ayrıca ve toplam süreye dahil olarak raporlanmalı.
- GrabCut için kullanıcı etkileşim süresi değil, yalnızca algoritmanın çalışma süresi ölçülmeli.

---

## Özet

| Metrik | Aralık | İyi Yönü | Ne Ölçer? |
|---|---|---|---|
| IoU | $[0, 1]$ | ↑ | Maske örtüşme oranı |
| Dice / F1 | $[0, 1]$ | ↑ | Örtüşme; küçük nesnelerde daha dengeli |
| MAE | $[0, 1]$ | ↓ | Piksel bazında ortalama hata |
| Çıkarım Süresi | ms | ↓ | Görüntü başına işlem süresi |
