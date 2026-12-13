# 🧾 backup.md — Projeyi Sıfırdan Aynı Hale Getirme Rehberi

> **Bu dosya kimin için?** Projeyi sıfırdan yeniden kuracak bir insan veya **AI agent** için.
> Bu dosyayı baştan sona okuyan biri; hangi dosyanın **neden** var olduğunu, hangi kararın **neden** alındığını ve projenin **birebir aynı** halinin nasıl üretileceğini öğrenir.
>
> **Son güncelleme:** 2026-12-13
> **Proje:** E-Ticaret Ürünleri için Arka Plan Kaldırma Aracı (Görüntü İşleme dersi, TNKÜ Bilgisayar Mühendisliği 4. sınıf)
> **Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)

---

## 0. Agent İçin Hızlı Talimat (TL;DR)

1. Önce **Bölüm 1 (Kurallar ve Yasaklar)** kısmını oku ve uy.
2. **Bölüm 4 (Hedef Son Durum)** içindeki klasör ağacını oluştur.
3. **Ek A** içindeki her dosyayı, gösterilen yola **birebir aynı içerikle** yaz. Kod bloğunu çevreleyen `~~~~~` satırları dosyaya dahil değildir.
4. **Bölüm 4.2** listesindeki boş `.gitkeep` dosyalarını oluştur.
5. **Bölüm 5 (Doğrulama)** içindeki kontrolleri yap.
6. Git adımları için **Bölüm 6**'ya bak. **Asla push yapma.**

> ⚠️ README'nin ilk halinde bir "AGENT İÇİN HAZIRLIK TALİMATLARI" bölümü vardı; o talimatlar uygulandı ve bölüm Adım 7'de README'den silindi. Ek A'daki README güncel (silinmiş) haldir. Bu dosyadaki (backup.md) adımlar önceliklidir.

---

## 1. Kurallar ve Yasaklar

Bu kurallar README'den ve ekibin sohbet sırasında verdiği talimatlardan gelir.

| ❌ Yasak | Neden |
|---|---|
| Ekip açıkça istemedikçe kaynak kod yazılmaz (`.py`, `.ipynb`) | Hazırlık aşaması (Adım 1–7) sadece iskelet ve dokümantasyondu. Adım 8'de ekip GrabCut modülünün yazılmasını açıkça istedi; diğer modüller (U-Net, metrikler, arayüz) için ayrıca istenmesi gerekir. |
| Model, veri seti veya görsel **indirilmez**; eğitim başlatılmaz | Veri büyük, lisansı kısıtlı ve indirme işini ekip kendisi yapacak. Sadece **nereden/nasıl** indirileceği yazılır. |
| `pip install` veya başka paket kurulumu yapılmaz | Ortam kurulumu ekibin kendi makinesinde / Colab'da yapılacak. |
| GitHub'a **ekip açıkça istemedikçe push yapılmaz** | README'ye göre push'u ekip yapar. Adım 6'da ekip açıkça istediği için repo oluşturulup push yapıldı. |
| Kişisel e-posta, token, şifre public repoya girmez | Repo public; commit e-postası noreply olmalı. |

| ✅ İzinli | Not |
|---|---|
| Klasör oluşturma, `.gitkeep` koyma | |
| Markdown / txt dokümanları yazma | |
| `requirements.txt`, `.gitignore`, `data_requirements.txt` | Bunlar kod değil, yapılandırma / liste dosyasıdır. |
| Yerel `git init` ve commit | Sadece yerel. |
| Resmi kaynakları web'den **okuyup** link ekleme | İndirme değil, sadece doğrulama. |

---

## 2. Proje Özeti (Bağlam)

- **Problem:** E-ticaret ürün fotoğraflarından arka planı otomatik kaldırmak. Çıktı: şeffaf PNG (RGBA) veya beyaz / düz renk arka plan.
- **Teknik karşılığı:** İkili (binary) segmentasyon → maske → maske alfa kanalı olarak kullanılır.
- **Yöntemler:**
  - **GrabCut** (OpenCV, eğitimsiz, baseline)
  - **U-Net** (ana yöntem; ImageNet ön-eğitimli ResNet34 encoder ile transfer learning, segmentation-models-pytorch)
  - **Son işlem** (morfoloji, en büyük bağlı bileşen, kenar yumuşatma)
  - Opsiyonel referans: `rembg` (U²-Net)
- **DeepLabV3+ kullanılmadı.** Nedeni: hazır modeller COCO/VOC sınıflarına bağlı, e-ticaret ürünleri bu sınıflarda yok; sınıftan bağımsız "öndeki nesne" ayrımı gerekiyor; daha ağır. Sunumda ayrı slaytta anlatılacak.
- **Veri:** DUTS (eğitim + test) ve ekibin kendi hazırlayacağı e-ticaret test seti.
- **Metrikler:** IoU, Dice/F1, MAE, çıkarım süresi.
- **Arayüz:** Gradio. Hocaya modellerin çalıştığını ve çıktı farklarını göstermek için kullanılacak.

---

## 3. Karar Günlüğü (Ne Yapıldı, Neden Yapıldı)

Kronolojik sırayla. Her adımda **ne** yapıldığı ve **neden** öyle yapıldığı yazılıdır.

### Adım 1 — Proje iskeleti (README'deki agent talimatlarına göre)

| Ne yapıldı | Neden |
|---|---|
| Klasör yapısı **mevcut proje klasörünün kökünde** oluşturuldu (`background-removal/` adlı yeni bir alt klasör açılmadı). | README'deki şemada kök klasör adı `background-removal/` olarak geçiyor ama README zaten mevcut klasörde duruyordu. İç içe ikinci bir proje klasörü açmak karışıklık yaratırdı. Klasör adı, GitHub'a yüklenirken repo adı olarak verilebilir. |
| Her boş klasöre boş bir `.gitkeep` dosyası kondu. | Git boş klasörleri takip etmez. `.gitkeep` sayesinde klasör yapısı repoda görünür (README talimatı). |
| `.py` dosyaları (`grabcut.py`, `unet.py` vb.) **oluşturulmadı**. | Kod yazmak yasak. README'deki dosya adları sadece `src/` için ileride eklenecekleri gösteriyor. |
| `requirements.txt` hazırlandı, **versiyon sabitlenmedi**. | README "sadece paket adları, versiyon sabitlemeden" diyor. Colab'ın kendi PyTorch sürümüyle çakışmayı da önler. |
| `requirements.txt` içine Python, Google Colab **eklenmedi**. | Bunlar pip paketi değil; Python sürümü (3.10+) README'de belirtiliyor. |
| `.gitignore`'da `data/raw/*` + `!data/raw/.gitkeep` kalıbı kullanıldı (`data/raw/` yerine). | `data/raw/` şeklinde yazılsa klasörün tamamı (içindeki `.gitkeep` dahil) yok sayılır ve klasör repoda görünmez. `*` + `!` istisnası ile veri hariç tutulur ama klasör iskeleti korunur. Aynısı `data/processed/` için. |
| Ağırlık dosyaları (`*.pth`, `*.pt`, `*.onnx`, `*.ckpt`) hem `models/**/` altında hem genel olarak hariç tutuldu. | Ağırlıklar yüzlerce MB olabilir; GitHub dosya limitine takılır. Yanlışlıkla başka klasöre kaydedilse bile git'e girmesin diye. |
| `.gitignore`'a README'nin istediklerine ek olarak IDE, OS, log, Gradio (`.gradio/`, `flagged/`), `.env.*` eklendi. | Standart Python projesi temizliği; Gradio'nun ürettiği geçici klasörler repoyu kirletmesin. |
| `docs/` altında 5 doküman yazıldı: `yol_haritasi.md`, `gorev_dagilimi.md`, `metrikler.md`, `rapor_taslagi.md`, `sunum_taslagi.md`. | README'nin "YAPILACAKLAR" maddesi 4. |
| `docs/veri_seti.md` ilk adımda **yazılmadı**. | Kullanıcı README'ye "Şimdilik Veri Seti'ni atlamanı istiyorum" notu düşmüştü. (Adım 2'de yazıldı.) |
| `yol_haritasi.md`'de Faz 0'ın tamamlanan maddeleri `[x]` işaretlendi. | Gerçek durumu yansıtması için. |
| `gorev_dagilimi.md`'de "Kişi A / Kişi B" isimlerle eşleştirilmedi, "belirlenecek" bırakıldı. | README hangi kişinin kim olduğunu söylemiyor; tahmin etmek yanlış olurdu. |
| `metrikler.md`'de formüller LaTeX (`$...$`, `$$...$$`) ile yazıldı. | README talimatı; GitHub Markdown LaTeX'i render eder. |
| `sunum_taslagi.md`'ye "Neden DeepLabV3+ Kullanmadık?" artı/eksi slaytı (7. slayt) eklendi. | README bunu zorunlu tutuyor. |
| `git init` + tek commit: `chore: proje iskeleti ve dokümantasyon hazırlığı` (hash: `83ac52b`). | README maddesi 6. Push yapılmadı. |
| README'deki "AGENT İÇİN HAZIRLIK TALİMATLARI" bölümü **silinmedi**. | Bölüm "hazırlık bitince silinecek" diyor ama silme işi ekibe bırakıldı; yol haritası Faz 7'ye görev olarak eklendi. |

### Adım 2 — Veri seti dokümanı ve klasörleri

| Ne yapıldı | Neden |
|---|---|
| `docs/veri_seti.md` yazıldı. | Kullanıcı istedi ("veri setini indirme" şartıyla). |
| DUTS bilgileri **resmi sayfadan** (<http://saliencydetection.net/duts/>) doğrulandı: 10.553 eğitim / 5.019 test görüntüsü, zip linkleri, 2018-01-22 düzeltme notu, "All rights reserved" ifadesi, atıf talebi. | README "resmi kaynak araştırılıp link eklenmeli" diyor. Lisans bilgisi uydurulmamalı; resmi sayfada açık lisans **yok**, bu açıkça yazıldı. |
| Zip boyutları dokümana **yazılmadı**. | Resmi sayfada belirtilmiyor; doğrulanamayan bilgi eklenmedi. |
| `data/ecommerce_test/images/` ve `data/ecommerce_test/masks/` oluşturuldu (`.gitkeep` ile). | Kendi test setinin görüntü ve maskeleri aynı adla eşleşecek şekilde ayrı klasörlerde durur; bu yaygın segmentasyon veri düzenidir. |
| `data/raw/DUTS-TR/` ve `data/raw/DUTS-TE/` oluşturuldu (**`.gitkeep` yok**). | Zip'lerin nereye açılacağını göstermek için. `data/raw/*` git'te yok sayıldığı için bu klasörler sadece yerelde durur; `.gitkeep` koymanın anlamı yok. |
| E-ticaret görsellerinin e-ticaret sitelerinden izinsiz toplanmaması uyarısı eklendi. | Telif hakkı. Ekibin kendi çektiği fotoğraflar önerildi. |

### Adım 3 — `data_requirements.txt`

| Ne yapıldı | Neden |
|---|---|
| Kök dizine `data_requirements.txt` eklendi: indirilecek veriler, linkler, hedef klasörler, indirme komutları, kontrol listesi, kendi test seti için kategori/adet planı. | Kullanıcı "ne indirmem gerektiğini bilmiyorum, bunu requirements tarafına at" dedi. |
| Bu bilgiler `requirements.txt`'nin **içine konmadı**, ayrı dosya yapıldı. | `pip install -r requirements.txt` her satırı Python paketi sanar; URL veya açıklama satırları kurulumu bozar. Adı bilinçli olarak `requirements.txt`'ye benzetildi ki yanında görünsün. |
| İndirme komutları dosyada **yorum satırı** olarak verildi; ayrı bir indirme scripti yazılmadı. | Kod yazmak yasak; ayrıca indirmeyi ekip yapacak. |
| Kendi test seti planı: 6 kategori × 10 = **60 fotoğraf**; her kategoride 3 düz, 3 karmaşık, 2 benzer renkli, 2 gölgeli arka plan. | README 50–100 diyor. Dengeli kategori ve bilinçli zorluk dağılımı, hata analizini (rapor Bölüm 7) mümkün kılar. |
| ResNet34 ağırlıkları ve `rembg` modeli "otomatik iner" diye ayrıca belirtildi. | Kullanıcının bunları elle indirmeye çalışmaması için. |
| `docs/veri_seti.md` içine `data_requirements.txt`'ye link eklendi. | İki doküman birbirini göstersin. |

### Adım 4 — Arayüz (app) planı

Kullanıcının sorusu: "Hocaya modellerin başarılı çalıştığını ve çıktı farklarını göstermek için bir app yapacağız, yapı buna uygun mu?" Cevap: **Uygun**, ama plan genişletildi.

| Ne yapıldı | Neden |
|---|---|
| Klasör yapısı **değiştirilmedi**. | `app/` (arayüz), `src/` (modeller ve işlemler), `models/` (ağırlıklar), `data/ecommerce_test/` (maskeli test görüntüleri) zaten ihtiyacı karşılıyor. |
| Karar: `app/` model kodu içermez, `src/` modüllerini çağırır. | Kod tekrarı olmaz; demoda gösterilen sonuçlar ile rapordaki sonuçlar aynı koddan çıkar. |
| Faz 5'e **iki sekme** planlandı: Sekme 1 tek yöntem (son kullanıcı), Sekme 2 karşılaştırma (GrabCut, U-Net, U-Net + son işlem, opsiyonel `rembg` yan yana, süre ve IoU/Dice/MAE ile). | Hocaya "çıktı farklarını" göstermenin en net yolu yan yana karşılaştırma; maskesi olan test görüntülerinde sayısal metrik, "başarılı çalışıyor" iddiasını kanıtlar. |
| GrabCut için otomatik dikdörtgen modu (karşılaştırma sekmesinde varsayılan) + kullanıcının çizdiği dikdörtgen modu planlandı. | GrabCut dikdörtgen girdisi ister; yan yana karşılaştırmada her seferinde çizmek pratik değil. |
| 6–8 hazır demo örneği (`data/ecommerce_test/` içinden, zor durumlar dahil) planlandı. | Sunumda dosya aramakla zaman kaybedilmesin; zor örnekler yöntem farkını belirgin gösterir. |
| Ağırlık dosyasının demo bilgisayarına elle kopyalanması ve yoksa arayüzün uyarı vermesi planlandı. | `.pth` dosyaları `.gitignore` nedeniyle git ile gelmez; unutulursa demo çalışmaz. |
| Offline çalışma testi planlandı. | Sunum ortamında internet olmayabilir. |
| Canlı demo bozulursa diye yedek karşılaştırma görselleri (`results/ornek_ciktilar/`) Faz 7'ye eklendi. | Sunum günü riskini azaltmak. |
| Güncellenen dosyalar: `docs/yol_haritasi.md` (Faz 3, 5, 7), `docs/sunum_taslagi.md` (16. slayt), `README.md` (klasör yapısı açıklaması + Faz 5 satırı). | Plan dokümanlarına yansısın. |

### Adım 5 — Bu dosya (`backup.md`)

| Ne yapıldı | Neden |
|---|---|
| Kökte `backup.md` oluşturuldu; tüm kararlar, gerekçeler ve **tüm dosyaların birebir içeriği** (Ek A) eklendi. | Kullanıcı, başka bir agent'ın bu dosyayı okuyup projeyi sıfırdan aynı hale getirebilmesini istedi. Sadece açıklama yetmez; içerik birebir olmalı. |
| Ek A'da kod blokları `~~~~~` (5 tilde) ile çevrildi. | Gömülen dosyaların kendi içinde ` ``` ` blokları var; farklı çit karakteri iç içe blokların bozulmasını önler. |
| `README.md` klasör şemasına `backup.md` ve `data_requirements.txt` eklendi. | Yeni dosyalar şemada görünsün. |

### Adım 6 — Public GitHub reposu ve gizlilik kontrolü

| Ne yapıldı | Neden |
|---|---|
| Repo oluşturulmadan önce tüm dosyalar ve git geçmişi kişisel/gizli bilgi için tarandı (e-posta, token, şifre, yerel dosya yolları, öğrenci no). | Repo **public** olacak; yüklenen her şey herkese açık olur. |
| Ekip isimleri ve öğrenci numaraları dosyalarda **bırakıldı**. | Ekibin kararı (ders projesi, hoca görecek). Not: `.gitignore` dosya içindeki metni gizleyemez; bu bilgi ancak dosyadan silinerek gizlenebilir. |
| Git commit yazar e-postası, bu repo için GitHub **noreply** adresi yapıldı (`git config user.email` → `<id>+<kullanıcı>@users.noreply.github.com`, sadece bu repoda) ve ilk commit `git commit --amend --reset-author` ile yeniden yazıldı (yeni hash: `8117ab0`). | Kişisel e-posta commit geçmişinden herkese açık görünürdü. Henüz push yapılmadığı için geçmişi yeniden yazmak güvenliydi. |
| `.gitignore`'a eklendi: anahtar/kimlik dosyaları (`*.pem`, `*.key`, `credentials*.json`, `kaggle.json`, `hf_token*` vb.), `.claude/settings.local.json`, arşivler (`*.zip`, `*.tar.gz`, `*.7z`, `*.rar`), Colab `drive/` klasörü. | Colab/Kaggle/Hugging Face token dosyaları ve yerel ayarlar yanlışlıkla public olmasın. `data_requirements.txt`'deki komutlar DUTS zip'lerini proje köküne indirdiği için zip'ler hariç tutuldu. |
| Proje kökünde kalan geçici test dosyaları (`C:_Users_..._scratchpad_rt_*`) silindi. | `backup.md` doğrulaması sırasında hatalı bir komutun yan ürünüydü; repoya girmemeliydi. |
| GitHub'da `omeerturkoglu/bg-removal-benchmark` adıyla **public** repo oluşturuldu, `origin` olarak eklendi, commit edilip push yapıldı. | Ekip açıkça istedi; README'deki "push yapılmayacak" kuralını bu adım için ekip kaldırdı. |

### Adım 7 — Collaborator, roller ve README temizliği

| Ne yapıldı | Neden |
|---|---|
| İbrahim Emir Çınkır (GitHub: `vaard963`) repoya **write** yetkisiyle collaborator olarak davet edildi. | Ekip istedi. Write yetkisi dal açma, push ve PR için yeterli; repo silme / ayar değiştirme yetkisi vermez. GitHub "Contributors" listesine ilk commit'inden sonra otomatik girer. |
| Roller eşleştirildi: **Kişi A = İbrahim Emir Çınkır** (GrabCut, son işlem, Gradio arayüzü), **Kişi B = Ömer Türkoğlu** (veri seti, U-Net eğitimi). `docs/gorev_dagilimi.md` ve README'deki görev tablosu isimlerle güncellendi. | Ekip "GrabCut Emir'de, U-Net bende (Ömer)" dedi; README'deki rol grupları buna göre bütün olarak atandı. |
| README'den "AGENT İÇİN HAZIRLIK TALİMATLARI" bölümü ve "// Şimdilik Veri Seti'ni atlamanı istiyorum..." notu silindi. | Hazırlık bitti; bölüm "hazırlık bitince silinecek" diyordu, ekip onay verdi. Not da artık geçersizdi (veri seti dokümanı yazıldı). |
| `docs/yol_haritasi.md` Faz 0'da tamamlananlar işaretlendi. | Gerçek durumu yansıtması için. |

### Adım 8 — GrabCut modülü (`Emir` dalında)

Kullanıcı (İbrahim Emir) GrabCut kısmının yazılmasını istedi: "PNG veya JPEG alsın, arka planı silinmiş halini versin; gerekiyorsa önce ön işlem, sonra son işlem yapsın; tamamen modüler olsun ve nasıl bağlanacağı README'ye yazılsın." Karşılaştırma için bir web sitesi yapılacak ama site bu adımın kapsamında değil. Çalışma `Emir` dalında yapıldı, `main`'e birleştirilmedi.

| Ne yapıldı | Neden |
|---|---|
| **Kapsam kararı:** Proje artık yalnızca e-ticaret ürünleriyle sınırlı değil, **genel arka plan kaldırma**. README ve diğer dokümanlardaki "ürün" vurgusu bu adımda henüz değiştirilmedi. | Kullanıcının kararı. GrabCut sınıftan bağımsız çalıştığı için kod tarafında fark yok. |
| Kod dosyalara bölündü: `src/image_io.py`, `src/preprocess.py`, `src/postprocess.py`, `src/result.py`, `src/grabcut.py`, `src/__init__.py`. | Modülerlik: okuma/kompozisyon, son işlem ve sonuç tipi yöntemden bağımsızdır; U-Net de aynı dosyaları kullanabilir. Tek `grabcut.py` dosyası buna izin vermezdi. |
| Tüm yöntemler için ortak sonuç tipi `BackgroundRemovalResult` (`.rgba`, `.on_color()`, `.to_bytes()`, `.save()`, `.mask`, `.raw_mask`, `.timings_ms`). | Web sitesi hangi yöntemin çalıştığını bilmeden sonuçları yan yana gösterebilsin; metrikler ve "son işlem öncesi/sonrası" karşılaştırması aynı alanlardan yapılsın. |
| Girdi olarak yol, bayt, NumPy dizisi ve PIL.Image kabul edildi. NumPy için varsayılan kanal düzeni **RGB**; dışarı verilen her görüntü RGB/RGBA. | Web yüklemeleri bayt, Gradio NumPy RGB, OpenCV BGR verir. Tek giriş noktası kanal karışıklığını önler. |
| Dosyalar `np.fromfile` + `cv2.imdecode` ile okunur; alfa yoksa `IMREAD_COLOR` ile tekrar çözülür. | `cv2.imread` Windows'ta Türkçe karakterli yolları okuyamaz. `IMREAD_COLOR` EXIF yönünü uygular ve gri / 16-bit görüntüleri 8-bit BGR'ye çevirir. |
| **Ön işlem:** uzun kenar 640 px'e küçültme (`INTER_AREA`), bilateral filtre, girdi PNG'nin şeffaf alanlarını beyaza düzleştirip kesin arka plan yapma. | GrabCut büyük görüntülerde çok yavaş. Bilateral filtre kenarları koruyarak dokuyu azaltır, GMM daha temiz öğrenir. Şeffaf alanlar zaten arka plandır. |
| GrabCut `GC_INIT_WITH_MASK` ile çağrıldı (maske dikdörtgenden kuruluyor), otomatik dikdörtgen kenarlardan %5 pay, 5 iterasyon, `cv2.setRNGSeed(0)`. | Mask modu dikdörtgen + kullanıcı fırça ipuçlarını + şeffaf alanları tek yoldan birleştirir. Sabit tohum benchmark sonuçlarını tekrarlanabilir yapar. |
| **Son işlem:** açma → kapama (çekirdek kısa kenarla orantılı) → en büyük bileşenin %15'inden küçük parçaları atma → nesne alanının %1'inden küçük delikleri doldurma → doğrusal büyütme + eşik → Gaussian ile kenar yumuşatma. | Sadece en büyük bileşeni tutmak birden fazla nesneli görüntüleri bozardı. Büyük delikler (çanta sapı içi) gerçek arka plan olabilir. Guided filter `opencv-contrib` gerektirdiği için eklenmedi. |
| Komut satırı: `python -m src.grabcut girdi -o cikti [--bg] [--rect] [--save-mask] ...`, klasör girdisi destekli. | Toplu işlem ve hızlı deneme için. |
| README'ye "GrabCut Modülü — Kullanım ve Entegrasyon" bölümü eklendi (Python, komut satırı, girdi/çıktı sözleşmesi, FastAPI ve Gradio örnekleri, U-Net'in aynı yapıya bağlanması, ayarlar, sınırlılıklar). | Kullanıcı istedi; web sitesini yapacak kişi yalnızca bu bölümü okuyarak bağlayabilmeli. |
| Test: proje dışında (geçici klasörde) üretilen sentetik görüntülerle yol, bayt, NumPy RGB/BGR, PIL, gri, float, 16-bit, şeffaf PNG, EXIF yönlü JPEG, Türkçe karakterli yol, kullanıcı dikdörtgeni, fırça ipucu, hatalı girdiler ve komut satırı denendi; IoU ≈ 0,99, 640 px'te görüntü başına ~1 sn (CPU). Test görselleri ve test scripti repoya eklenmedi. | Repoda henüz gerçek veri yok; gerçek fotoğraf testi ekipte kaldı. |
| `docs/yol_haritasi.md` (Faz 1 ve 4) ve `docs/gorev_dagilimi.md` (Görev 1–2 → Devam) güncellendi. | Gerçek durumu yansıtması için. |

> ⚠️ **Gelecek için gizlilik notu:** `data/ecommerce_test/images/` içine kendi çektiğiniz fotoğraflar konacak ve bu klasör git'e dahil. Telefon fotoğraflarında **EXIF konum (GPS) bilgisi** olabilir; public repoya eklemeden önce EXIF verisi temizlenmeli. Lisansı paylaşıma izin vermeyen görseller de eklenmemeli.

---

## 4. Hedef Son Durum

### 4.1 Klasör ağacı

```
<proje kökü>/
├── README.md
├── backup.md                     ← bu dosya
├── requirements.txt
├── data_requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── .gitkeep
│   │   ├── DUTS-TR/              (boş, git'te görünmez)
│   │   └── DUTS-TE/              (boş, git'te görünmez)
│   ├── processed/
│   │   └── .gitkeep
│   └── ecommerce_test/
│       ├── .gitkeep
│       ├── images/
│       │   └── .gitkeep
│       └── masks/
│           └── .gitkeep
├── src/
│   ├── .gitkeep
│   ├── __init__.py               ← Adım 8 (kod; Ek A'da yok, git'te)
│   ├── image_io.py
│   ├── preprocess.py
│   ├── postprocess.py
│   ├── result.py
│   └── grabcut.py
├── notebooks/
│   └── .gitkeep
├── models/
│   └── .gitkeep
├── results/
│   ├── ornek_ciktilar/
│   │   └── .gitkeep
│   ├── grafikler/
│   │   └── .gitkeep
│   └── tablolar/
│       └── .gitkeep
├── docs/
│   ├── .gitkeep
│   ├── yol_haritasi.md
│   ├── gorev_dagilimi.md
│   ├── veri_seti.md
│   ├── metrikler.md
│   ├── rapor_taslagi.md
│   └── sunum_taslagi.md
└── app/
    └── .gitkeep
```

### 4.2 Boş `.gitkeep` dosyaları (içerikleri tamamen boş, 0 bayt)

```
data/raw/.gitkeep
data/processed/.gitkeep
data/ecommerce_test/.gitkeep
data/ecommerce_test/images/.gitkeep
data/ecommerce_test/masks/.gitkeep
src/.gitkeep
notebooks/.gitkeep
models/.gitkeep
results/ornek_ciktilar/.gitkeep
results/grafikler/.gitkeep
results/tablolar/.gitkeep
docs/.gitkeep
app/.gitkeep
```

### 4.3 İçerikli dosyalar (birebir içerikleri Ek A'da)

| Dosya | Amaç |
|---|---|
| `README.md` | Projenin ana tanıtımı (ekip tarafından yazıldı; agent klasör şemasını, Faz 5 satırını ve görev tablosundaki isimleri güncelledi, hazırlık talimatları bölümünü sildi) |
| `requirements.txt` | Python paketleri |
| `data_requirements.txt` | İndirilecek / hazırlanacak veriler |
| `.gitignore` | Git'e girmeyecek dosyalar |
| `docs/yol_haritasi.md` | Fazlar ve checklist'ler |
| `docs/gorev_dagilimi.md` | Görev / sorumlu / durum tablosu |
| `docs/veri_seti.md` | Veri setleri, kaynak, lisans |
| `docs/metrikler.md` | Metrik tanımları ve formüller |
| `docs/rapor_taslagi.md` | Word raporu iskeleti |
| `docs/sunum_taslagi.md` | Slayt listesi |

---

## 5. Doğrulama Kontrol Listesi

- [ ] Projedeki `.py` dosyaları yalnızca Bölüm 4.1'de listelenenler (`.ipynb` yok)
- [ ] `data/raw/` ve `data/processed/` içinde `.gitkeep` dışında git'e eklenen dosya yok (`git status` ile kontrol)
- [ ] Bölüm 4.2'deki 13 `.gitkeep` dosyasının hepsi var
- [ ] Ek A'daki her dosya birebir aynı (gerekirse `diff` ile karşılaştır)
- [ ] `pip install -r requirements.txt` satırları sadece paket adı içeriyor (yorum/URL yok)
- [ ] Hiçbir veri seti / model / görsel indirilmemiş
- [ ] `git log --format='%ae'` çıktısında kişisel e-posta yok (sadece noreply)
- [ ] Proje kökünde `C:_Users_...` gibi başıboş geçici dosya yok
- [ ] Ekip istemedikçe push yapılmamış

---

## 6. Git Durumu

- Yerel repo: `git init` yapıldı.
- Remote: `origin` → <https://github.com/omeerturkoglu/bg-removal-benchmark> (**public**), varsayılan dal `main`.
- Commit yazar e-postası: bu repoda GitHub noreply adresi (kişisel e-posta kullanılmaz).
- Commit 1: `chore: proje iskeleti ve dokümantasyon hazırlığı` → Adım 1'in tamamı.
- Commit 2: `docs: veri seti, veri gereksinimleri, arayüz planı ve backup.md` → Adım 2–6.
- Commit 3: `docs: rolleri isimlendir, README'den hazırlık talimatlarını kaldır` → Adım 7.
- Collaborator: `vaard963` (write).
- Dal `Emir`: Adım 8 (GrabCut modülü) bu dalda; ekip istemedikçe `main`'e birleştirilmez.
- **Sıfırdan kurulumda:** Önce `git config user.email` ile noreply adresini ayarla, sonra tüm dosyaları tek commit ile kaydet. Commit hash'leri doğal olarak farklı olacaktır.
- **Push'u sadece ekip açıkça isterse yap.** Uzak repo zaten varsa yeniden oluşturma.

---

## 7. Açık Kalan Konular (Ekibin Kararı Gerekenler)

- İbrahim'in collaborator davetini kabul etmesi.
- Her iki üyenin yerel ortam kurulumu (`venv` + `pip install -r requirements.txt`) ve Colab GPU kontrolü.
- Branch / commit / PR kurallarının belirlenmesi.
- Kod aşamasında AI asistanının rolü — GrabCut modülünü (Adım 8) ekibin isteğiyle AI yazdı; hocanın AI kullanım kuralına uygunluğu ekipçe kontrol edilmeli.
- Dokümanlardaki "e-ticaret ürünleri" kapsamının "genel arka plan kaldırma" olarak güncellenmesi (Adım 8 kapsam kararı).
- GrabCut'ın gerçek fotoğraflarla test edilmesi ve `results/ornek_ciktilar/` için ilk önce/sonra görselleri.
- Kendi test seti fotoğraflarının public repoya eklenmeden önce EXIF (konum) verisinin temizlenmesi.
- DUTS'un indirilmesi, kendi test setinin çekilmesi ve etiketlenmesi (`data_requirements.txt`).

---

## 8. Bu Dosyanın Bakımı

- Projede yapı, plan veya doküman değiştiğinde **bu dosya da güncellenmelidir**: Bölüm 3'e yeni bir "Adım" eklenir, Bölüm 4 ve Ek A güncellenir.
- Kod yazılmaya başlandıktan sonra kaynak kodlar git'te tutulacağı için Ek A'ya eklenmez; Bölüm 3'e sadece mimari kararlar ve gerekçeleri yazılır.

---

## Ek A — Dosyaların Birebir İçerikleri

> Her dosya `### <yol>` başlığı altında, `~~~~~` satırları arasındadır. `~~~~~` satırları dosyaya **dahil değildir**. İçerik başında/sonunda ekstra boşluk eklenmemelidir; her dosya tek bir satır sonu (`\n`) ile biter.

### `README.md`

~~~~~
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
| GrabCut uygulaması | İbrahim Emir Çınkır |
| Son işlem (post-processing) | İbrahim Emir Çınkır |
| Gradio arayüzü | İbrahim Emir Çınkır |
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

Karşılaştırma ekranının tek kodla çalışması için **her yöntem aynı şeyi döndürmelidir**: `BackgroundRemovalResult`. U-Net tarafı (`src/unet.py`) şunu yapmalıdır:

1. Girdiyi `src.image_io.load_image(source)` ile okumak → `(bgr, alpha)`,
2. Kendi modeliyle `(H, W)` `uint8` 0/255 maske üretmek,
3. Aynı son işlemi uygulamak: `refine_mask` → `upscale_mask` → `feather_alpha` (`src/postprocess.py`),
4. `BackgroundRemovalResult(method="unet", image_bgr=..., alpha=..., mask=..., raw_mask=..., timings_ms=...)` döndürmek.

Böylece web sitesi yöntemleri bir sözlükte toplar:

```python
from src.grabcut import remove_background as grabcut
# from src.unet import remove_background as unet      ← Ömer'in modülü hazır olunca

YONTEMLER = {"GrabCut": grabcut}   # {"GrabCut": grabcut, "U-Net": unet, ...}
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
~~~~~

### `requirements.txt`

~~~~~
opencv-python
numpy
torch
torchvision
segmentation-models-pytorch
albumentations
matplotlib
pandas
tqdm
gradio
~~~~~

### `data_requirements.txt`

~~~~~
# =====================================================================
#  VERİ GEREKSİNİMLERİ — Projede indirilmesi / hazırlanması gereken görseller
# =====================================================================
#  requirements.txt  → Python paketleri (pip ile kurulur)
#  data_requirements.txt (bu dosya) → Görüntü / maske verileri (elle indirilir)
#
#  Bu dosya pip ile KULLANILMAZ. Ayrıntılar: docs/veri_seti.md
#  Veriler repoya eklenmez (data/raw/ .gitignore içinde).
# =====================================================================


# ---------------------------------------------------------------------
# [1] DUTS-TR — U-Net EĞİTİM verisi            (ZORUNLU)
# ---------------------------------------------------------------------
#  İçerik : 10.553 görüntü + her birinin ikili maskesi
#  Link   : http://saliencydetection.net/duts/download/DUTS-TR.zip
#  Hedef  : data/raw/DUTS-TR/
#  Açılınca beklenen yapı:
#           data/raw/DUTS-TR/DUTS-TR-Image/   (.jpg görüntüler)
#           data/raw/DUTS-TR/DUTS-TR-Mask/    (.png maskeler)
#
#  Terminal (Git Bash / Linux / Colab'da başına ! koyarak):
#    curl -L -o DUTS-TR.zip http://saliencydetection.net/duts/download/DUTS-TR.zip
#    unzip DUTS-TR.zip -d data/raw/
#    (Windows'ta zip'e sağ tık → "Tümünü ayıkla" → data/raw/ seçmek de olur)


# ---------------------------------------------------------------------
# [2] DUTS-TE — U-Net TEST verisi              (ZORUNLU)
# ---------------------------------------------------------------------
#  İçerik : 5.019 görüntü + her birinin ikili maskesi
#  Link   : http://saliencydetection.net/duts/download/DUTS-TE.zip
#  Hedef  : data/raw/DUTS-TE/
#  Açılınca beklenen yapı:
#           data/raw/DUTS-TE/DUTS-TE-Image/
#           data/raw/DUTS-TE/DUTS-TE-Mask/
#
#  Terminal:
#    curl -L -o DUTS-TE.zip http://saliencydetection.net/duts/download/DUTS-TE.zip
#    unzip DUTS-TE.zip -d data/raw/


# ---------------------------------------------------------------------
#  DUTS indirdikten sonra YAPILACAK KONTROLLER
# ---------------------------------------------------------------------
#  [ ] Zip içindeki klasör adları yukarıdakiyle aynı mı? (farklıysa not alın)
#  [ ] Resmi sayfadaki 2018-01-22 düzeltme listesini uygulayın:
#        http://saliencydetection.net/duts/   → "What's New" bölümü
#        (bazı maskeler silinecek, DUTS-TR-Mask içindeki 3 adet .jpg maske .png'ye çevrilecek)
#  [ ] Görüntü sayısı ile maske sayısı eşit mi?
#  [ ] Zip dosyalarını sildikten sonra repoya hiçbir şey eklenmediğini kontrol edin (git status)
#
#  Lisans: Açık lisans yok, "All rights reserved". Sadece akademik kullanım,
#  repoda paylaşılmaz, raporda Wang vd. (CVPR 2017) makalesine atıf yapılır.


# ---------------------------------------------------------------------
# [3] KENDİ E-TİCARET TEST SETİMİZ              (ZORUNLU — İNDİRİLMEZ, EKİP HAZIRLAR)
# ---------------------------------------------------------------------
#  Hedef görüntüler : data/ecommerce_test/images/   (.jpg)
#  Hedef maskeler   : data/ecommerce_test/masks/    (aynı adlı .png, ürün=beyaz, arka plan=siyah)
#  Toplam           : 60 fotoğraf (minimum 50, en fazla 100)
#
#  Kategori        Adet   Dosya adı örneği       Neyi test eder?
#  -------------   ----   --------------------   ---------------------------------------
#  Ayakkabı         10    ayakkabi_01.jpg        Genel performans, bağcık detayları
#  Çanta            10    canta_01.jpg           Askı gibi ince parçalar
#  Saat / takı      10    saat_01.jpg            Çok ince detay, metal yansıması
#  Kozmetik/parfüm  10    kozmetik_01.jpg        Şeffaf cam, yansıtıcı yüzey
#  Elektronik       10    elektronik_01.jpg      Kablolar, siyah/parlak yüzeyler
#  Giyim            10    giyim_01.jpg           Kumaş kenarları, yumuşak hatlar
#
#  Her kategorideki 10 fotoğrafın arka plan dağılımı:
#    3 adet → düz, açık renk arka plan (masa, duvar)
#    3 adet → dokulu / karmaşık arka plan (halı, ahşap, dağınık oda)
#    2 adet → ÜRÜNLE BENZER RENKLİ arka plan (ör. siyah çanta siyah koltukta)
#    2 adet → belirgin gölgeli çekim
#
#  Kaynak:
#    ✔ Tercihen ekibin kendi telefonuyla çektiği fotoğraflar (telif sorunu yok)
#    ✔ Ücretsiz ve değiştirmeye izin veren stok fotoğraf siteleri (lisans kontrol edilerek)
#    ✘ E-ticaret sitelerinden izinsiz görsel KAYDETMEYİN (telif hakkı)
#    → Her görselin kaynağını data/ecommerce_test/kaynaklar.csv dosyasına yazın
#
#  Etiketleme (maske çizimi): CVAT (https://www.cvat.ai/) veya Label Studio (https://labelstud.io/)
#    - Sadece ürün maskelenir; gölge ve yansıma arka plan sayılır
#    - Maske, görüntüyle aynı ad ve aynı çözünürlükte PNG olarak kaydedilir


# ---------------------------------------------------------------------
#  OTOMATİK İNDİRİLENLER (elle bir şey yapmanız GEREKMEZ)
# ---------------------------------------------------------------------
#  - ResNet34 ImageNet ön-eğitimli ağırlıkları: segmentation-models-pytorch,
#    U-Net ilk oluşturulduğunda kendisi indirir.
#  - (Opsiyonel) rembg / U²-Net modeli: rembg ilk çalıştırıldığında kendisi indirir.


# ---------------------------------------------------------------------
#  ÖZET — Sizin indirmeniz gereken dosyalar
# ---------------------------------------------------------------------
#  [ ] DUTS-TR.zip  → data/raw/
#  [ ] DUTS-TE.zip  → data/raw/
#  [ ] 60 ürün fotoğrafı çekilecek/toplanacak → data/ecommerce_test/images/
#  [ ] 60 maske çizilecek                     → data/ecommerce_test/masks/
~~~~~

### `.gitignore`

~~~~~
# --- Veri setleri (boyut nedeniyle repoya eklenmez) ---
data/raw/*
!data/raw/.gitkeep
data/processed/*
!data/processed/.gitkeep

# --- Model ağırlıkları ---
models/**/*.pth
models/**/*.pt
models/**/*.onnx
*.pth
*.pt
*.onnx
*.ckpt

# --- Python ---
__pycache__/
*.py[cod]
*$py.class
*.so
*.egg-info/
.eggs/
build/
dist/

# --- Jupyter / Colab ---
.ipynb_checkpoints/

# --- Sanal ortamlar ---
venv/
.venv/
env/
ENV/

# --- Ortam değişkenleri / gizli bilgiler ---
.env
.env.*
*.pem
*.key
*.p12
secrets/
credentials*.json
client_secret*.json
service_account*.json
kaggle.json
.netrc
.huggingface/
hf_token*

# --- Yerel AI asistanı ayarları (kişisel izinler / yollar içerebilir) ---
.claude/settings.local.json

# --- İndirilen arşivler (DUTS zip'leri vb. repoya girmesin) ---
*.zip
*.tar
*.tar.gz
*.tgz
*.7z
*.rar

# --- Colab'da Google Drive bağlama klasörü ---
drive/

# --- Gradio ---
.gradio/
flagged/

# --- Loglar ve deney çıktıları ---
*.log
runs/
wandb/
lightning_logs/

# --- IDE / editör ---
.vscode/
.idea/
*.swp

# --- İşletim sistemi ---
.DS_Store
Thumbs.db
desktop.ini
~~~~~

### `docs/yol_haritasi.md`

~~~~~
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
| Faz 5 — Arayüz | Gradio demosu | 2–3 gün |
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
- [ ] İbrahim'in GitHub collaborator davetini kabul etmesi
- [ ] Her iki ekip üyesinin yerelde sanal ortam (`venv`) kurması
- [ ] `pip install -r requirements.txt` ile bağımlılıkların kurulması
- [ ] Google Colab'da GPU'lu çalışma ortamının hazırlanması (Drive bağlantısı, repo klonlama)
- [ ] Kod stili ve branch/commit kurallarının belirlenmesi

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
- [ ] Eğitim / doğrulama ayrımının yapılması
- [ ] 50–100 adet e-ticaret ürün fotoğrafının toplanması (ayakkabı, çanta, saat, kozmetik, elektronik vb.)
- [ ] Ürün fotoğraflarının CVAT veya Label Studio ile etiketlenmesi → `data/ecommerce_test/`
- [ ] Metrik fonksiyonlarının yazılması (`src/metrics.py`): IoU, Dice/F1, MAE, çıkarım süresi
- [ ] Metrik fonksiyonlarının basit örneklerle doğrulanması
- [ ] GrabCut'ın test setleri üzerinde ilk metrik sonuçlarının alınması (baseline)

## Faz 3 — U-Net Eğitimi (1–1,5 hafta)

- [ ] PyTorch `Dataset` / `DataLoader` sınıflarının yazılması (`src/dataset.py`)
- [ ] albumentations ile veri artırma hattının kurulması
- [ ] segmentation-models-pytorch ile ResNet34 encoder'lı U-Net tanımlanması (`src/unet.py`)
- [ ] Kayıp fonksiyonunun seçilmesi (ör. BCE + Dice)
- [ ] Colab defterinde eğitim döngüsünün kurulması (`notebooks/`)
- [ ] Loss ve IoU değerlerinin epoch bazında kaydedilmesi
- [ ] En iyi doğrulama skoruna sahip modelin `models/` altına kaydedilmesi (Colab'dan Drive'a yedeklenmesi ve demo bilgisayarına kopyalanması)
- [ ] Hiperparametrelerin (öğrenme oranı, batch size, görüntü boyutu, epoch) kayıt altına alınması
- [ ] Eğitim grafiklerinin `results/grafikler/` klasörüne kaydedilmesi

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

**Sekme 1 — Tek Yöntem (son kullanıcı senaryosu)**

- [ ] Gradio arayüzünün tasarlanması (`app/`)
- [ ] Fotoğraf yükleme bileşeni
- [ ] Yöntem seçimi (GrabCut / U-Net, son işlem açık/kapalı)
- [ ] Arka plan seçimi (şeffaf / beyaz / düz renk)
- [ ] Sonucun indirilebilir PNG olarak sunulması

**Sekme 2 — Karşılaştırma (hocaya gösterim)**

- [ ] Tek fotoğraf yüklenince tüm yöntemlerin çıktılarının yan yana gösterilmesi: GrabCut | U-Net | U-Net + son işlem | (opsiyonel) `rembg`
- [ ] Her yöntem için çıkarım süresinin (ms) çıktının altında gösterilmesi
- [ ] Seçilen görüntü `data/ecommerce_test/` içindense (gerçek maskesi varsa) IoU, Dice ve MAE değerlerinin tablo halinde gösterilmesi
- [ ] İsteğe bağlı: maskelerin de (siyah-beyaz) yan yana gösterilmesi

**GrabCut girdisi**

- [ ] Otomatik dikdörtgen modu (kenarlardan sabit pay): karşılaştırma sekmesinde varsayılan
- [ ] Kullanıcının dikdörtgen çizebildiği mod (tek yöntem sekmesinde opsiyonel)

**Hazır demo örnekleri**

- [ ] `data/ecommerce_test/` içinden 6–8 örnek seçilip arayüze hazır örnek (examples) olarak eklenmesi
- [ ] Örneklerin her kategoriyi ve bilinçli zor durumları (şeffaf şişe, ürünle benzer renkli arka plan, gölge) kapsaması

**Model ağırlıkları ve test**

- [ ] Colab'da eğitilen en iyi U-Net ağırlığının (`.pth`) indirilip demo bilgisayarında `models/` altına kopyalanması (ağırlıklar `.gitignore` nedeniyle git ile gelmez)
- [ ] Ağırlık dosyası yoksa arayüzün anlaşılır bir uyarı vermesi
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
~~~~~

### `docs/gorev_dagilimi.md`

~~~~~
# 👥 Görev Dağılımı

**Ekip:** Ömer Türkoğlu (2230656021) / İbrahim Emir Çınkır (2220656008)

> **Durum değerleri:** Başlamadı / Devam / Bitti

## Rol Eşleştirmesi

| Rol | Ekip Üyesi | GitHub | Sorumluluk Alanı |
|---|---|---|---|
| Kişi A | İbrahim Emir Çınkır | [@vaard963](https://github.com/vaard963) | GrabCut, son işlem, Gradio arayüzü |
| Kişi B | Ömer Türkoğlu | [@omeerturkoglu](https://github.com/omeerturkoglu) | Veri seti, U-Net eğitimi |

## Görevler

| # | Görev | Sorumlu | İlgili Faz | Durum |
|---|---|---|---|---|
| 1 | GrabCut uygulaması | İbrahim Emir Çınkır | Faz 1 | Devam (kod hazır, gerçek fotoğraf testi kaldı) |
| 2 | Son işlem (post-processing) | İbrahim Emir Çınkır | Faz 4 | Devam (GrabCut'a uygulandı, U-Net bekleniyor) |
| 3 | Gradio arayüzü | İbrahim Emir Çınkır | Faz 5 | Başlamadı |
| 4 | Veri seti hazırlığı ve etiketleme | Ömer Türkoğlu | Faz 2 | Başlamadı |
| 5 | U-Net eğitimi ve deneyleri | Ömer Türkoğlu | Faz 3 | Başlamadı |
| 6 | Metrik kodları | **Birlikte** (sonuçların karşılaştırılabilir olması için) | Faz 2 | Başlamadı |
| 7 | Deneyler ve hata analizi | **Birlikte** | Faz 6 | Başlamadı |
| 8 | Rapor ve sunum | **Birlikte** | Faz 7 | Başlamadı |
~~~~~

### `docs/veri_seti.md`

~~~~~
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

- **Öncelikli kaynak:** Ekip üyelerinin kendi çektiği fotoğraflar. Telif sorunu yoktur.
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

- [ ] DUTS-TR ve DUTS-TE resmi sayfadan indirildi ve `data/raw/` altına açıldı
- [ ] Resmi sayfadaki düzeltme listesi uygulandı, görüntü–maske eşleşmesi doğrulandı
- [ ] DUTS-TR içinden doğrulama (validation) kısmı ayrıldı
- [ ] E-ticaret ürün fotoğrafları toplandı ve kaynakları kayıt altına alındı
- [ ] Ürün fotoğrafları etiketlendi, maskeler `data/ecommerce_test/masks/` altına kaydedildi
~~~~~

### `docs/metrikler.md`

~~~~~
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
~~~~~

### `docs/rapor_taslagi.md`

~~~~~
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
~~~~~

### `docs/sunum_taslagi.md`

~~~~~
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
~~~~~
