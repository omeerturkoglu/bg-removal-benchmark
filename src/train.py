# ---- train.py: U-Net eğitim döngüsü (kaldığı yerden devam edebilir) ----
# Colab bağlantısı koparsa eğitim baştan başlamasın diye her epoch sonunda Drive'a checkpoint kaydedilir.
# Kaydedilen dosyalar (out_dir içinde):
#   last.pth    -> model + optimizer + epoch (devam etmek için)
#   best.pth    -> sadece en iyi val IoU'lu modelin ağırlıkları (web uygulamasına bu kopyalanır)
#   history.csv -> epoch bazında loss / IoU / öğrenme oranı (grafikler için)
from pathlib import Path

import pandas as pd
import torch
from torch.utils.data import DataLoader
from tqdm.auto import tqdm

from src.dataset import get_duts_datasets
from src.unet import BCEDiceLoss, batch_iou, build_unet


# ---- 1. Tek epoch eğitim ----
# AMP (karışık hassasiyet): GPU'da float16 kullanır, ~2 kat hızlı ve daha az bellek.
def train_one_epoch(model, loader, optimizer, loss_fn, device, scaler):
    model.train()
    toplam_loss, toplam_iou = 0.0, 0.0
    for x, y in tqdm(loader, desc="train", leave=False):
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        with torch.autocast(device_type=device, enabled=(device == "cuda")):
            out = model(x)
            loss = loss_fn(out, y)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        toplam_loss += loss.item()
        toplam_iou += batch_iou(out, y)
    return toplam_loss / len(loader), toplam_iou / len(loader)


# ---- 2. Doğrulama ----
# Ağırlıklar güncellenmez; modelin görmediği val verisindeki başarısı ölçülür.
@torch.no_grad()
def validate(model, loader, loss_fn, device):
    model.eval()
    toplam_loss, toplam_iou = 0.0, 0.0
    for x, y in tqdm(loader, desc="val", leave=False):
        x, y = x.to(device), y.to(device)
        with torch.autocast(device_type=device, enabled=(device == "cuda")):
            out = model(x)
            loss = loss_fn(out, y)
        toplam_loss += loss.item()
        toplam_iou += batch_iou(out, y)
    return toplam_loss / len(loader), toplam_iou / len(loader)


# ---- 3. Ana eğitim fonksiyonu ----
# out_dir Drive'da olmalı (örn. /content/drive/MyDrive/bg-removal/unet_v1). Aynı out_dir ile
# tekrar çağrılırsa last.pth'den kaldığı epoch'tan devam eder.
def fit(out_dir, data_root="data/raw", epochs=20, batch_size=16, lr=1e-4, num_workers=2, pretrained=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    train_ds, val_ds = get_duts_datasets(data_root)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                              num_workers=num_workers, pin_memory=True, drop_last=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False,
                            num_workers=num_workers, pin_memory=True)

    model = build_unet(pretrained=pretrained).to(device)
    loss_fn = BCEDiceLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    # Cosine: öğrenme oranı epoch'lar boyunca yavaşça azalır, sona doğru ince ayar yapar
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    scaler = torch.amp.GradScaler(device, enabled=(device == "cuda"))

    # ---- Kaldığı yerden devam ----
    start_epoch, best_iou, history = 1, 0.0, []
    if (out_dir / "last.pth").exists():
        ck = torch.load(out_dir / "last.pth", map_location=device, weights_only=False)
        model.load_state_dict(ck["model"])
        optimizer.load_state_dict(ck["optimizer"])
        scheduler.load_state_dict(ck["scheduler"])
        scaler.load_state_dict(ck["scaler"])
        start_epoch, best_iou, history = ck["epoch"] + 1, ck["best_iou"], ck["history"]
        print(f"Devam ediliyor: epoch {start_epoch}, şimdiye kadarki en iyi val IoU {best_iou:.4f}")

    print(f"Cihaz: {device} | train: {len(train_ds)} | val: {len(val_ds)} | batch: {batch_size}")
    for epoch in range(start_epoch, epochs + 1):
        tr_loss, tr_iou = train_one_epoch(model, train_loader, optimizer, loss_fn, device, scaler)
        va_loss, va_iou = validate(model, val_loader, loss_fn, device)
        lr_now = optimizer.param_groups[0]["lr"]
        scheduler.step()

        history.append({"epoch": epoch, "train_loss": tr_loss, "train_iou": tr_iou,
                        "val_loss": va_loss, "val_iou": va_iou, "lr": lr_now})
        pd.DataFrame(history).to_csv(out_dir / "history.csv", index=False)

        # En iyi model: sadece ağırlıklar (web uygulaması load_unet ile bunu yükler)
        yildiz = ""
        if va_iou > best_iou:
            best_iou = va_iou
            torch.save(model.state_dict(), out_dir / "best.pth")
            yildiz = "  * en iyi, kaydedildi"

        # Devam etmek için her şeyi kaydet
        torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                    "scheduler": scheduler.state_dict(), "scaler": scaler.state_dict(),
                    "epoch": epoch, "best_iou": best_iou, "history": history}, out_dir / "last.pth")

        print(f"Epoch {epoch:2d}/{epochs} | train loss {tr_loss:.4f} IoU {tr_iou:.4f} | "
              f"val loss {va_loss:.4f} IoU {va_iou:.4f}{yildiz}")

    print(f"Bitti. En iyi val IoU: {best_iou:.4f} -> {out_dir / 'best.pth'}")
    return pd.DataFrame(history)
