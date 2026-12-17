import os
import time
import requests
from flask import Flask, request, jsonify

# Membaca file .env (untuk lokal). Di Vercel, key diambil dari Environment Variables,
# jadi kalau python-dotenv tidak terpasang pun aplikasi tetap jalan.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# "openrouter/free" otomatis memilih model gratis yang tersedia,
# jadi tidak perlu mengganti nama model kalau model gratis berubah.
MODEL_NAME = "openrouter/free"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ScentMatch AI — Rekomendasi Parfum Berbasis AI</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      max-width: 860px;
      margin: 36px auto;
      padding: 0 16px 48px;
      background: #f6f1eb;
      color: #1f1a17;
    }
    .card {
      background: #ffffff;
      border: 1px solid #e6ddd3;
      border-radius: 18px;
      padding: 28px;
      box-shadow: 0 10px 28px rgba(31, 26, 23, 0.06);
    }
    .badge {
      display: inline-block;
      background: #fde68a;
      color: #78350f;
      font-size: 0.78rem;
      font-weight: 700;
      padding: 4px 11px;
      border-radius: 999px;
      margin-bottom: 10px;
      letter-spacing: 0.02em;
    }
    h1 { margin: 0 0 6px; font-size: 1.65rem; }
    .subtitle { color: #6b6058; margin: 0 0 22px; font-size: 0.95rem; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
    }
    label {
      display: block;
      font-weight: 600;
      margin: 14px 0 6px;
      font-size: 0.92rem;
    }
    select, textarea {
      width: 100%;
      border: 1px solid #d5c9bc;
      border-radius: 10px;
      padding: 11px 12px;
      font-size: 0.94rem;
      font-family: inherit;
      background: #fffdfb;
      color: #1f1a17;
    }
    textarea {
      min-height: 105px;
      resize: vertical;
      line-height: 1.5;
    }
    .btn-group {
      display: flex;
      gap: 10px;
      margin-top: 18px;
      flex-wrap: wrap;
    }
    button {
      padding: 12px 18px;
      border-radius: 10px;
      font-size: 0.94rem;
      font-weight: 600;
      border: none;
      cursor: pointer;
    }
    .btn-primary {
      flex: 1;
      min-width: 210px;
      background: #7c2d12;
      color: #ffffff;
    }
    .btn-primary:hover { background: #63220c; }
    .btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
    .btn-secondary {
      background: #efe8e0;
      color: #292524;
    }
    .btn-secondary:hover { background: #e2d8cc; }
    .btn-clear {
      background: transparent;
      color: #7c2d12;
      padding: 4px 8px;
      font-size: 0.82rem;
    }
    .btn-clear:hover { text-decoration: underline; }
    .result-box {
      margin-top: 24px;
      padding: 20px;
      background: #faf6f1;
      border: 1px solid #e6ddd3;
      border-radius: 12px;
      white-space: pre-wrap;
      line-height: 1.65;
      display: none;
    }
    .history-section {
      margin-top: 28px;
      padding-top: 20px;
      border-top: 1px solid #ece4da;
    }
    .history-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }
    .history-title {
      font-size: 0.98rem;
      font-weight: 700;
      margin: 0;
    }
    .history-list {
      display: grid;
      gap: 10px;
    }
    .history-item {
      border: 1px solid #e6ddd3;
      background: #fcfaf7;
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 0.88rem;
    }
    .history-meta {
      font-weight: 600;
      color: #7c2d12;
      margin-bottom: 4px;
    }
    .history-snippet {
      color: #57534e;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      margin-bottom: 6px;
    }
    .history-open {
      background: #efe8e0;
      color: #1f1a17;
      padding: 5px 10px;
      font-size: 0.8rem;
      border-radius: 7px;
    }
    .footer {
      margin-top: 20px;
      text-align: center;
      font-size: 0.84rem;
      color: #78716c;
    }
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">AI Fragrance Advisor</span>
    <h1>ScentMatch AI</h1>
    <p class="subtitle">Temukan rekomendasi parfum sesuai karakter, suasana, dan aroma favoritmu</p>

    <div class="grid">
      <div>
        <label for="gender">Profil / Gender</label>
        <select id="gender">
          <option value="Unisex">Unisex</option>
          <option value="Pria">Pria</option>
          <option value="Wanita">Wanita</option>
        </select>
      </div>

      <div>
        <label for="occasion">Waktu / Suasana</label>
        <select id="occasion">
          <option value="Ngampus / Aktivitas Harian Siang Hari">Ngampus / Harian Siang Hari</option>
          <option value="Kerja / Meeting / Acara Formal">Kerja / Meeting / Formal</option>
          <option value="Hangout Malam / Kencan / Pesta">Hangout Malam / Kencan</option>
          <option value="Cuaca Panas / Outdoor / Olahraga Ringan">Cuaca Panas / Outdoor</option>
        </select>
      </div>

      <div>
        <label for="scentFamily">Keluarga Aroma</label>
        <select id="scentFamily">
          <option value="Fresh & Citrus">Fresh &amp; Citrus (Segar, Jeruk)</option>
          <option value="Woody & Warm Spicy">Woody &amp; Warm Spicy (Kayu, Amber)</option>
          <option value="Sweet & Gourmand">Sweet &amp; Gourmand (Vanilla, Manis)</option>
          <option value="Floral & Powdery">Floral &amp; Powdery (Bunga, Musk)</option>
        </select>
      </div>

      <div>
        <label for="budget">Kisaran Budget</label>
        <select id="budget">
          <option value="Terjangkau (Di bawah Rp150.000)">Di bawah Rp150.000</option>
          <option value="Menengah (Rp150.000 - Rp400.000)">Rp150.000 - Rp400.000</option>
          <option value="Premium (Di atas Rp400.000)">Di atas Rp400.000</option>
        </select>
      </div>
    </div>

    <label for="preferences">Preferensi Tambahan / Catatan</label>
    <textarea id="preferences" placeholder="Contoh: Tidak suka yang terlalu menyengat, ingin tahan lama 6-8 jam, suka kesan kalem dan bersih..."></textarea>

    <div class="btn-group">
      <button type="button" class="btn-secondary" id="sampleBtn">Isi Contoh Preferensi</button>
      <button type="button" class="btn-primary" id="submitBtn">Cari Rekomendasi Parfum</button>
    </div>

    <div id="resultBox" class="result-box"></div>

    <div class="history-section">
      <div class="history-header">
        <h2 class="history-title">Riwayat Rekomendasi Terakhir</h2>
        <button type="button" class="btn-clear" id="clearHistoryBtn">Hapus Riwayat</button>
      </div>
      <div id="historyList" class="history-list"></div>
    </div>
  </div>

  <div class="footer">Built with Flask &amp; OpenRouter AI</div>

  <script>
    const STORAGE_KEY = "scentmatch_history_v1";
    const sampleBtn = document.getElementById("sampleBtn");
    const submitBtn = document.getElementById("submitBtn");
    const clearHistoryBtn = document.getElementById("clearHistoryBtn");
    const gender = document.getElementById("gender");
    const occasion = document.getElementById("occasion");
    const scentFamily = document.getElementById("scentFamily");
    const budget = document.getElementById("budget");
    const preferences = document.getElementById("preferences");
    const resultBox = document.getElementById("resultBox");
    const historyList = document.getElementById("historyList");

    // Mengamankan teks agar tidak dibaca sebagai kode HTML
    function escapeHtml(text) {
      const div = document.createElement("div");
      div.textContent = text == null ? "" : String(text);
      return div.innerHTML;
    }

    function getHistory() {
      try {
        return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      } catch {
        return [];
      }
    }

    function saveHistory(item) {
      const current = getHistory();
      const updated = [item, ...current].slice(0, 5);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
      renderHistory();
    }

    function renderHistory() {
      const items = getHistory();
      if (!items.length) {
        historyList.innerHTML = '<div style="color:#78716c;font-size:0.88rem;">Belum ada riwayat rekomendasi tersimpan.</div>';
        return;
      }
      historyList.innerHTML = "";
      items.forEach((entry, idx) => {
        const div = document.createElement("div");
        div.className = "history-item";
        div.innerHTML = `
          <div class="history-meta">${escapeHtml(entry.gender)} • ${escapeHtml(entry.scentFamily)} • ${escapeHtml(entry.budget)}</div>
          <div class="history-snippet">${escapeHtml(entry.occasion)} — ${escapeHtml(entry.preferences || "Tanpa catatan khusus")}</div>
          <button type="button" class="history-open" data-idx="${idx}">Lihat Hasil</button>
        `;
        div.querySelector(".history-open").addEventListener("click", () => {
          resultBox.style.display = "block";
          resultBox.textContent = entry.recommendation;
          resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
        });
        historyList.appendChild(div);
      });
    }

    clearHistoryBtn.addEventListener("click", () => {
      localStorage.removeItem(STORAGE_KEY);
      renderHistory();
    });

    sampleBtn.addEventListener("click", () => {
      gender.value = "Unisex";
      occasion.value = "Hangout Malam / Kencan / Pesta";
      scentFamily.value = "Woody & Warm Spicy";
      budget.value = "Menengah (Rp150.000 - Rp400.000)";
      preferences.value = "Suka aroma hangat yang elegan, tidak bikin pusing, proyeksi sedang, dan cocok dipakai di ruangan ber-AC maupun malam hari.";
    });

    submitBtn.addEventListener("click", async () => {
      submitBtn.disabled = true;
      submitBtn.textContent = "Meracik Rekomendasi...";
      resultBox.style.display = "block";
      resultBox.textContent = "Menganalisis preferensi aroma dengan AI, mohon tunggu...";

      try {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 75000);
        const res = await fetch("/api/recommend", {
          signal: controller.signal,
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            gender: gender.value,
            occasion: occasion.value,
            scentFamily: scentFamily.value,
            budget: budget.value,
            preferences: preferences.value,
          }),
        });
        clearTimeout(timer);
        let data;
        try {
          data = await res.json();
        } catch {
          data = { error: "Server membalas dengan format tidak valid (HTTP " + res.status + "). Kemungkinan proses terlalu lama, coba klik cari lagi." };
        }
        if (data.error) {
          resultBox.textContent = "Terjadi Kesalahan:\\n" + data.error;
        } else {
          resultBox.textContent = data.recommendation;
          saveHistory({
            gender: gender.value,
            occasion: occasion.value,
            scentFamily: scentFamily.value,
            budget: budget.value,
            preferences: preferences.value.trim(),
            recommendation: data.recommendation,
          });
        }
      } catch (err) {
        resultBox.textContent = err.name === "AbortError"
          ? "Model AI terlalu lama menjawab. Coba klik cari lagi."
          : "Gagal terhubung ke server: " + err.message;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Cari Rekomendasi Parfum";
      }
    });

    renderHistory();
  </script>
</body>
</html>
"""


def build_prompt(gender: str, occasion: str, scent_family: str, budget: str, preferences: str) -> str:
    return f"""Kamu adalah fragrance stylist dan ahli parfum yang ramah serta informatif.
Berikan rekomendasi parfum dalam Bahasa Indonesia berdasarkan profil berikut:
- Profil / Gender: {gender}
- Waktu / Suasana: {occasion}
- Keluarga Aroma Utama: {scent_family}
- Kisaran Budget: {budget}
- Preferensi Tambahan: {preferences}

Sajikan jawaban secara jelas dan terstruktur dengan bagian berikut:
1. 3 Rekomendasi Parfum Terbaik (sebutkan karakter/profil aroma atau referensi tipe parfum yang sesuai dengan budget dan notes-nya, lengkap dengan Top, Middle, dan Base Notes)
2. Alasan Kecocokan dengan Suasana & Preferensi Pengguna
3. Estimasi Ketahanan & Tips Pemakaian (jumlah spray, titik semprot, dan kondisi cuaca)
4. Saran Alternatif / Layering Aroma

Jawab ringkas dan padat, maksimal sekitar 350 kata."""


# Kode status yang layak dicoba ulang (sibuk / batas sementara / gangguan server)
RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 2
REQUEST_TIMEOUT = 28  # detik per percobaan


def call_openrouter(api_key: str, prompt: str, referer: str):
    """Memanggil OpenRouter dan mencoba ulang otomatis kalau model sedang sibuk."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": referer,
        "X-Title": "ScentMatch AI",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 900,
    }

    last_resp = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            resp = requests.post(
                OPENROUTER_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT
            )
        except (requests.Timeout, requests.ConnectionError):
            if attempt == MAX_ATTEMPTS:
                raise
            time.sleep(2)
            continue

        last_resp = resp
        if resp.ok:
            # Kadang berhasil (HTTP 200) tapi isi jawaban kosong, coba lagi juga
            try:
                data = resp.json()
                content = ((data.get("choices") or [{}])[0].get("message") or {}).get("content")
                if content and content.strip():
                    return resp
            except ValueError:
                pass
        elif resp.status_code not in RETRY_STATUS:
            return resp  # error permanen (misal 401 key salah), tidak perlu diulang

        if attempt < MAX_ATTEMPTS:
            time.sleep(2 * attempt)

    return last_resp


@app.route("/")
def home():
    return HTML_PAGE, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/api/recommend", methods=["POST"])
def recommend():
    body = request.get_json(silent=True) or {}
    gender = (body.get("gender") or "Unisex").strip()
    occasion = (body.get("occasion") or "Ngampus / Aktivitas Harian Siang Hari").strip()
    scent_family = (body.get("scentFamily") or "Fresh & Citrus").strip()
    budget = (body.get("budget") or "Menengah (Rp150.000 - Rp400.000)").strip()
    preferences = (body.get("preferences") or "Tidak ada catatan khusus.").strip()

    # Ambil API key dan bersihkan dari spasi / tanda kutip yang tidak sengaja ikut
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip().strip('"').strip("'")
    if not api_key:
        return jsonify({
            "error": "OPENROUTER_API_KEY belum diatur. Isi di file .env (lokal) atau Environment Variables Vercel."
        }), 500

    prompt = build_prompt(gender, occasion, scent_family, budget, preferences)

    try:
        resp = call_openrouter(api_key, prompt, request.host_url)

        try:
            result = resp.json()
        except ValueError:
            return jsonify({"error": f"Respons OpenRouter bukan JSON valid (HTTP {resp.status_code})."}), 502

        if not resp.ok:
            error_data = result.get("error") if isinstance(result, dict) else None
            if isinstance(error_data, dict):
                err_msg = error_data.get("message") or f"Gagal memanggil model AI (HTTP {resp.status_code})."
            elif error_data:
                err_msg = str(error_data)
            else:
                err_msg = f"Gagal memanggil model AI di OpenRouter (HTTP {resp.status_code})."

            if resp.status_code == 429:
                err_msg += " (Batas pemakaian model gratis tercapai, tunggu beberapa menit lalu coba lagi.)"
            elif resp.status_code == 401:
                err_msg += " (API key salah atau sudah dihapus, buat key baru di openrouter.ai/keys.)"

            return jsonify({"error": err_msg}), resp.status_code

        choices = result.get("choices") or []
        message = choices[0].get("message", {}) if choices else {}
        output_text = (message.get("content") or "").strip() or "Tidak ada rekomendasi yang dihasilkan."

        return jsonify({"recommendation": output_text}), 200
    except requests.Timeout:
        return jsonify({"error": "Waktu tunggu ke OpenRouter habis. Coba klik cari lagi."}), 504
    except requests.ConnectionError:
        return jsonify({"error": "Tidak bisa terhubung ke OpenRouter. Cek koneksi internet kamu."}), 503
    except Exception as e:
        return jsonify({"error": f"Kesalahan server Python: {str(e)}"}), 500


# Supaya bisa dijalankan juga dengan: python api/index.py
if __name__ == "__main__":
    app.run(debug=True)