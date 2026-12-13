# ---- Vitrin'i başlat: python -m app ----
# Sunucuyu localhost:8000'de açar ve tarayıcıyı otomatik başlatır. Kapatmak için terminalde Ctrl+C.
import threading
import webbrowser

import uvicorn

URL = "http://127.0.0.1:8000"

if __name__ == "__main__":
    threading.Timer(2.5, lambda: webbrowser.open(URL)).start()   # Sunucu ayağa kalkınca sayfayı aç
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
