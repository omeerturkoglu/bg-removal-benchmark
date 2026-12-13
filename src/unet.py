# ---- unet.py: U-Net modeli, kayıp fonksiyonu ve tahmin ----
# Eğitim (Colab) ve web uygulaması aynı dosyayı kullanır: model ve ön işleme iki yerde birebir aynı olur.
import cv2
import numpy as np
import segmentation_models_pytorch as smp
import torch
import torch.nn as nn
import torch.nn.functional as F

from src.dataset import IMG_SIZE, get_val_transform


# ---- 1. Model ----
# ResNet34 encoder ImageNet ağırlıklarıyla gelir (transfer learning). Çıkış: 1 kanal (ürün olasılığı, logit).
def build_unet(encoder="resnet34", pretrained=True):
    return smp.Unet(
        encoder_name=encoder,
        encoder_weights="imagenet" if pretrained else None,
        in_channels=3,
        classes=1,
    )


# ---- 2. Kayıp fonksiyonu: BCE + Dice ----
# BCE piksel piksel doğruluğa, Dice ürünün şekline/alanına bakar. İkisi birlikte daha dengeli öğretir.
# Yumuşak kenarlı maskeyle (0-1 arası değerler) sorunsuz çalışır.
class BCEDiceLoss(nn.Module):
    def __init__(self, bce_weight=0.5):
        super().__init__()
        self.bce_weight = bce_weight

    def forward(self, logits, target):
        bce = F.binary_cross_entropy_with_logits(logits, target)
        prob = torch.sigmoid(logits)
        inter = (prob * target).sum(dim=(1, 2, 3))
        total = prob.sum(dim=(1, 2, 3)) + target.sum(dim=(1, 2, 3))
        dice = 1 - (2 * inter + 1) / (total + 1)              # +1: boş maskede sıfıra bölmeyi önler
        return self.bce_weight * bce + (1 - self.bce_weight) * dice.mean()


# ---- 3. Eğitim sırasında hızlı IoU (GPU'da, batch halinde) ----
# Raporlanan asıl sonuçlar metrics.py ile hesaplanır; bu sadece epoch takibi için.
@torch.no_grad()
def batch_iou(logits, target, threshold=0.5):
    p = torch.sigmoid(logits) > threshold
    g = target > 0.5
    inter = (p & g).sum(dim=(1, 2, 3)).float()
    union = (p | g).sum(dim=(1, 2, 3)).float()
    return torch.where(union > 0, inter / union, torch.ones_like(union)).mean().item()


# ---- 4. Kaydet / yükle ----
# Sadece ağırlıklar kaydedilir (.pth). Web uygulamasında internet olmadan yüklenebilsin diye pretrained=False.
def load_unet(path, device="cpu"):
    model = build_unet(pretrained=False)
    model.load_state_dict(torch.load(path, map_location=device))
    return model.to(device).eval()


# ---- 5. Tek fotoğraf için tahmin ----
# Girdi: RGB numpy görüntü (her boyutta). Çıktı: aynı boyutta 0-1 arası olasılık maskesi (yumuşak kenarlı).
@torch.no_grad()
def predict(model, img_rgb, device="cpu", size=IMG_SIZE):
    h, w = img_rgb.shape[:2]
    x = get_val_transform(size)(image=img_rgb)["image"].unsqueeze(0).to(device)   # Eğitimle aynı ön işleme
    prob = torch.sigmoid(model(x))[0, 0].cpu().numpy()
    return cv2.resize(prob, (w, h), interpolation=cv2.INTER_LINEAR)                # Orijinal boyuta yumuşak büyüt
