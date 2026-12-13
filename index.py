import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ScentMatch AI — Rekomendasi Parfum Berbasis AI</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      max-width: 820px;
      margin: 36px auto;
      padding: 0 16px;
      background: #f8f5f2;
      color: #1e1b18;
    }
    .card {
      background: #ffffff;
      border: 1px solid #e7dfd8;
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 8px 24px rgba(30, 27, 24, 0.05);
    }
    .badge {
      display: inline-block;
      background: #fef3c7;
      color: #92400e;
      font-size: 0.78rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      margin-bottom: 10px;
    }
    h1 { margin: 0 0 6px; font-size: 1.6rem; }
    .subtitle { color: #6b625b; margin: 0 0 22px; font-size: 0.95rem; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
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
      border: 1px solid #d6ccc2;
      border-radius: 10px;
      padding: 11px 12px;
      font-size: 0.94rem;
      font-family: inherit;
      background: #fffdfb;
      color: #1e1b18;
    }
    textarea {
      min-height: 110px;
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
      min-width: 200px;
      background: #7c2d12;
      color: #ffffff;
    }
    .btn-primary:hover { background: #63220c; }
    .btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
    .btn-secondary {
      background: #efe9e3;
      color: #292524;
    }
    .btn-secondary:hover { background: #e2d9d0; }
    .result-box {
      margin-top: 24px;
      padding: 20px;
      background: #faf7f4;
      border: 1px solid #e7dfd8;
      border-radius: 12px;
      white-space: pre-wrap;
      line-height: 1.65;
      display: none;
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
        <label for="occasion">Waktu / Suasana Pemakaian</label>
        <select id="occasion">
          <option value="Ngampus / Aktivitas Harian Siang Hari">Ngampus / Aktivitas Harian Siang Hari</option>
          <option value="Kerja / Meeting / Acara Formal">Kerja / Meeting / Acara Formal</option>
          <option value="Hangout Malam / Kencan / Pesta">Hangout Malam / Kencan / Pesta</option>
          <option value="Cuaca Panas / Outdoor / Olahraga Ringan">Cuaca Panas / Outdoor / Olahraga Ringan</option>
        </select>
      </div>

      <div>
        <label for="scentFamily">Keluarga Aroma Utama</label>
        <select id="scentFamily">
          <option value="Fresh & Citrus">Fresh &amp; Citrus (Segar, Jeruk, Aqua)</option>
          <option value="Woody & Warm Spicy">Woody &amp; Warm Spicy (Kayu, Amber, Hangat)</option>
          <option value="Sweet & Gourmand">Sweet &amp; Gourmand (Vanilla, Karamel, Cokelat)</option>
          <option value="Floral & Powdery">Floral &amp; Powdery (Bunga, Musk, Lembut)</option>
        </select>
      </div>

      <div>
        <label for="budget">Kisaran Budget</label>
        <select id="budget">
          <option value="Terjangkau (Di bawah Rp150.000)">Terjangkau (Di bawah Rp150.000)</option>
          <option value="Menengah (Rp150.000 - Rp400.000)">Menengah (Rp150.000 - Rp400.000)</option>
          <option value="Premium (Di atas Rp400.000)">Premium (Di atas Rp400.000)</option>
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
  </div>

  <div class="footer">Built with Flask &amp; OpenRouter AI</div>

  <script>
    const sampleBtn = document.getElementById("sampleBtn");
    const submitBtn = document.getElementById("submitBtn");
    const occasion = document.getElementById("occasion");
    const scentFamily = document.getElementById("scentFamily");
    const budget = document.getElementById("budget");
    const preferences = document.getElementById("preferences");
    const resultBox = document.getElementById("resultBox");

    sampleBtn.addEventListener("click", () => {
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
        const res = await fetch("/api/recommend", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            occasion: occasion.value,
            scentFamily: scentFamily.value,
            budget: budget.value,
            preferences: preferences.value,
          }),
        });
        const data = await res.json();
        resultBox.textContent = data.error ? "Terjadi Kesalahan:\\n" + data.error : data.recommendation;
      } catch (err) {
        resultBox.textContent = "Gagal terhubung ke server: " + err.message;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Cari Rekomendasi Parfum";
      }
    });
  </script>
</body>
</html>
"""

MODEL_NAME = "meta/muse-ember-1.1:free"


@app.route("/")
def home():
    return HTML_PAGE, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/api/recommend", methods=["POST"])
def recommend():
    body = request.get_json(silent=True) or {}
    occasion = (body.get("occasion") or "Ngampus / Aktivitas Harian Siang Hari").strip()
    scent_family = (body.get("scentFamily") or "Fresh & Citrus").strip()
    budget = (body.get("budget") or "Menengah (Rp150.000 - Rp400.000)").strip()
    preferences = (body.get("preferences") or "Tidak ada catatan khusus.").strip()

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        return jsonify({"error": "OPENROUTER_API_KEY belum diatur di Environment Variables Vercel."}), 500

    prompt = f"""Kamu adalah fragrance stylist dan ahli parfum yang ramah serta informatif.
Berikan rekomendasi parfum dalam Bahasa Indonesia berdasarkan profil berikut:
- Waktu / Suasana: {occasion}
- Keluarga Aroma Utama: {scent_family}
- Kisaran Budget: {budget}
- Preferensi Tambahan: {preferences}

Sajikan jawaban secara jelas dan terstruktur dengan bagian berikut:
1. 3 Rekomendasi Parfum Terbaik (sebutkan karakter/profil aroma atau referensi tipe parfum yang sesuai dengan budget dan notes-nya, lengkap dengan Top, Middle, dan Base Notes)
2. Alasan Kecocokan dengan Suasana & Preferensi Pengguna
3. Estimasi Ketahanan & Tips Pemakaian (jumlah spray, titik semprot, dan kondisi cuaca)
4. Saran Alternatif / Layering Aroma"""

    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
            },
            timeout=30,
        )
        result = resp.json()

        if not resp.ok:
            err_msg = (
                result.get("error", {}).get("message")
                if isinstance(result.get("error"), dict)
                else str(result.get("error") or "Gagal memanggil model AI di OpenRouter.")
            )
            return jsonify({"error": err_msg}), resp.status_code

        choices = result.get("choices") or []
        message = choices[0].get("message", {}) if choices else {}
        output_text = (message.get("content") or "").strip() or "Tidak ada rekomendasi yang dihasilkan."

        return jsonify({"recommendation": output_text}), 200
    except Exception as e:
        return jsonify({"error": f"Kesalahan server Python: {str(e)}"}), 500