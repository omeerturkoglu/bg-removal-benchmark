# ---- methods.py: sitedeki arka plan kaldırma yöntemleri (registry) ----
# Her yöntem aynı imzaya sahip: fn(girdi) -> BackgroundRemovalResult (src/result.py).
# Yeni yöntem (ör. DeepLabV3+) eklemek = bu sözlüğe bir kayıt eklemek; site kendiliğinden gösterir.
from pathlib import Path

from src.grabcut import remove_background as grabcut_remove   # Emir: ön işlem + GrabCut + son işlem
from src.unet import remove_background as unet_remove         # Ömer: U-Net (kendi akışı)

UNET_MODEL = Path("models/best.pth")

# ---- 1. Yöntem kayıtları ----
# sira: sitede gösterim sırası | ozellik: karttaki kısa etiketler | son_islem: önce/sonra anahtarı gösterilsin mi
METHODS = {
    "grabcut": {
        "ad": "GrabCut",
        "aciklama": "Klasik görüntü işleme. Renk dağılımı (GMM) + graf kesme ile ürünü ayırır.",
        "ozellik": ["Eğitim gerektirmez", "Ön + son işlemli"],
        "son_islem": True,
        "fn": grabcut_remove,
        "available": True,
        "neden": "",
    },
    "unet": {
        "ad": "U-Net",
        "aciklama": "Derin öğrenme. DUTS veri setiyle eğitilmiş ResNet34 kodlayıcılı segmentasyon ağı.",
        "ozellik": ["DUTS ile eğitildi", "Yumuşak kenar"],
        "son_islem": False,
        "fn": unet_remove,
        "available": UNET_MODEL.exists(),
        "neden": "" if UNET_MODEL.exists() else "models/best.pth bulunamadı",
    },
}


# ---- 2. Siteye gönderilecek liste (fonksiyon hariç) ----
def public_list():
    return [{"id": k, **{a: v for a, v in m.items() if a != "fn"}} for k, m in METHODS.items()]
