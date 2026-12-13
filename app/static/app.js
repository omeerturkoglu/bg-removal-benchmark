// ---- app.js: Vitrin arayüzü (çerçevesiz, düz JavaScript) ----
// Akış: fotoğraf seç -> yöntem seç -> /api/remove -> sonucu göster -> (Karşılaştır) diğer yöntem(ler) de çalışır.

const $ = (s) => document.querySelector(s);
const state = {
  methods: [],        // /api/methods
  selected: null,     // seçili yöntem id'si
  file: null,         // yüklenen fotoğraf (Blob)
  fileName: "",
  origUrl: "",
  results: {},        // yöntem id -> sunucu cevabı (aynı fotoğraf için önbellek)
  compare: false,
  view: "cutout",     // cutout | mask | shop
  bg: "checker",      // checker | #renk
  post: true,         // GrabCut maskesi: son işlem sonrası (true) / öncesi (false)
};

// Dosya adından vitrin kartı için ürün etiketi
const KATEGORI = { ayakkabi: "Ayakkabı", canta: "Çanta", saat: "Saat & Takı", kozmetik: "Kozmetik",
                   elektronik: "Elektronik", giyim: "Giyim" };

// ---- 1. Başlangıç: yöntemleri ve örnekleri yükle ----
async function init() {
  state.methods = await (await fetch("/api/methods")).json();
  const ilk = state.methods.find((m) => m.available);
  state.selected = ilk ? ilk.id : null;
  renderMethods();

  const ornekler = await (await fetch("/api/examples")).json();
  const kutu = $("#examples");
  ornekler.forEach((o) => {
    const b = document.createElement("button");
    b.title = o.ad;
    b.innerHTML = `<img src="${o.url}" alt="${o.ad}">`;
    b.onclick = async () => {
      document.querySelectorAll(".examples button").forEach((x) => x.classList.remove("on"));
      b.classList.add("on");
      setFile(await (await fetch(o.url)).blob(), o.ad + ".jpg");
    };
    kutu.appendChild(b);
  });
  if (!ornekler.length) kutu.hidden = true;
}

function renderMethods() {
  const kutu = $("#methods");
  kutu.innerHTML = "";
  state.methods.forEach((m) => {
    const b = document.createElement("button");
    b.className = "method" + (m.id === state.selected ? " on" : "");
    b.disabled = !m.available;
    b.setAttribute("role", "radio");
    b.setAttribute("aria-checked", m.id === state.selected);
    b.innerHTML = `<strong>${m.ad}</strong><p>${m.available ? m.aciklama : "Kullanılamıyor: " + m.neden}</p>
      <div class="tags">${m.ozellik.map((t) => `<span>${t}</span>`).join("")}</div>`;
    b.onclick = () => { state.selected = m.id; renderMethods(); };
    kutu.appendChild(b);
  });
  updateRun();
}

// ---- 2. Fotoğraf seçimi (sürükle-bırak / tıkla / örnek) ----
function setFile(blob, name) {
  if (!["image/png", "image/jpeg"].includes(blob.type)) return showError("Sadece PNG veya JPEG yükleyebilirsiniz.");
  if (state.origUrl) URL.revokeObjectURL(state.origUrl);
  Object.assign(state, { file: blob, fileName: name, origUrl: URL.createObjectURL(blob), results: {}, compare: false });
  $("#thumb").src = state.origUrl;
  $("#thumb").hidden = false;
  $("#dropText").hidden = true;
  showError("");
  render();
  updateRun();
}

const drop = $("#drop");
$("#file").onchange = (e) => e.target.files[0] && setFile(e.target.files[0], e.target.files[0].name);
drop.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("#file").click(); } };
["dragenter", "dragover"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("over"); }));
["dragleave", "drop"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
drop.addEventListener("drop", (e) => { const f = e.dataTransfer.files[0]; if (f) setFile(f, f.name); });

// ---- 3. Sunucuya gönder ----
async function runMethod(id) {
  if (state.results[id]) return state.results[id];                 // Aynı fotoğrafta tekrar çalıştırma
  const form = new FormData();
  form.append("file", state.file, state.fileName);
  form.append("method", id);
  const r = await fetch("/api/remove", { method: "POST", body: form });
  if (!r.ok) {
    const j = await r.json().catch(() => ({}));
    throw new Error(j.detail || "Sunucu hatası (" + r.status + ")");
  }
  return (state.results[id] = await r.json());
}

function updateRun() { $("#run").disabled = !(state.file && state.selected); }

$("#run").onclick = async () => {
  const btn = $("#run");
  btn.classList.add("busy"); btn.disabled = true; showError("");
  try {
    await runMethod(state.selected);
    state.compare = false;
    render();
  } catch (e) { showError(e.message); }
  btn.classList.remove("busy"); updateRun();
};

$("#compare").onclick = async () => {
  if (state.compare) { state.compare = false; return render(); }  // Tekrar basınca tek görünüme dön
  const btn = $("#compare");
  btn.classList.add("busy"); btn.disabled = true; showError("");
  try {
    for (const m of state.methods.filter((m) => m.available)) await runMethod(m.id);
    state.compare = true;
    render();
  } catch (e) { showError(e.message); }
  btn.classList.remove("busy"); btn.disabled = false;
};

// ---- 4. Araç çubuğu: görünüm, arka plan, son işlem ----
document.querySelectorAll(".seg button").forEach((b) => (b.onclick = () => {
  document.querySelectorAll(".seg button").forEach((x) => x.classList.toggle("on", x === b));
  state.view = b.dataset.view; render();
}));
document.querySelectorAll(".sw[data-bg]").forEach((b) => (b.onclick = () => setBg(b.dataset.bg, b)));
$("#color").oninput = (e) => setBg(e.target.value, e.target.parentElement);
$("#post").onchange = (e) => { state.post = e.target.checked; render(); };

function setBg(bg, el) {
  state.bg = bg;
  document.querySelectorAll(".sw").forEach((x) => x.classList.toggle("on", x === el));
  render();
}

// ---- 5. Sahneyi çiz ----
function shownResults() {
  if (!state.compare) return state.results[state.selected] ? [state.results[state.selected]] : [];
  return state.methods.filter((m) => state.results[m.id]).map((m) => state.results[m.id]);
}

function render() {
  const sonuclar = shownResults();
  const var_ = sonuclar.length > 0;
  $("#empty").hidden = var_;
  $("#grid").hidden = !var_;
  $("#toolbar").hidden = !var_;
  if (!var_) return;

  const digerVar = state.methods.filter((m) => m.available).length > 1;
  $("#compare").hidden = !digerVar;
  $("#compare").textContent = state.compare ? "Tek göster" : "Karşılaştır";
  $("#postWrap").hidden = !(state.view === "mask" && sonuclar.some((s) => s.raw_mask_png));

  const enHizli = state.compare ? Math.min(...sonuclar.map((s) => s.sure_ms)) : null;
  const grid = $("#grid");
  grid.className = "grid cols-" + (sonuclar.length + 1);
  grid.innerHTML = "";
  grid.appendChild(tile("Orijinal", `${state.fileName}`, state.origUrl, "orig"));
  sonuclar.forEach((s) => {
    const badge = `${s.sure_ms.toLocaleString("tr-TR")} ms` + (enHizli === s.sure_ms ? " · ⚡ daha hızlı" : "");
    grid.appendChild(tile(s.ad, badge, null, s, enHizli === s.sure_ms));
  });
}

function tile(baslik, badge, src, sonuc, hizli = false) {
  const el = $("#tileTpl").content.firstElementChild.cloneNode(true);
  el.querySelector(".name").textContent = baslik;
  const b = el.querySelector(".badge");
  b.textContent = badge;
  if (hizli) b.classList.add("fast");
  const alan = el.querySelector(".canvas");
  const img = alan.querySelector("img");

  if (sonuc === "orig") {                                          // Orijinal: alt satırda sadece boyut (hizalı dursun)
    img.src = src;
    const bilgi = document.createElement("small");
    bilgi.style.color = "var(--ink-2)";
    img.onload = () => (bilgi.textContent = `Yüklenen fotoğraf · ${img.naturalWidth}×${img.naturalHeight} px`);
    el.querySelector(".actions").appendChild(bilgi);
    return el;
  }

  if (state.view === "mask") {
    img.src = !state.post && sonuc.raw_mask_png ? sonuc.raw_mask_png : sonuc.mask_png;
    alan.style.background = "#000";
  } else if (state.view === "shop") {
    alan.innerHTML = shopCard(sonuc);
  } else {
    img.src = sonuc.rgba_png;
    if (state.bg === "checker") alan.classList.add("checker"); else alan.style.background = state.bg;
  }

  const indir = document.createElement("button");
  indir.className = "btn small";
  indir.textContent = state.view === "mask" ? "Maskeyi indir" : "PNG indir";
  indir.onclick = () => download(sonuc);
  el.querySelector(".actions").appendChild(indir);
  const boyut = document.createElement("small");
  boyut.style.color = "var(--ink-2)";
  boyut.textContent = `${sonuc.boyut[0]}×${sonuc.boyut[1]} px`;
  el.querySelector(".actions").appendChild(boyut);
  return el;
}

// Ürünün bir e-ticaret ürün kartında nasıl duracağını gösteren önizleme (örnek fiyat/isim)
function shopCard(s) {
  const kat = Object.entries(KATEGORI).find(([k]) => state.fileName.startsWith(k));
  const zemin = state.bg === "checker" ? "#ffffff" : state.bg;
  return `<div class="shop"><div class="pic" style="background:${zemin}"><img src="${s.rgba_png}" alt=""></div>
    <div class="info"><small>${kat ? kat[1] : "Ürün"} · ${s.ad} ile dekupe</small>
    <b>Örnek Ürün</b><span class="price">₺1.249,90</span><button class="cart" tabindex="-1">Sepete ekle</button></div></div>`;
}

// ---- 6. İndirme: şeffafsa PNG'yi olduğu gibi, renkli zeminse canvas'ta birleştirip ----
function download(s) {
  const ad = state.fileName.replace(/\.[^.]+$/, "") + "_" + s.method;
  if (state.view === "mask") return save(!state.post && s.raw_mask_png ? s.raw_mask_png : s.mask_png, ad + "_maske.png");
  if (state.bg === "checker") return save(s.rgba_png, ad + ".png");
  const img = new Image();
  img.onload = () => {
    const c = document.createElement("canvas");
    c.width = img.width; c.height = img.height;
    const g = c.getContext("2d");
    g.fillStyle = state.bg; g.fillRect(0, 0, c.width, c.height);
    g.drawImage(img, 0, 0);
    save(c.toDataURL("image/png"), ad + ".png");
  };
  img.src = s.rgba_png;
}

function save(url, ad) {
  const a = document.createElement("a");
  a.href = url; a.download = ad; a.click();
}

function showError(msg) { $("#error").textContent = msg; $("#error").hidden = !msg; }

init().catch((e) => showError("Sunucuya bağlanılamadı: " + e.message));
