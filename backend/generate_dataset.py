"""
generate_dataset.py
===================
Dataset sintetik klinis 100 fitur untuk klasifikasi kejang pada anak.

Label:
  0 = Kejang Demam Sederhana  (Simple Febrile Seizure)
  1 = Kejang Demam Kompleks   (Complex Febrile Seizure)
  2 = Kejang Tanpa Demam      (Afebrile / Non-febrile Seizure)

Referensi jurnal fitur:
  [1] Steering Committee on Quality Improvement. (2011). Febrile Seizures Guideline.
      Pediatrics, 127(2), 389-394. DOI:10.1542/peds.2010-3318
  [2] Subcommittee on Febrile Seizures. (2008). AAP Clinical Practice Guideline.
      Pediatrics, 121(6), 1281-1286. DOI:10.1542/peds.2008-0807
  [3] Natsume J. et al. (2017). Clinical Features of Febrile Seizures.
      Brain Dev, 39(1), 2-9. DOI:10.1016/j.braindev.2016.04.006
  [4] Veisani Y. et al. (2016). Risk Factors for Recurrence of Febrile Seizures.
      Iran J Child Neurology, 10(2), 9-18. PMCID: PMC4928636
  [5] Shinnar S. et al. (2012). Febrile Seizures & Epilepsy.
      Epilepsia, 53(s1), 23-27. DOI:10.1111/j.1528-1167.2012.03412.x
  [6] Berg AT. et al. (1999). Predictors of Febrile Seizure Recurrence.
      NEJM, 341(12), 851-857. DOI:10.1056/NEJM199909163411201
  [7] Waruiru C., Appleton R. (2004). Febrile Seizures: Update.
      Arch Dis Child, 89(8), 751-756. DOI:10.1136/adc.2003.028449
  [8] Offringa M. et al. (2022). Cochrane Review: Interventions for Febrile Seizures.
      Cochrane Database Syst Rev. DOI:10.1002/14651858.CD003523
"""

import os
import numpy as np
import pandas as pd

np.random.seed(42)

# ── 100 Fitur Klinis ──────────────────────────────────────────────────────────
# Kelompok A: Demografis & Riwayat (15 fitur)
# Kelompok B: Pengukuran Saat Kejang (10 fitur)
# Kelompok C: Karakteristik Kejang (20 fitur)
# Kelompok D: Gejala Ikutan (15 fitur)
# Kelompok E: Riwayat Medis & Keluarga (15 fitur)
# Kelompok F: Kondisi Penyerta / Komorbid (10 fitur)
# Kelompok G: Faktor Lingkungan & Sosial (8 fitur)
# Kelompok H: Pemeriksaan Neurologis Singkat (7 fitur)

FEATURES = [
    # === A: DEMOGRAFIS & RIWAYAT (15) ===
    "age_months",              # A01 Usia anak dalam bulan [6]
    "sex_male",                # A02 Jenis kelamin laki-laki [3]
    "birth_weight_kg",         # A03 Berat lahir (kg) [5]
    "gestational_age_weeks",   # A04 Usia gestasi (minggu) [5]
    "premature_birth",         # A05 Lahir prematur (<37 minggu) [5]
    "neonatal_complications",  # A06 Komplikasi neonatal [5]
    "breastfed_months",        # A07 Lama ASI eksklusif (bulan) [7]
    "prev_febrile_seizure",    # A08 Pernah kejang demam sebelumnya [6]
    "n_prior_seizures",        # A09 Jumlah kejang sebelumnya [6]
    "age_first_seizure_months",# A10 Usia saat kejang pertama (bulan) [6]
    "vaccination_status",      # A11 Status imunisasi lengkap [7]
    "post_vaccination_seizure",# A12 Kejang pasca vaksinasi [7]
    "developmental_milestone", # A13 Keterlambatan milestones (0=normal,1=ringan,2=berat) [3]
    "socioeconomic_score",     # A14 Skor ekonomi keluarga (1–5) [7]
    "parental_anxiety_score",  # A15 Skor kecemasan orang tua (1–10) [7]

    # === B: PENGUKURAN SAAT KEJANG (10) ===
    "temperature",             # B01 Suhu tubuh saat kejang (°C) [1]
    "heart_rate_bpm",          # B02 Denyut jantung (bpm) [2]
    "respiratory_rate",        # B03 Frekuensi napas per menit [2]
    "oxygen_saturation",       # B04 Saturasi oksigen SpO2 (%) [2]
    "blood_pressure_systolic", # B05 Tekanan darah sistolik (mmHg) [2]
    "blood_pressure_diastolic",# B06 Tekanan darah diastolik (mmHg) [2]
    "blood_glucose_mmol",      # B07 Gula darah saat kejang (mmol/L) [2]
    "sodium_meq",              # B08 Natrium serum (mEq/L) [2]
    "potassium_meq",           # B09 Kalium serum (mEq/L) [2]
    "calcium_mg",              # B10 Kalsium total (mg/dL) [2]

    # === C: KARAKTERISTIK KEJANG (20) ===
    "fever_before",            # C01 Didahului demam sebelum kejang [1]
    "fever_duration_h",        # C02 Lama demam sebelum kejang (jam) [1]
    "fever_max_temp",          # C03 Suhu puncak demam (°C) [1]
    "duration_minutes",        # C04 Durasi kejang (menit) [1]
    "onset_type",              # C05 Awitan: 0=umum, 1=fokal [1]
    "focal_movement",          # C06 Gerakan fokal satu sisi [1]
    "recurrence_same_day",     # C07 Berulang dalam 24 jam [1]
    "nocturnal_onset",         # C08 Kejang saat tidur malam [3]
    "prodromal_symptoms",      # C09 Gejala prodromal (aura/pre-ictal) [3]
    "ictal_cry",               # C10 Teriakan ictal saat awal kejang [3]
    "tonic_phase",             # C11 Fase tonik ada [3]
    "clonic_phase",            # C12 Fase klonik ada [3]
    "tonic_clonic",            # C13 Tonik-klonik bilateral [1]
    "myoclonic_jerks",         # C14 Mioklonik (sentakan singkat) [3]
    "atonic_episode",          # C15 Episode atonik (jatuh mendadak) [3]
    "absence_stare",           # C16 Tatapan kosong absans [3]
    "automatisms",             # C17 Automatisme (ngunyah, tepuk, dll.) [3]
    "versive_head",            # C18 Deviasi kepala ke satu sisi [3]
    "bilateral_symmetric",     # C19 Gerakan bilateral simetris [1]
    "prolonged_30min",         # C20 Durasi > 30 menit (status epileptikus) [1]

    # === D: GEJALA IKUTAN PERIKEJANG (15) ===
    "loss_of_consciousness",   # D01 Hilang kesadaran penuh [1]
    "eye_deviation",           # D02 Deviasi mata ke satu arah [3]
    "eye_rolling_up",          # D03 Mata mendelik ke atas [3]
    "cyanosis",                # D04 Sianosis bibir/kulit [1]
    "urinary_incontinence",    # D05 Inkontinensia urin [3]
    "fecal_incontinence",      # D06 Inkontinensia feses [3]
    "tongue_bite",             # D07 Lidah tergigit [3]
    "excessive_salivation",    # D08 Hipersalivasi [3]
    "vomiting_ictal",          # D09 Muntah saat/setelah kejang [3]
    "postictal_drowsy",        # D10 Mengantuk/lemas pasca kejang [1]
    "postictal_confusion",     # D11 Bingung pasca kejang [3]
    "postictal_weakness",      # D12 Kelemahan fokal pasca kejang (Todd) [3]
    "postictal_aphasia",       # D13 Gangguan bicara pasca kejang [3]
    "postictal_duration_min",  # D14 Lama periode pasca kejang (menit) [3]
    "headache_post",           # D15 Nyeri kepala pasca kejang [3]

    # === E: RIWAYAT MEDIS & KELUARGA (15) ===
    "family_history_seizure",  # E01 Riwayat keluarga kejang/epilepsi [6]
    "family_history_epilepsy", # E02 Riwayat keluarga epilepsi diagnosis [6]
    "parent_febrile_seizure",  # E03 Orang tua pernah kejang demam [6]
    "sibling_febrile_seizure", # E04 Saudara kandung pernah kejang demam [6]
    "family_epilepsy_degree",  # E05 Derajat kekerabatan (1=orang tua,2=kakek,3=sepupu) [6]
    "prior_epilepsy_diagnosis",# E06 Sudah diagnosis epilepsi sebelumnya [5]
    "antiepileptic_drug_use",  # E07 Sedang konsumsi OAE [5]
    "prior_eeg_abnormal",      # E08 EEG sebelumnya abnormal [5]
    "prior_mri_abnormal",      # E09 MRI kepala sebelumnya abnormal [5]
    "meningitis_history",      # E10 Riwayat meningitis/ensefalitis [2]
    "head_trauma_history",     # E11 Riwayat trauma kepala [5]
    "cerebral_palsy",          # E12 Diagnosis cerebral palsy [5]
    "intellectual_disability",  # E13 Disabilitas intelektual [5]
    "autism_spectrum",         # E14 Gangguan spektrum autisme [5]
    "chromosomal_disorder",    # E15 Kelainan kromosom [5]

    # === F: KONDISI PENYERTA (10) ===
    "upper_resp_infection",    # F01 Infeksi saluran napas atas [1]
    "otitis_media",            # F02 Otitis media [1]
    "gastroenteritis",         # F03 Gastroenteritis [2]
    "roseola_herpesv6",        # F04 Roseola / HHV-6 [7]
    "influenza",               # F05 Influenza terkonfirmasi [7]
    "covid_associated",        # F06 Terkait COVID-19 [7]
    "urinary_tract_infection", # F07 Infeksi saluran kemih [2]
    "pneumonia",               # F08 Pneumonia [2]
    "dengue_fever",            # F09 Demam dengue [7]
    "anemia",                  # F10 Anemia (Hb < 11 g/dL) [7]

    # === G: LINGKUNGAN & SOSIAL (8) ===
    "urban_residence",         # G01 Tinggal di perkotaan [7]
    "distance_hospital_km",    # G02 Jarak ke RS terdekat (km) [7]
    "prior_er_visit",          # G03 Pernah ke IGD karena kejang [7]
    "caregiver_knowledge",     # G04 Pengetahuan pengasuh (1=rendah,2=sedang,3=tinggi) [7]
    "seizure_first_aid_given", # G05 Pertolongan pertama diberikan [7]
    "diazepam_available",      # G06 Diazepam rektal tersedia di rumah [8]
    "time_to_er_min",          # G07 Waktu dari kejang ke IGD (menit) [7]
    "home_alone_during",       # G08 Anak sendirian saat kejang [7]

    # === H: PEMERIKSAAN NEUROLOGIS (7) ===
    "gcs_score",               # H01 Glasgow Coma Scale (3–15) [2]
    "pupil_reflex_normal",     # H02 Refleks pupil normal [2]
    "meningeal_signs",         # H03 Tanda meningisme [2]
    "focal_neuro_deficit",     # H04 Defisit neurologis fokal [2]
    "fontanelle_bulging",      # H05 Ubun-ubun menonjol (bayi) [2]
    "deep_tendon_reflex",      # H06 Refleks tendon dalam (0=normal,1=hiperaktif,2=hiporeaktif) [2]
    "coordination_normal",     # H07 Koordinasi normal [2]
]

assert len(FEATURES) == 100, f"Expected 100 features, got {len(FEATURES)}"

LABEL_NAMES = {
    0: "Kejang Demam Sederhana",
    1: "Kejang Demam Kompleks",
    2: "Kejang Tanpa Demam",
}


def _clamp(val, lo, hi):
    return float(max(lo, min(hi, val)))


def _rand_norm(mu, sigma, lo, hi):
    return _clamp(np.random.normal(mu, sigma), lo, hi)


def generate_samples(n_simple=500, n_complex=350, n_afebrile=350):
    rows = []

    # ── KEJANG DEMAM SEDERHANA ────────────────────────────────────────────────
    for _ in range(n_simple):
        age = int(_rand_norm(24, 12, 6, 60))
        row = {
            # A
            "age_months":               age,
            "sex_male":                 int(np.random.rand() < 0.55),
            "birth_weight_kg":          round(_rand_norm(3.2, 0.4, 2.0, 4.5), 2),
            "gestational_age_weeks":    int(_rand_norm(39, 1.5, 36, 42)),
            "premature_birth":          int(np.random.rand() < 0.08),
            "neonatal_complications":   int(np.random.rand() < 0.07),
            "breastfed_months":         int(_rand_norm(5, 2, 0, 12)),
            "prev_febrile_seizure":     int(np.random.rand() < 0.20),
            "n_prior_seizures":         int(np.random.choice([0,1,2], p=[0.75,0.18,0.07])),
            "age_first_seizure_months": age,
            "vaccination_status":       int(np.random.rand() < 0.85),
            "post_vaccination_seizure": int(np.random.rand() < 0.08),
            "developmental_milestone":  int(np.random.choice([0,1,2], p=[0.90,0.08,0.02])),
            "socioeconomic_score":      int(_rand_norm(3, 1, 1, 5)),
            "parental_anxiety_score":   int(_rand_norm(6, 2, 1, 10)),
            # B
            "temperature":              round(_rand_norm(39.2, 0.5, 38.5, 41.0), 1),
            "heart_rate_bpm":           int(_rand_norm(130, 15, 90, 180)),
            "respiratory_rate":         int(_rand_norm(28, 5, 18, 45)),
            "oxygen_saturation":        round(_rand_norm(97, 2, 88, 100), 1),
            "blood_pressure_systolic":  int(_rand_norm(95, 10, 70, 130)),
            "blood_pressure_diastolic": int(_rand_norm(60, 8, 40, 85)),
            "blood_glucose_mmol":       round(_rand_norm(4.8, 0.8, 2.5, 8.0), 1),
            "sodium_meq":               round(_rand_norm(137, 3, 130, 145), 1),
            "potassium_meq":            round(_rand_norm(4.0, 0.4, 3.0, 5.5), 1),
            "calcium_mg":               round(_rand_norm(9.5, 0.6, 8.0, 11.5), 1),
            # C
            "fever_before":             1,
            "fever_duration_h":         round(_rand_norm(8, 6, 1, 24), 1),
            "fever_max_temp":           round(_rand_norm(39.5, 0.4, 38.5, 41.2), 1),
            "duration_minutes":         round(_rand_norm(3.5, 2.0, 0.5, 14.9), 1),
            "onset_type":               0,
            "focal_movement":           int(np.random.rand() < 0.04),
            "recurrence_same_day":      int(np.random.rand() < 0.03),
            "nocturnal_onset":          int(np.random.rand() < 0.20),
            "prodromal_symptoms":       int(np.random.rand() < 0.05),
            "ictal_cry":                int(np.random.rand() < 0.30),
            "tonic_phase":              int(np.random.rand() < 0.50),
            "clonic_phase":             int(np.random.rand() < 0.60),
            "tonic_clonic":             int(np.random.rand() < 0.55),
            "myoclonic_jerks":          int(np.random.rand() < 0.05),
            "atonic_episode":           int(np.random.rand() < 0.02),
            "absence_stare":            int(np.random.rand() < 0.05),
            "automatisms":              int(np.random.rand() < 0.05),
            "versive_head":             int(np.random.rand() < 0.08),
            "bilateral_symmetric":      int(np.random.rand() < 0.70),
            "prolonged_30min":          int(np.random.rand() < 0.02),
            # D
            "loss_of_consciousness":    int(np.random.rand() < 0.70),
            "eye_deviation":            int(np.random.rand() < 0.08),
            "eye_rolling_up":           int(np.random.rand() < 0.25),
            "cyanosis":                 int(np.random.rand() < 0.15),
            "urinary_incontinence":     int(np.random.rand() < 0.10),
            "fecal_incontinence":       int(np.random.rand() < 0.03),
            "tongue_bite":              int(np.random.rand() < 0.04),
            "excessive_salivation":     int(np.random.rand() < 0.20),
            "vomiting_ictal":           int(np.random.rand() < 0.15),
            "postictal_drowsy":         int(np.random.rand() < 0.30),
            "postictal_confusion":      int(np.random.rand() < 0.20),
            "postictal_weakness":       int(np.random.rand() < 0.03),
            "postictal_aphasia":        int(np.random.rand() < 0.03),
            "postictal_duration_min":   int(_rand_norm(10, 8, 0, 60)),
            "headache_post":            int(np.random.rand() < 0.10),
            # E
            "family_history_seizure":   int(np.random.rand() < 0.30),
            "family_history_epilepsy":  int(np.random.rand() < 0.15),
            "parent_febrile_seizure":   int(np.random.rand() < 0.25),
            "sibling_febrile_seizure":  int(np.random.rand() < 0.15),
            "family_epilepsy_degree":   int(np.random.choice([0,1,2,3], p=[0.70,0.15,0.10,0.05])),
            "prior_epilepsy_diagnosis": 0,
            "antiepileptic_drug_use":   0,
            "prior_eeg_abnormal":       int(np.random.rand() < 0.05),
            "prior_mri_abnormal":       int(np.random.rand() < 0.03),
            "meningitis_history":       int(np.random.rand() < 0.02),
            "head_trauma_history":      int(np.random.rand() < 0.05),
            "cerebral_palsy":           int(np.random.rand() < 0.02),
            "intellectual_disability":  int(np.random.rand() < 0.03),
            "autism_spectrum":          int(np.random.rand() < 0.02),
            "chromosomal_disorder":     int(np.random.rand() < 0.01),
            # F
            "upper_resp_infection":     int(np.random.rand() < 0.55),
            "otitis_media":             int(np.random.rand() < 0.25),
            "gastroenteritis":          int(np.random.rand() < 0.15),
            "roseola_herpesv6":         int(np.random.rand() < 0.20),
            "influenza":                int(np.random.rand() < 0.15),
            "covid_associated":         int(np.random.rand() < 0.08),
            "urinary_tract_infection":  int(np.random.rand() < 0.10),
            "pneumonia":                int(np.random.rand() < 0.08),
            "dengue_fever":             int(np.random.rand() < 0.10),
            "anemia":                   int(np.random.rand() < 0.15),
            # G
            "urban_residence":          int(np.random.rand() < 0.60),
            "distance_hospital_km":     int(_rand_norm(12, 10, 1, 60)),
            "prior_er_visit":           int(np.random.rand() < 0.25),
            "caregiver_knowledge":      int(np.random.choice([1,2,3], p=[0.30,0.45,0.25])),
            "seizure_first_aid_given":  int(np.random.rand() < 0.55),
            "diazepam_available":       int(np.random.rand() < 0.25),
            "time_to_er_min":           int(_rand_norm(40, 25, 5, 180)),
            "home_alone_during":        int(np.random.rand() < 0.10),
            # H
            "gcs_score":                int(_rand_norm(13, 2, 10, 15)),
            "pupil_reflex_normal":      int(np.random.rand() < 0.95),
            "meningeal_signs":          int(np.random.rand() < 0.03),
            "focal_neuro_deficit":      int(np.random.rand() < 0.03),
            "fontanelle_bulging":       int(np.random.rand() < 0.03),
            "deep_tendon_reflex":       int(np.random.choice([0,1,2], p=[0.85,0.10,0.05])),
            "coordination_normal":      int(np.random.rand() < 0.95),
            "label": 0,
        }
        rows.append(row)

    # ── KEJANG DEMAM KOMPLEKS ─────────────────────────────────────────────────
    for _ in range(n_complex):
        age = int(_rand_norm(30, 15, 6, 72))
        focal = int(np.random.rand() < 0.50)
        recur = int(np.random.rand() < 0.45)
        dur_long = np.random.rand() < 0.55
        dur = round(_rand_norm(22, 10, 1.0, 60.0) if dur_long else _rand_norm(10, 4, 1.0, 60.0), 1)
        row = {
            # A
            "age_months":               age,
            "sex_male":                 int(np.random.rand() < 0.55),
            "birth_weight_kg":          round(_rand_norm(3.0, 0.5, 1.8, 4.5), 2),
            "gestational_age_weeks":    int(_rand_norm(38, 2, 34, 42)),
            "premature_birth":          int(np.random.rand() < 0.15),
            "neonatal_complications":   int(np.random.rand() < 0.15),
            "breastfed_months":         int(_rand_norm(4, 2, 0, 12)),
            "prev_febrile_seizure":     int(np.random.rand() < 0.40),
            "n_prior_seizures":         int(np.random.choice([0,1,2,3], p=[0.40,0.30,0.20,0.10])),
            "age_first_seizure_months": int(_rand_norm(max(age-6,3), 6, 3, age+1)),
            "vaccination_status":       int(np.random.rand() < 0.80),
            "post_vaccination_seizure": int(np.random.rand() < 0.10),
            "developmental_milestone":  int(np.random.choice([0,1,2], p=[0.70,0.20,0.10])),
            "socioeconomic_score":      int(_rand_norm(3, 1, 1, 5)),
            "parental_anxiety_score":   int(_rand_norm(7, 2, 1, 10)),
            # B
            "temperature":              round(_rand_norm(38.8, 0.6, 38.0, 40.5), 1),
            "heart_rate_bpm":           int(_rand_norm(140, 18, 90, 200)),
            "respiratory_rate":         int(_rand_norm(32, 6, 18, 55)),
            "oxygen_saturation":        round(_rand_norm(94, 4, 80, 100), 1),
            "blood_pressure_systolic":  int(_rand_norm(95, 12, 65, 130)),
            "blood_pressure_diastolic": int(_rand_norm(60, 10, 35, 90)),
            "blood_glucose_mmol":       round(_rand_norm(5.2, 1.2, 2.0, 10.0), 1),
            "sodium_meq":               round(_rand_norm(136, 4, 128, 148), 1),
            "potassium_meq":            round(_rand_norm(4.1, 0.5, 3.0, 6.0), 1),
            "calcium_mg":               round(_rand_norm(9.3, 0.8, 7.5, 11.5), 1),
            # C
            "fever_before":             1,
            "fever_duration_h":         round(_rand_norm(4, 3, 0.5, 12), 1),
            "fever_max_temp":           round(_rand_norm(39.0, 0.6, 38.0, 41.0), 1),
            "duration_minutes":         dur,
            "onset_type":               focal,
            "focal_movement":           focal,
            "recurrence_same_day":      recur,
            "nocturnal_onset":          int(np.random.rand() < 0.30),
            "prodromal_symptoms":       int(np.random.rand() < 0.20),
            "ictal_cry":                int(np.random.rand() < 0.35),
            "tonic_phase":              int(np.random.rand() < 0.60),
            "clonic_phase":             int(np.random.rand() < 0.65),
            "tonic_clonic":             int(np.random.rand() < 0.50),
            "myoclonic_jerks":          int(np.random.rand() < 0.20),
            "atonic_episode":           int(np.random.rand() < 0.10),
            "absence_stare":            int(np.random.rand() < 0.15),
            "automatisms":              int(np.random.rand() < 0.30),
            "versive_head":             int(np.random.rand() < 0.35),
            "bilateral_symmetric":      int(np.random.rand() < 0.45),
            "prolonged_30min":          int(dur > 30),
            # D
            "loss_of_consciousness":    int(np.random.rand() < 0.85),
            "eye_deviation":            int(np.random.rand() < 0.40),
            "eye_rolling_up":           int(np.random.rand() < 0.40),
            "cyanosis":                 int(np.random.rand() < 0.40),
            "urinary_incontinence":     int(np.random.rand() < 0.30),
            "fecal_incontinence":       int(np.random.rand() < 0.10),
            "tongue_bite":              int(np.random.rand() < 0.20),
            "excessive_salivation":     int(np.random.rand() < 0.35),
            "vomiting_ictal":           int(np.random.rand() < 0.25),
            "postictal_drowsy":         int(np.random.rand() < 0.65),
            "postictal_confusion":      int(np.random.rand() < 0.55),
            "postictal_weakness":       focal,
            "postictal_aphasia":        int(np.random.rand() < 0.20),
            "postictal_duration_min":   int(_rand_norm(25, 15, 5, 120)),
            "headache_post":            int(np.random.rand() < 0.25),
            # E
            "family_history_seizure":   int(np.random.rand() < 0.35),
            "family_history_epilepsy":  int(np.random.rand() < 0.25),
            "parent_febrile_seizure":   int(np.random.rand() < 0.30),
            "sibling_febrile_seizure":  int(np.random.rand() < 0.20),
            "family_epilepsy_degree":   int(np.random.choice([0,1,2,3], p=[0.55,0.20,0.15,0.10])),
            "prior_epilepsy_diagnosis": int(np.random.rand() < 0.10),
            "antiepileptic_drug_use":   int(np.random.rand() < 0.08),
            "prior_eeg_abnormal":       int(np.random.rand() < 0.20),
            "prior_mri_abnormal":       int(np.random.rand() < 0.10),
            "meningitis_history":       int(np.random.rand() < 0.05),
            "head_trauma_history":      int(np.random.rand() < 0.08),
            "cerebral_palsy":           int(np.random.rand() < 0.05),
            "intellectual_disability":  int(np.random.rand() < 0.08),
            "autism_spectrum":          int(np.random.rand() < 0.05),
            "chromosomal_disorder":     int(np.random.rand() < 0.03),
            # F
            "upper_resp_infection":     int(np.random.rand() < 0.45),
            "otitis_media":             int(np.random.rand() < 0.20),
            "gastroenteritis":          int(np.random.rand() < 0.15),
            "roseola_herpesv6":         int(np.random.rand() < 0.15),
            "influenza":                int(np.random.rand() < 0.12),
            "covid_associated":         int(np.random.rand() < 0.10),
            "urinary_tract_infection":  int(np.random.rand() < 0.10),
            "pneumonia":                int(np.random.rand() < 0.12),
            "dengue_fever":             int(np.random.rand() < 0.12),
            "anemia":                   int(np.random.rand() < 0.20),
            # G
            "urban_residence":          int(np.random.rand() < 0.55),
            "distance_hospital_km":     int(_rand_norm(18, 14, 1, 80)),
            "prior_er_visit":           int(np.random.rand() < 0.45),
            "caregiver_knowledge":      int(np.random.choice([1,2,3], p=[0.35,0.40,0.25])),
            "seizure_first_aid_given":  int(np.random.rand() < 0.45),
            "diazepam_available":       int(np.random.rand() < 0.35),
            "time_to_er_min":           int(_rand_norm(55, 35, 5, 240)),
            "home_alone_during":        int(np.random.rand() < 0.12),
            # H
            "gcs_score":                int(_rand_norm(11, 3, 7, 15)),
            "pupil_reflex_normal":      int(np.random.rand() < 0.88),
            "meningeal_signs":          int(np.random.rand() < 0.08),
            "focal_neuro_deficit":      focal,
            "fontanelle_bulging":       int(np.random.rand() < 0.05),
            "deep_tendon_reflex":       int(np.random.choice([0,1,2], p=[0.60,0.25,0.15])),
            "coordination_normal":      int(np.random.rand() < 0.80),
            "label": 1,
        }
        rows.append(row)

    # ── KEJANG TANPA DEMAM ────────────────────────────────────────────────────
    for _ in range(n_afebrile):
        age = int(_rand_norm(54, 30, 3, 120))
        focal = int(np.random.rand() < 0.45)
        dur = round(float(np.random.exponential(6)), 1)
        dur = _clamp(dur, 0.5, 45.0)
        row = {
            # A
            "age_months":               age,
            "sex_male":                 int(np.random.rand() < 0.55),
            "birth_weight_kg":          round(_rand_norm(3.0, 0.6, 1.5, 4.5), 2),
            "gestational_age_weeks":    int(_rand_norm(38, 2, 32, 42)),
            "premature_birth":          int(np.random.rand() < 0.18),
            "neonatal_complications":   int(np.random.rand() < 0.20),
            "breastfed_months":         int(_rand_norm(4, 3, 0, 12)),
            "prev_febrile_seizure":     int(np.random.rand() < 0.20),
            "n_prior_seizures":         int(np.random.choice([0,1,2,3,4], p=[0.35,0.25,0.20,0.12,0.08])),
            "age_first_seizure_months": int(_rand_norm(max(age-12,3), 12, 3, age+1)),
            "vaccination_status":       int(np.random.rand() < 0.75),
            "post_vaccination_seizure": int(np.random.rand() < 0.05),
            "developmental_milestone":  int(np.random.choice([0,1,2], p=[0.55,0.28,0.17])),
            "socioeconomic_score":      int(_rand_norm(3, 1, 1, 5)),
            "parental_anxiety_score":   int(_rand_norm(7, 2, 1, 10)),
            # B
            "temperature":              round(_rand_norm(36.8, 0.3, 36.0, 37.9), 1),
            "heart_rate_bpm":           int(_rand_norm(110, 20, 70, 180)),
            "respiratory_rate":         int(_rand_norm(26, 6, 14, 50)),
            "oxygen_saturation":        round(_rand_norm(96, 3, 85, 100), 1),
            "blood_pressure_systolic":  int(_rand_norm(100, 15, 65, 140)),
            "blood_pressure_diastolic": int(_rand_norm(62, 10, 35, 95)),
            "blood_glucose_mmol":       round(_rand_norm(4.9, 1.0, 2.0, 9.0), 1),
            "sodium_meq":               round(_rand_norm(138, 4, 128, 148), 1),
            "potassium_meq":            round(_rand_norm(4.0, 0.5, 3.0, 6.0), 1),
            "calcium_mg":               round(_rand_norm(9.4, 0.7, 7.5, 11.5), 1),
            # C
            "fever_before":             0,
            "fever_duration_h":         0.0,
            "fever_max_temp":           round(_rand_norm(36.8, 0.3, 36.0, 37.9), 1),
            "duration_minutes":         dur,
            "onset_type":               focal,
            "focal_movement":           focal,
            "recurrence_same_day":      int(np.random.rand() < 0.25),
            "nocturnal_onset":          int(np.random.rand() < 0.40),
            "prodromal_symptoms":       int(np.random.rand() < 0.35),
            "ictal_cry":                int(np.random.rand() < 0.30),
            "tonic_phase":              int(np.random.rand() < 0.55),
            "clonic_phase":             int(np.random.rand() < 0.55),
            "tonic_clonic":             int(np.random.rand() < 0.50),
            "myoclonic_jerks":          int(np.random.rand() < 0.30),
            "atonic_episode":           int(np.random.rand() < 0.20),
            "absence_stare":            int(np.random.rand() < 0.30),
            "automatisms":              int(np.random.rand() < 0.35),
            "versive_head":             int(np.random.rand() < 0.30),
            "bilateral_symmetric":      int(np.random.rand() < 0.50),
            "prolonged_30min":          int(dur > 30),
            # D
            "loss_of_consciousness":    int(np.random.rand() < 0.75),
            "eye_deviation":            int(np.random.rand() < 0.35),
            "eye_rolling_up":           int(np.random.rand() < 0.35),
            "cyanosis":                 int(np.random.rand() < 0.30),
            "urinary_incontinence":     int(np.random.rand() < 0.25),
            "fecal_incontinence":       int(np.random.rand() < 0.08),
            "tongue_bite":              int(np.random.rand() < 0.18),
            "excessive_salivation":     int(np.random.rand() < 0.30),
            "vomiting_ictal":           int(np.random.rand() < 0.15),
            "postictal_drowsy":         int(np.random.rand() < 0.55),
            "postictal_confusion":      int(np.random.rand() < 0.50),
            "postictal_weakness":       focal,
            "postictal_aphasia":        int(np.random.rand() < 0.20),
            "postictal_duration_min":   int(_rand_norm(20, 15, 0, 120)),
            "headache_post":            int(np.random.rand() < 0.30),
            # E
            "family_history_seizure":   int(np.random.rand() < 0.40),
            "family_history_epilepsy":  int(np.random.rand() < 0.35),
            "parent_febrile_seizure":   int(np.random.rand() < 0.20),
            "sibling_febrile_seizure":  int(np.random.rand() < 0.18),
            "family_epilepsy_degree":   int(np.random.choice([0,1,2,3], p=[0.45,0.25,0.18,0.12])),
            "prior_epilepsy_diagnosis": int(np.random.rand() < 0.45),
            "antiepileptic_drug_use":   int(np.random.rand() < 0.40),
            "prior_eeg_abnormal":       int(np.random.rand() < 0.45),
            "prior_mri_abnormal":       int(np.random.rand() < 0.25),
            "meningitis_history":       int(np.random.rand() < 0.08),
            "head_trauma_history":      int(np.random.rand() < 0.12),
            "cerebral_palsy":           int(np.random.rand() < 0.10),
            "intellectual_disability":  int(np.random.rand() < 0.15),
            "autism_spectrum":          int(np.random.rand() < 0.08),
            "chromosomal_disorder":     int(np.random.rand() < 0.05),
            # F
            "upper_resp_infection":     int(np.random.rand() < 0.20),
            "otitis_media":             int(np.random.rand() < 0.10),
            "gastroenteritis":          int(np.random.rand() < 0.10),
            "roseola_herpesv6":         int(np.random.rand() < 0.05),
            "influenza":                int(np.random.rand() < 0.08),
            "covid_associated":         int(np.random.rand() < 0.08),
            "urinary_tract_infection":  int(np.random.rand() < 0.08),
            "pneumonia":                int(np.random.rand() < 0.06),
            "dengue_fever":             int(np.random.rand() < 0.06),
            "anemia":                   int(np.random.rand() < 0.20),
            # G
            "urban_residence":          int(np.random.rand() < 0.55),
            "distance_hospital_km":     int(_rand_norm(15, 12, 1, 70)),
            "prior_er_visit":           int(np.random.rand() < 0.55),
            "caregiver_knowledge":      int(np.random.choice([1,2,3], p=[0.25,0.45,0.30])),
            "seizure_first_aid_given":  int(np.random.rand() < 0.55),
            "diazepam_available":       int(np.random.rand() < 0.45),
            "time_to_er_min":           int(_rand_norm(45, 30, 5, 200)),
            "home_alone_during":        int(np.random.rand() < 0.10),
            # H
            "gcs_score":                int(_rand_norm(12, 3, 7, 15)),
            "pupil_reflex_normal":      int(np.random.rand() < 0.88),
            "meningeal_signs":          int(np.random.rand() < 0.05),
            "focal_neuro_deficit":      focal,
            "fontanelle_bulging":       0,
            "deep_tendon_reflex":       int(np.random.choice([0,1,2], p=[0.55,0.28,0.17])),
            "coordination_normal":      int(np.random.rand() < 0.78),
            "label": 2,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    return df


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_samples()
    df.to_csv("data/seizure_dataset.csv", index=False)
    print(f"Dataset berhasil dibuat: {len(df)} baris × {len(FEATURES)} fitur")
    print(df["label"].value_counts().sort_index())
