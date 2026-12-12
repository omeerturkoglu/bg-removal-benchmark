# ---- dataset.py: DUTS veri seti, train/val ayrımı ve veri artırma ----
# U-Net eğitimi ve testi bu dosyadaki sınıf/fonksiyonlarla veri okur.
# Kararlar (bkz. Colab 1.2): görüntüler 320x320'ye getirilir.
# Maske kenarları YUMUŞAK kalır (0-1 arası geçiş): DUTS maskelerindeki gri kenarlar atılmaz, model de
# yumuşak kenar üretmeyi öğrenir. İstenirse soft_edges=False ile 0.5 eşiğinde ikili maske alınır.
# Maske doğrusal interpolasyonla döndürülür/boyutlanır (bkz. Colab 1.3: tırtıklı kenar).
from pathlib import Path
import random

import albumentations as A
import cv2
import numpy as np
from albumentations.pytorch import ToTensorV2
from torch.utils.data import Dataset

IMG_SIZE = 320                      # 32'ye bölünebilmeli (U-Net 5 kez yarıya iniyor)
IMAGENET_MEAN = (0.485, 0.456, 0.406)   # ResNet34 encoder bu değerlerle eğitildi
IMAGENET_STD = (0.229, 0.224, 0.225)


# ---- 1. Train / val ayrımı ----
# DUTS-TR'nin %90'ı eğitim, %10'u doğrulama. Sabit seed: her çalıştırmada aynı bölme.
def train_val_split(img_dir, val_ratio=0.1, seed=42):
    ids = sorted(p.stem for p in Path(img_dir).glob("*.jpg"))
    random.Random(seed).shuffle(ids)
    n_val = int(len(ids) * val_ratio)
    return ids[n_val:], ids[:n_val]   # DUTS-TR için: 9498 train, 1055 val


# ---- 2. Veri artırma (augmentation) ----
# Sadece eğitimde: model aynı görüntüyü her epoch biraz farklı görür, ezberlemesi zorlaşır.
def get_train_transform(size=IMG_SIZE):
    return A.Compose([
        A.Resize(size, size, mask_interpolation=cv2.INTER_LINEAR),  # Maske kenarı da yumuşak boyutlansın
        A.HorizontalFlip(p=0.5),                                   # Ürün aynada da aynı ürün
        A.Affine(scale=(0.9, 1.1), translate_percent=(-0.05, 0.05),
                 rotate=(-15, 15), mask_interpolation=cv2.INTER_LINEAR,
                 p=0.5),                                           # Hafif kaydır / döndür / yakınlaştır
        A.RandomBrightnessContrast(p=0.3),                         # Farklı ışık koşulları
        A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ToTensorV2(),
    ])


# Doğrulama ve testte artırma yok: sadece boyutlandır + normalize et
def get_val_transform(size=IMG_SIZE):
    return A.Compose([
        A.Resize(size, size, mask_interpolation=cv2.INTER_LINEAR),
        A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ToTensorV2(),
    ])


# ---- 3. Dataset sınıfı ----
# Görüntü ve maskeyi aynı isimle eşleştirir (ILSVRC..._0004.jpg <-> ILSVRC..._0004.png).
class SegmentationDataset(Dataset):
    def __init__(self, img_dir, mask_dir, ids, transform, soft_edges=True):
        self.img_dir = Path(img_dir)
        self.mask_dir = Path(mask_dir)
        self.ids = ids
        self.transform = transform
        self.soft_edges = soft_edges        # True: kenarda 0-1 yumuşak geçiş, False: sadece 0/1

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        name = self.ids[i]
        img = cv2.imread(str(self.img_dir / f"{name}.jpg"))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)                 # OpenCV BGR okur, model RGB bekler
        mask = cv2.imread(str(self.mask_dir / f"{name}.png"), cv2.IMREAD_GRAYSCALE)
        mask = mask.astype(np.float32) / 255.0                     # 0-255 -> 0-1, gri kenarlar korunur

        out = self.transform(image=img, mask=mask)                 # Görüntü ve maskeye aynı dönüşüm
        mask = out["mask"].clamp(0, 1)
        if not self.soft_edges:
            mask = (mask > 0.5).float()                            # İkili isteniyorsa en sonda çevir
        return out["image"], mask.unsqueeze(0)                    # (3,H,W) ve (1,H,W)


# ---- 4. Kısayol: DUTS-TR'den train ve val dataset'lerini tek seferde kur ----
def get_duts_datasets(root="data/raw", size=IMG_SIZE, soft_edges=True):
    img_dir = Path(root) / "DUTS-TR" / "DUTS-TR-Image"
    mask_dir = Path(root) / "DUTS-TR" / "DUTS-TR-Mask"
    train_ids, val_ids = train_val_split(img_dir)
    train_ds = SegmentationDataset(img_dir, mask_dir, train_ids, get_train_transform(size), soft_edges)
    val_ds = SegmentationDataset(img_dir, mask_dir, val_ids, get_val_transform(size), soft_edges)
    return train_ds, val_ds


# DUTS-TE: eğitimde hiç kullanılmaz, sadece en sonda test için
def get_duts_test_dataset(root="data/raw", size=IMG_SIZE, soft_edges=True):
    img_dir = Path(root) / "DUTS-TE" / "DUTS-TE-Image"
    mask_dir = Path(root) / "DUTS-TE" / "DUTS-TE-Mask"
    ids = sorted(p.stem for p in img_dir.glob("*.jpg"))
    return SegmentationDataset(img_dir, mask_dir, ids, get_val_transform(size), soft_edges)
