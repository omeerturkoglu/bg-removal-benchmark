# 🎤 Sunum Taslağı

**Konu:** E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı
**Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)

---

## Slayt Listesi

1. **Kapak** — Proje adı, ders, üniversite, ekip üyeleri
2. **Problem** — E-ticarette beyaz / şeffaf arka plan ihtiyacı, manuel işlemin maliyeti
3. **Problemin Teknik Karşılığı** — İkili segmentasyon, maske ve alfa kanalı; örnek girdi / maske / çıktı
4. **Sistem Akışı** — Girdi → Segmentasyon → Son İşlem → Alfa Birleştirme → Şeffaf PNG diyagramı
5. **Yöntem 1: GrabCut** — GMM + Graph Cut, dikdörtgen etkileşimi, baseline rolü, zayıf yanları
6. **Yöntem 2: U-Net** — Encoder–decoder, skip connection, ResNet34 encoder ile transfer learning
7. **Neden DeepLabV3+ Kullanmadık?** — Artılar / eksiler tablosu:
   - ➕ Atrous convolution ile çok ölçekli bağlam
   - ➕ ASPP ile farklı boyuttaki nesneleri ayırma
   - ➕ Hazır önceden eğitilmiş ağırlıklar
   - ➕ Literatürde güçlü referans
   - ➖ Hazır modeller COCO / VOC sınıflarına bağlı; e-ticaret ürünleri bu sınıflarda yok
   - ➖ Semantik segmentasyon ("bu ne?") yerine sınıftan bağımsız ön plan ("öndeki nesne hangisi?") gerekiyor
   - ➖ Daha ağır model, fine-tune için daha fazla GPU ve süre
   - ➖ Ürünler için U-Net'e göre belirgin avantaj sağlamadan daha fazla karmaşıklık
8. **Veri Seti** — DUTS ve kendi e-ticaret test setimiz, etiketleme süreci
9. **Eğitim Detayları** — Hiperparametreler, veri artırma, eğitim ortamı (Colab GPU)
10. **Eğitim Grafikleri** — Loss ve IoU eğrileri
11. **Son İşlem** — Morfoloji, en büyük bağlı bileşen, kenar yumuşatma; önce / sonra örneği
12. **Değerlendirme Metrikleri** — IoU, Dice/F1, MAE, çıkarım süresi
13. **Sonuçlar: Metrik Tablosu** — GrabCut vs. U-Net vs. son işlemli varyantlar (vs. opsiyonel `rembg`)
14. **Sonuçlar: Görsel Karşılaştırma** — Aynı ürünler üzerinde yöntemlerin çıktıları
15. **Hata Analizi** — Şeffaf ürünler, ince detaylar, benzer renkli arka planlar
16. **Canlı Demo** — Gradio arayüzü:
    - **Sekme 1 (Tek Yöntem):** fotoğraf yükle → yöntem seç → şeffaf / beyaz arka planlı indir
    - **Sekme 2 (Karşılaştırma):** aynı fotoğrafta GrabCut | U-Net | U-Net + son işlem | (opsiyonel) `rembg` çıktıları yan yana, her birinin süresi ve (test setinden seçilen görüntülerde) IoU / Dice / MAE değerleri
    - Hazır örneklerden zor durumlar gösterilir: şeffaf şişe, ürünle benzer renkli arka plan, gölgeli çekim
    - **Yedek plan:** Canlı demo çalışmazsa `results/ornek_ciktilar/` içindeki hazır karşılaştırma görselleri gösterilir
17. **Sınırlılıklar ve Gelecek Çalışmalar**
18. **Sonuç** — Özet ve temel çıkarımlar
19. **Kaynaklar**
20. **Teşekkürler / Sorular**
