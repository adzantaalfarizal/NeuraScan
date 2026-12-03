"""
app.py — NeuraScan Backend API
Flask REST API untuk klasifikasi kejang pada anak + PDF report generator.
"""

import os, io, json, pickle, datetime
import numpy as np
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

# ── CORS manual ────────────────────────────────────────────────────────────────
@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"]  = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

@app.before_request
def preflight():
    from flask import request as req
    if req.method == "OPTIONS":
        from flask import Response
        r = Response()
        r.headers["Access-Control-Allow-Origin"]  = "*"
        r.headers["Access-Control-Allow-Headers"] = "Content-Type"
        r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
        return r

# ── Load artifacts ─────────────────────────────────────────────────────────────
BASE      = os.path.dirname(os.path.abspath(__file__))
MDL_PATH  = os.path.join(BASE, "model", "seizure_model.pkl")
META_PATH = os.path.join(BASE, "model", "metadata.json")

model    = None
metadata = None

def load():
    global model, metadata
    if not os.path.exists(MDL_PATH):
        raise FileNotFoundError("Jalankan: python train_model.py")
    with open(MDL_PATH,"rb") as f: model    = pickle.load(f)
    with open(META_PATH,"r",encoding="utf-8") as f: metadata = json.load(f)
    print("✓ Model & metadata dimuat.")

# ── Diagnoses ──────────────────────────────────────────────────────────────────
DIAGNOSES = {
    0: [
        {
            "name_id": "Kejang Demam Sederhana Tipikal",
            "name_en": "Simple Febrile Seizure",
            "conditions": ["fever_before","loss_of_consciousness"],
            "threshold": 1,
            "description": "Kejang yang dipicu kenaikan suhu tubuh mendadak, berlangsung <15 menit, bersifat umum (tidak fokal), dan tidak berulang dalam 24 jam. Paling sering pada anak usia 6 bulan–5 tahun. Umumnya jinak.",
            "recommendations": [
                "Baringkan anak miring agar tidak tersedak",
                "Longgarkan pakaian, beri ruang udara cukup",
                "Kompres hangat + antipiretik (parasetamol/ibuprofen) sesuai dosis",
                "Jangan memasukkan benda apapun ke mulut selama kejang",
                "Bawa ke dokter setelah kejang untuk mencari penyebab demam",
                "Konsultasikan penyediaan diazepam rektal di rumah",
            ],
        },
    ],
    1: [
        {
            "name_id": "Kejang Demam Kompleks — Fokal",
            "name_en": "Complex Febrile Seizure (Focal)",
            "conditions": ["fever_before","focal_movement","eye_deviation"],
            "threshold": 2,
            "description": "Varian kejang demam kompleks dengan gerakan fokal (satu sisi tubuh) atau deviasi mata ke satu arah. Menandakan aktivitas epileptik dari satu area otak dan memerlukan evaluasi neurologis.",
            "recommendations": [
                "Rekam video episode untuk ditunjukkan kepada dokter",
                "EEG dan MRI otak sangat dianjurkan",
                "Konsultasi neurolog anak untuk menentukan perlu tidaknya OAE",
                "Cari penyebab demam secara menyeluruh",
                "Pemantauan tumbuh kembang anak secara rutin",
            ],
        },
        {
            "name_id": "Kejang Demam Kompleks — Berulang",
            "name_en": "Complex Febrile Seizure (Recurrent)",
            "conditions": ["fever_before","recurrence_same_day"],
            "threshold": 2,
            "description": "Kejang demam yang terjadi lebih dari sekali dalam 24 jam. Memerlukan observasi ketat dan evaluasi penyebab demam lebih mendalam, termasuk kemungkinan meningitis.",
            "recommendations": [
                "Rawat inap untuk observasi dan investigasi penyebab demam",
                "Pemeriksaan darah lengkap, elektrolit, dan pungsi lumbal jika perlu",
                "EEG setelah kondisi stabil",
                "Diskusi profilaksis kejang dengan neurolog anak",
                "Edukasi orang tua tanda bahaya dan cara penanganan",
            ],
        },
        {
            "name_id": "Kejang Demam Kompleks — Durasi Panjang",
            "name_en": "Complex Febrile Seizure (Prolonged)",
            "conditions": ["fever_before","postictal_drowsy","loss_of_consciousness"],
            "threshold": 2,
            "description": "Kejang demam berlangsung ≥15 menit. Risiko epilepsi di kemudian hari lebih tinggi dibanding kejang demam sederhana.",
            "recommendations": [
                "Segera ke IGD jika kejang berlangsung >5 menit",
                "EEG untuk evaluasi aktivitas otak",
                "MRI otak jika ada defisit neurologis atau kejang fokal",
                "Diskusikan rencana tatalaksana jangka panjang dengan neurolog",
                "Pastikan diazepam rektal tersedia sebagai pertolongan pertama",
            ],
        },
    ],
    2: [
        {
            "name_id": "Kejang Epileptik Fokal Tanpa Demam",
            "name_en": "Focal Epileptic Seizure (Afebrile)",
            "conditions": ["focal_movement","eye_deviation"],
            "threshold": 1,
            "description": "Kejang tanpa demam dengan pola fokal. Sering merupakan manifestasi epilepsi dari area korteks tertentu. Perlu investigasi penyebab struktural.",
            "recommendations": [
                "Konsultasi segera ke neurolog anak",
                "EEG lengkap termasuk saat tidur",
                "MRI otak protokol epilepsi",
                "Buat catatan harian kejang (tanggal, waktu, durasi, pola)",
                "Diskusikan pemberian OAE dengan dokter spesialis",
            ],
        },
        {
            "name_id": "Kejang Epileptik Umum Tanpa Demam",
            "name_en": "Generalized Epileptic Seizure (Afebrile)",
            "conditions": ["loss_of_consciousness","tonic_clonic"],
            "threshold": 1,
            "description": "Kejang melibatkan seluruh tubuh tanpa didahului demam. Memerlukan evaluasi epilepsi komprehensif termasuk EEG dan pencitraan otak.",
            "recommendations": [
                "Segera ke IGD jika kejang berlangsung >5 menit",
                "EEG untuk identifikasi tipe epilepsi",
                "MRI atau CT otak untuk menyingkirkan penyebab struktural",
                "Evaluasi laboratorium: elektrolit, gula darah, fungsi hati & ginjal",
                "Konsultasi neurolog anak untuk rencana terapi jangka panjang",
            ],
        },
        {
            "name_id": "Kejang Tanpa Demam — Riwayat Epilepsi",
            "name_en": "Afebrile Seizure with Epilepsy History",
            "conditions": ["prior_epilepsy_diagnosis","antiepileptic_drug_use"],
            "threshold": 1,
            "description": "Kejang berulang tanpa demam pada anak dengan riwayat epilepsi atau OAE. Kemungkinan besar epilepsi yang memerlukan evaluasi terapi.",
            "recommendations": [
                "Evaluasi efektivitas dan kepatuhan terapi OAE yang ada",
                "EEG ulang untuk memantau pola aktivitas otak",
                "Tinjau kembali dosis OAE dengan neurolog anak",
                "Hindari faktor pencetus: kurang tidur, stres, cahaya berkedip",
                "Dukungan psikologis untuk anak dan keluarga",
            ],
        },
    ],
}

def pick_diagnosis(label, data):
    best, best_score = None, -1
    for dx in DIAGNOSES[label]:
        score = sum(1 for c in dx["conditions"] if data.get(c, 0) == 1)
        if score >= dx["threshold"] and score > best_score:
            best_score, best = score, dx
    return best if best else DIAGNOSES[label][0]

# ── PDF generator ──────────────────────────────────────────────────────────────
def generate_pdf_report(result_data, input_data):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, KeepTogether
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    W, H = A4
    DARK  = colors.HexColor("#0d1f3c")
    BLUE  = colors.HexColor("#1a73e8")
    CYAN  = colors.HexColor("#00b4d8")
    GREEN = colors.HexColor("#22c55e")
    RED   = colors.HexColor("#ef4444")
    AMBER = colors.HexColor("#f59e0b")
    GRAY  = colors.HexColor("#64748b")
    LIGHT = colors.HexColor("#f0f7ff")
    WHITE = colors.white

    styles = getSampleStyleSheet()

    def S(name, **kw):
        return ParagraphStyle(name, parent=styles["Normal"], **kw)

    title_s  = S("title_s",  fontSize=20, textColor=DARK,  fontName="Helvetica-Bold", spaceAfter=4)
    sub_s    = S("sub_s",    fontSize=10, textColor=GRAY,  fontName="Helvetica",      spaceAfter=2)
    h2_s     = S("h2_s",    fontSize=13, textColor=DARK,  fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=6)
    h3_s     = S("h3_s",    fontSize=11, textColor=BLUE,  fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=4)
    body_s   = S("body_s",  fontSize=9,  textColor=DARK,  fontName="Helvetica",      spaceAfter=3, leading=14)
    small_s  = S("small_s", fontSize=8,  textColor=GRAY,  fontName="Helvetica",      spaceAfter=2)
    center_s = S("center_s",fontSize=9,  textColor=DARK,  fontName="Helvetica",      alignment=TA_CENTER)
    warn_s   = S("warn_s",  fontSize=8,  textColor=RED,   fontName="Helvetica-Bold", spaceAfter=4)
    label_big= S("label_big",fontSize=16,textColor=BLUE,  fontName="Helvetica-Bold", spaceAfter=4)
    conf_s   = S("conf_s",  fontSize=12, textColor=GREEN, fontName="Helvetica-Bold", spaceAfter=2)

    pred  = result_data["prediction"]
    dx    = result_data["specific_diagnosis"]
    probs = result_data["class_probabilities"]
    metrics = result_data.get("model_metrics", {})
    now   = datetime.datetime.now().strftime("%d %B %Y, %H:%M WIB")

    label_color = {
        "Kejang Demam Sederhana": GREEN,
        "Kejang Demam Kompleks":  AMBER,
        "Kejang Tanpa Demam":     RED,
    }.get(pred["label"], BLUE)

    story = []

    # ── Header ──
    header_data = [[
        Paragraph("<b>NeuraScan</b>", S("hs", fontSize=22, textColor=WHITE, fontName="Helvetica-Bold")),
        Paragraph(
            f"<b>Laporan Hasil Diagnosis</b><br/>"
            f"<font size=9>Sistem Klasifikasi Kejang Anak Berbasis ML</font>",
            S("hr", fontSize=11, textColor=WHITE, fontName="Helvetica", alignment=TA_RIGHT)
        ),
    ]]
    ht = Table(header_data, colWidths=[8*cm, 9*cm])
    ht.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,-1), DARK),
        ("VALIGN",     (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0),(-1,-1), 14),
        ("BOTTOMPADDING",(0,0),(-1,-1),14),
        ("LEFTPADDING", (0,0),(0,0),  16),
        ("RIGHTPADDING",(1,0),(1,0),  16),
        ("ROUNDEDCORNERS",(0,0),(-1,-1),4),
    ]))
    story.append(ht)
    story.append(Spacer(1, 0.3*cm))

    meta_data = [[
        Paragraph(f"<b>Tanggal:</b> {now}", small_s),
        Paragraph(f"<b>ID Laporan:</b> NSC-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}", small_s),
        Paragraph("<b>Versi Model:</b> v2.0", small_s),
    ]]
    mt = Table(meta_data, colWidths=[6*cm, 7*cm, 4*cm])
    mt.setStyle(TableStyle([("LEFTPADDING",(0,0),(-1,-1),0),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
    story.append(mt)
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 0.3*cm))

    # ── Hasil Utama ──
    story.append(Paragraph("HASIL KLASIFIKASI", h2_s))

    result_inner = [
        [
            Paragraph("Jenis Kejang:", body_s),
            Paragraph(f"<b>{pred['label']}</b>", S("lb", fontSize=14, textColor=label_color, fontName="Helvetica-Bold")),
        ],
        [
            Paragraph("(Bahasa Inggris):", body_s),
            Paragraph(pred.get("label_en",""), body_s),
        ],
        [
            Paragraph("Confidence:", body_s),
            Paragraph(f"<b>{pred['confidence']}%</b>", conf_s),
        ],
        [
            Paragraph("Diagnosis Spesifik:", body_s),
            Paragraph(f"<b>{dx['name_id']}</b>", S("dx", fontSize=10, textColor=DARK, fontName="Helvetica-Bold")),
        ],
    ]
    rt = Table(result_inner, colWidths=[4.5*cm, 12.5*cm])
    rt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1), LIGHT),
        ("TOPPADDING",(0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",(0,0),(0,-1), 12),
        ("LEFTPADDING",(1,0),(1,-1), 8),
        ("LINEBELOW",(0,0),(-1,-2), 0.5, colors.HexColor("#dbeafe")),
        ("ROUNDEDCORNERS",(0,0),(-1,-1),4),
    ]))
    story.append(rt)
    story.append(Spacer(1, 0.4*cm))

    # Probability bars
    story.append(Paragraph("Distribusi Probabilitas:", h3_s))
    for cp in sorted(probs, key=lambda x: x["probability"], reverse=True):
        pct = cp["probability"]
        c   = GREEN if "Sederhana" in cp["label"] else AMBER if "Kompleks" in cp["label"] else RED
        bar_inner = [
            [
                Paragraph(cp["label"], S("pl", fontSize=9, textColor=DARK, fontName="Helvetica")),
                Paragraph(f"<b>{pct}%</b>", S("pp", fontSize=9, textColor=c, fontName="Helvetica-Bold", alignment=TA_RIGHT)),
            ],
            [
                Table([[""]], colWidths=[max(0.5, pct/100*14)*cm], rowHeights=[0.3*cm],
                      style=TableStyle([("BACKGROUND",(0,0),(0,0),c),("ROUNDEDCORNERS",(0,0),(-1,-1),2)])),
                "",
            ],
        ]
        bt = Table(bar_inner, colWidths=[12*cm, 5*cm])
        bt.setStyle(TableStyle([
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("LEFTPADDING",(0,0),(-1,-1),0),
            ("BOTTOMPADDING",(0,0),(-1,-1),3),
        ]))
        story.append(bt)
    story.append(Spacer(1, 0.3*cm))

    # ── Deskripsi Diagnosis ──
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("DESKRIPSI DIAGNOSIS", h2_s))
    story.append(Paragraph(dx["description"], body_s))
    story.append(Spacer(1, 0.3*cm))

    # ── Rekomendasi ──
    story.append(Paragraph("REKOMENDASI TINDAKAN", h2_s))
    rec_rows = [[
        Paragraph(f"<b>{i+1}</b>",
                  S("rn", fontSize=9, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_CENTER)),
        Paragraph(r, body_s),
    ] for i, r in enumerate(dx["recommendations"])]
    rec_t = Table(rec_rows, colWidths=[0.8*cm, 16.2*cm])
    rec_t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(0,-1), BLUE),
        ("BACKGROUND",(1,0),(1,-1), LIGHT),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("TOPPADDING",(0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",(0,0),(0,-1), 0),
        ("LEFTPADDING",(1,0),(1,-1), 10),
        ("LINEBELOW",(0,0),(-1,-2), 0.5, colors.HexColor("#dbeafe")),
    ]))
    story.append(rec_t)
    story.append(Spacer(1, 0.4*cm))

    # ── Data Input (ringkasan) — tidak terpotong antar halaman ──
    DISPLAY_FIELDS = {
        "age_months": ("Usia Anak", "bulan"),
        "temperature": ("Suhu Tubuh", "°C"),
        "fever_before": ("Didahului Demam", ""),
        "fever_duration_h": ("Lama Demam", "jam"),
        "duration_minutes": ("Durasi Kejang", "menit"),
        "focal_movement": ("Gerakan Fokal", ""),
        "recurrence_same_day": ("Berulang 24 Jam", ""),
        "loss_of_consciousness": ("Hilang Kesadaran", ""),
        "cyanosis": ("Sianosis", ""),
        "postictal_drowsy": ("Mengantuk Pasca Kejang", ""),
        "family_history_seizure": ("Riwayat Keluarga Kejang", ""),
        "prior_epilepsy_diagnosis": ("Diagnosis Epilepsi Sebelumnya", ""),
        "gcs_score": ("GCS Score", ""),
        "heart_rate_bpm": ("Denyut Jantung", "bpm"),
        "oxygen_saturation": ("Saturasi O2", "%"),
    }

    inp_rows = [["Fitur Klinis", "Nilai"]]
    for key, (lbl, unit) in DISPLAY_FIELDS.items():
        val = input_data.get(key, "-")
        if isinstance(val, float): val = f"{val:.1f}"
        if isinstance(val, int) and key in ["fever_before","focal_movement","recurrence_same_day",
                                             "loss_of_consciousness","cyanosis","postictal_drowsy",
                                             "family_history_seizure","prior_epilepsy_diagnosis"]:
            val = "Ya" if val == 1 else "Tidak"
        display = f"{val} {unit}".strip()
        inp_rows.append([lbl, display])

    inp_t = Table(inp_rows, colWidths=[9*cm, 8*cm], repeatRows=1)
    inp_t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), DARK),
        ("TEXTCOLOR",(0,0),(-1,0), WHITE),
        ("FONTNAME",(0,0),(-1,0), "Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,0), 9),
        ("BACKGROUND",(0,1),(-1,-1), LIGHT),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[LIGHT, WHITE]),
        ("FONTSIZE",(0,1),(-1,-1), 9),
        ("TOPPADDING",(0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING",(0,0),(-1,-1), 10),
        ("GRID",(0,0),(-1,-1), 0.3, colors.HexColor("#dbeafe")),
    ]))
    # KeepTogether: judul + tabel tidak terpotong halaman
    story.append(KeepTogether([
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")),
        Spacer(1, 0.2*cm),
        Paragraph("RINGKASAN DATA INPUT KLINIS", h2_s),
        inp_t,
        Spacer(1, 0.4*cm),
    ]))

    # ── Performa Model ──
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("INFORMASI MODEL MACHINE LEARNING", h2_s))
    met_rows = [
        ["Algoritma", "Voting Ensemble (Random Forest + Gradient Boosting)"],
        ["Dataset", "1200 sampel klinis sintetik × 100 fitur"],
        ["Akurasi (Test Set)", f"{metrics.get('accuracy',0)*100:.1f}%"],
        ["F1-Score (Weighted)", f"{metrics.get('f1_score',0)*100:.1f}%"],
        ["CV F1 (5-Fold)", f"{metrics.get('cv_f1_mean',0)*100:.1f}% ± {metrics.get('cv_f1_std',0)*100:.1f}%"],
    ]
    met_t = Table(met_rows, colWidths=[5*cm, 12*cm])
    met_t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(0,-1), colors.HexColor("#e8f0fe")),
        ("FONTNAME",(0,0),(0,-1), "Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1), 9),
        ("TOPPADDING",(0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING",(0,0),(-1,-1), 10),
        ("LINEBELOW",(0,0),(-1,-2), 0.3, colors.HexColor("#dbeafe")),
    ]))
    story.append(met_t)
    story.append(Spacer(1, 0.5*cm))

    # ── Disclaimer ──
    disc_inner = [[
        Paragraph(
            "<b>PERINGATAN PENTING:</b> Laporan ini adalah output dari sistem machine learning "
            "untuk keperluan skrining awal dan penelitian akademik. Hasil yang ditampilkan "
            "<b>BUKAN merupakan diagnosis medis resmi</b> dan tidak dapat menggantikan "
            "pemeriksaan langsung oleh dokter spesialis anak atau neurolog. "
            "Selalu konsultasikan kondisi anak kepada tenaga medis profesional.",
            S("disc", fontSize=8, textColor=RED, fontName="Helvetica", leading=12)
        )
    ]]
    disc_t = Table(disc_inner, colWidths=[17*cm])
    disc_t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1), colors.HexColor("#fff5f5")),
        ("LEFTPADDING",(0,0),(-1,-1), 12),
        ("RIGHTPADDING",(0,0),(-1,-1), 12),
        ("TOPPADDING",(0,0),(-1,-1), 10),
        ("BOTTOMPADDING",(0,0),(-1,-1), 10),
        ("BOX",(0,0),(-1,-1), 1, RED),
        ("ROUNDEDCORNERS",(0,0),(-1,-1), 4),
    ]))
    story.append(disc_t)

    # ── Footer ──
    story.append(Spacer(1, 0.4*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    story.append(Paragraph(
        f"NeuraScan v2.0 | Penulisan Ilmiah Universitas Gunadarma | {now}",
        S("foot", fontSize=7, textColor=GRAY, fontName="Helvetica", alignment=TA_CENTER)
    ))
    story.append(Paragraph(
        f"© {datetime.datetime.now().year} NeuraScan — Copyright oleh Adzanta Al Farizal",
        S("foot_copyright", fontSize=8, textColor=DARK, fontName="Helvetica-Bold", alignment=TA_CENTER, spaceBefore=4)
    ))

    # ── Stempel transparan (watermark diagonal) di setiap halaman ──
    def draw_watermark(canvas, doc):
        canvas.saveState()
        canvas.translate(W/2, H/2)
        canvas.rotate(30)
        # Nama besar & transparan di tengah
        canvas.setFillColor(colors.HexColor("#0d1f3c"))
        canvas.setFillAlpha(0.05)
        canvas.setFont("Helvetica-Bold", 68)
        canvas.drawCentredString(0, 0, "ADZANTA AL FARIZAL")
        # Sub-teks di bawah stempel
        canvas.setFillAlpha(0.06)
        canvas.setFont("Helvetica", 14)
        canvas.drawCentredString(0, -50, "© NeuraScan · Copyright")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_watermark, onLaterPages=draw_watermark)
    buf.seek(0)
    return buf

# ── Endpoints ──────────────────────────────────────────────────────────────────
FEATURES = None

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status":"ok","model_loaded": model is not None})

@app.route("/api/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({"error":"Model belum dimuat"}), 503

    import pandas as pd
    body = request.get_json(force=True)
    inp  = body.get("input", {})

    feats = metadata["features"]
    row = {f: float(inp.get(f, 0)) for f in feats}
    X = pd.DataFrame([row], columns=feats)

    pred_label = int(model.predict(X)[0])
    proba      = model.predict_proba(X)[0].tolist()

    label_names = {int(k):v for k,v in metadata["label_names"].items()}
    label_en    = {int(k):v for k,v in metadata["label_en"].items()}
    dx = pick_diagnosis(pred_label, inp)

    class_probs = [
        {"label_id":i,"label":label_names[i],"label_en":label_en[i],
         "probability": round(proba[i]*100, 2)}
        for i in range(len(proba))
    ]

    return jsonify({
        "prediction": {
            "label_id": pred_label,
            "label":    label_names[pred_label],
            "label_en": label_en[pred_label],
            "confidence": round(max(proba)*100, 2),
        },
        "specific_diagnosis": {
            "name_id": dx["name_id"],
            "name_en": dx["name_en"],
            "description": dx["description"],
            "recommendations": dx["recommendations"],
        },
        "class_probabilities": class_probs,
        "model_metrics": metadata["metrics"],
        "input_echo": inp,
    })

@app.route("/api/predict/pdf", methods=["POST"])
def predict_pdf():
    """Prediksi + langsung kembalikan PDF report."""
    if model is None:
        return jsonify({"error":"Model belum dimuat"}), 503

    import pandas as pd
    body = request.get_json(force=True)
    inp  = body.get("input", {})

    feats = metadata["features"]
    row = {f: float(inp.get(f, 0)) for f in feats}
    X = pd.DataFrame([row], columns=feats)

    pred_label = int(model.predict(X)[0])
    proba      = model.predict_proba(X)[0].tolist()

    label_names = {int(k):v for k,v in metadata["label_names"].items()}
    label_en    = {int(k):v for k,v in metadata["label_en"].items()}
    dx = pick_diagnosis(pred_label, inp)

    result_data = {
        "prediction": {
            "label_id": pred_label,
            "label":    label_names[pred_label],
            "label_en": label_en[pred_label],
            "confidence": round(max(proba)*100, 2),
        },
        "specific_diagnosis": {
            "name_id": dx["name_id"],
            "name_en": dx["name_en"],
            "description": dx["description"],
            "recommendations": dx["recommendations"],
        },
        "class_probabilities": [
            {"label_id":i,"label":label_names[i],"label_en":label_en[i],
             "probability": round(proba[i]*100, 2)}
            for i in range(len(proba))
        ],
        "model_metrics": metadata["metrics"],
    }

    pdf_buf = generate_pdf_report(result_data, inp)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"neurascan_hasil_{ts}.pdf",
    )

@app.route("/api/model-info", methods=["GET"])
def model_info():
    if metadata is None:
        return jsonify({"error":"Metadata tidak tersedia"}), 503
    return jsonify({
        "metrics":             metadata["metrics"],
        "feature_importances": metadata.get("feature_importances", {}),
        "confusion_matrix":    metadata.get("confusion_matrix", []),
        "label_names":         metadata["label_names"],
        "features":            metadata["features"],
        "n_features":          len(metadata["features"]),
    })

if __name__ == "__main__":
    load()
    app.run(debug=True, host="0.0.0.0", port=5000)
