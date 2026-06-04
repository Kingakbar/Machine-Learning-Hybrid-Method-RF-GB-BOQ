

import pandas as pd
import glob
import os
import re
import json
import joblib
import numpy as np
from collections import defaultdict, Counter
from datetime import datetime

from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import mean_absolute_error


# ─────────────────────────────────────────────────────────
#  KONFIGURASI
# ─────────────────────────────────────────────────────────
DATASET_PATH = "dataset/500kl/*.xlsx"
MODEL_DIR    = "model"
LOG_FILE     = "training_log.txt"

os.makedirs(MODEL_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────────
#  LOGGER
# ─────────────────────────────────────────────────────────
def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


# ─────────────────────────────────────────────────────────
#  TABEL NORMALISASI LABEL
# ─────────────────────────────────────────────────────────
KATEGORI_MAP: dict = {
    "sipil"                            : "Sipil",
    "pekerjaan sipil"                  : "Sipil",
    "pekerjaan struktur"               : "Struktur",
    "struktur"                         : "Struktur",
    "persiapan"                        : "Persiapan",
    "pekerjaan persiapan"              : "Persiapan",
    "mechanical"                       : "Mechanical",
    "pekerjaan mechanical"             : "Mechanical",
    "pekerjaan mekanikal tangki"       : "Mechanical",
    "piping"                           : "Piping",
    "pekerjaan piping"                 : "Piping",
    "pekerjaan piping & valve"         : "Piping",
    "electrical"                       : "Electrical",
    "pekerjaan electrical"             : "Electrical",
    "instrument"                       : "Instrument",
    "pekerjaan instrument"             : "Instrument",
    "pekerjaan instrumentasi"          : "Instrument",
    "finishing"                        : "Finishing",
    "pekerjaan finishing"              : "Finishing",
    "coating & finishing"              : "Finishing",
    "pekerjaan coating & finishing"    : "Finishing",
    "testing & commissioning"          : "Testing & Commissioning",
    "pekerjaan testing & commissioning": "Testing & Commissioning",
    "fire fighting system"             : "Fire Fighting",
}

SUB_KATEGORI_MAP: dict = {
    "sipil"        : "Sipil",
    "struktur"     : "Struktur",
    "persiapan"    : "Persiapan",
    "pekerjaan"    : "Persiapan",
    "mechanical"   : "Mechanical",
    "mekanikal"    : "Mechanical",
    "piping"       : "Piping",
    "electrical"   : "Electrical",
    "instrument"   : "Instrument",
    "instrumentasi": "Instrument",
    "finishing"    : "Finishing",
    "coating"      : "Finishing",
    "testing"      : "Testing & Commissioning",
    "fire fighting": "Fire Fighting",
}

MATERIAL_MAP: dict = {
    "ASTM A106"                                   : "Carbon Steel Pipe",
    "ASTM A106 Gr.B, Flange A105, Valve API 600"  : "Carbon Steel Pipe",
    "CS ASTM A106"                                : "Carbon Steel Pipe",
    "ASTM A36"                                    : "Carbon Steel Plate",
    "Carbon Steel"                                : "Carbon Steel",
    "Carbon Steel Plate"                          : "Carbon Steel Plate",
    "SA-516 Gr.70, SA-36, Electrode E7018"        : "Carbon Steel Plate",
    "SS400 Plate"                                 : "Carbon Steel Plate",
    "BJTD40"                                      : "Rebar",
    "Rebar Ø16"                                   : "Rebar",
    "Concrete K300"                               : "Concrete",
    "Concrete K350"                               : "Concrete",
    "Ready Mix K350"                              : "Concrete",
    "Beton K-350, Rebar Ø16"                      : "Concrete",
    "Epoxy Coating"                               : "Epoxy",
    "Epoxy Paint"                                 : "Epoxy",
    "Jotun / Hempel Epoxy system"                 : "Epoxy",
    "NYY Cable"                                   : "Cable & Electrical",
    "NYY Cable, MCC Panel, Earthing Rod"          : "Cable & Electrical",
    "Panel & Cable"                               : "Cable & Electrical",
    "Copper Rod"                                  : "Cable & Electrical",
    "Explosion Proof Lamp"                        : "Electrical Equipment",
    "Rosemount"                                   : "Instrument Equipment",
    "Yokogawa"                                    : "Instrument Equipment",
    "WIKA"                                        : "Instrument Equipment",
    "SS316 probe, Radar Gauge, Transmitter"       : "Instrument Equipment",
    "GI Tray"                                     : "Structural Steel",
    "Galvanized Steel"                            : "Structural Steel",
    "Steel Support"                               : "Structural Steel",
    "Gate Valve"                                  : "Valve & Piping Fittings",
    "Ductile Iron / GI pipe, Hydrant Pillar"      : "Fire Fighting Equipment",
    "Container Office"                            : "Temporary Facility",
    "Crane, Container Office, Scaffolding"        : "Temporary Facility",
    "Crane & Trailer"                             : "Heavy Equipment",
    "Heavy Equipment"                             : "Heavy Equipment",
    "Excavator"                                   : "Heavy Equipment",
    "Survey Equipment"                            : "Survey Equipment",
    "Survey Instrument"                           : "Survey Equipment",
    "Selected Soil"                               : "Civil Material",
    "Galvanized Fence"                            : "Civil Material",
    "Garnet"                                      : "Abrasive",
    "QC Equipment"                                : "Testing Equipment",
    "QC Tools"                                    : "Testing Equipment",
    "Testing Equipment"                           : "Testing Equipment",
    "Test pump, Calibration kit"                  : "Testing Equipment",
    "Commissioning Tools"                         : "Testing Equipment",
    "Water Test"                                  : "Testing Equipment",
    "Miscellaneous"                               : "Miscellaneous",
}


# ─────────────────────────────────────────────────────────
#  FUNGSI HELPER
# ─────────────────────────────────────────────────────────
def normalize_uraian(text: str) -> str:
    """Normalisasi teks Uraian Pekerjaan."""
    if not isinstance(text, str):
        return ""
    text = re.sub(r"T-\d+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bfor tank\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def normalize_kategori(val, mapping: dict) -> str:
    """Lookup lowercase → label baku; fallback ke nilai asli."""
    key = str(val).strip().lower()
    return mapping.get(key, str(val).strip())


def load_boq(path: str) -> pd.DataFrame:
    """
    Baca file BOQ Excel.
    Mencari baris header dengan kolom 'Kategori Pekerjaan' secara otomatis.
    Metadata N_TANK dan YEAR dibaca dari konten atau nama file.
    """
    raw = pd.read_excel(path, header=None)

    header_row = None
    for i in range(min(30, len(raw))):
        if "Kategori Pekerjaan" in raw.iloc[i].astype(str).tolist():
            header_row = i
            break

    if header_row is None:
        raise ValueError(f"Header 'Kategori Pekerjaan' tidak ditemukan: {path}")

    df = pd.read_excel(path, header=header_row)
    df.columns = df.columns.astype(str).str.strip()

    # ── Deteksi jumlah tangki dari data (Tank ID unik yang valid) ──
    if "Tank ID" in df.columns:
        tank_ids = df["Tank ID"].astype(str).str.strip()
        n_tank = tank_ids[tank_ids.str.match(r"^T-\d+$", na=False)].nunique()
    else:
        n_tank = 0

    # ── Fallback: baca dari nama file ──
    basename = os.path.basename(path)
    if n_tank == 0:
        m = re.search(r"(\d+)[Tt]angki", basename)
        n_tank = int(m.group(1)) if m else 1

    # ── Deteksi tahun dari nama file ──
    m_year = re.search(r"(20\d{2})", basename)
    year = int(m_year.group(1)) if m_year else 2023

    df["N_TANK"] = n_tank
    df["YEAR"]   = year

    return df


def build_features(df: pd.DataFrame, encoders: dict, fit: bool = True) -> pd.DataFrame:
    """
    Buat matriks fitur dari DataFrame BOQ.
    Jika fit=True, encoder dilatih dari data ini.
    Jika fit=False, encoder yang sudah ada dipakai (untuk inferensi).

    [FIX v2.1] Semua kolom diisi fillna("UNKNOWN" / nilai default)
               sebelum encoding agar tidak ada NaN yang masuk ke model.
    """
    feat = pd.DataFrame()

    # ── Fitur kategorikal (encode) ────────────────────────
    # [FIX] Tambah .fillna("UNKNOWN") pada semua series sebelum encode
    cat_cols = {
        "kat_norm"     : df["kat_norm"].fillna("UNKNOWN"),
        "sub_norm"     : df["sub_norm"].fillna("UNKNOWN"),
        "Satuan"       : df["Satuan"].fillna("UNKNOWN").astype(str),
        "material_norm": df["material_norm"].fillna("Miscellaneous"),
    }

    for col_name, series in cat_cols.items():
        series = series.astype(str)
        if fit:
            le = LabelEncoder()
            feat[col_name] = le.fit_transform(series)
            encoders[col_name] = le
        else:
            le = encoders[col_name]
            known = set(le.classes_)
            feat[col_name] = series.apply(
                lambda x: le.transform([x])[0] if x in known
                else len(le.classes_) - 1
            )

    # ── Fitur numerik ─────────────────────────────────────
    # [FIX] fillna eksplisit pada N_TANK, YEAR, uraian_len
    feat["N_TANK"]     = df["N_TANK"].fillna(1).astype(int)
    feat["YEAR"]       = df["YEAR"].fillna(2023).astype(int)
    feat["uraian_len"] = (
        df["uraian_norm"]
        .fillna("")
        .str.split()
        .str.len()
        .fillna(1)
        .astype(int)
    )

    # ── Flag jenis satuan ─────────────────────────────────
    # [FIX] fillna("") agar .isin() tidak menghasilkan NaN
    satuan_lower = df["Satuan"].fillna("").astype(str).str.lower()
    feat["is_global_satuan"] = satuan_lower.isin(["ls", "lot"]).astype(int)
    feat["satuan_area"]      = satuan_lower.isin(["m2", "m3"]).astype(int)
    feat["satuan_length"]    = satuan_lower.isin(["m", "inch-dia"]).astype(int)
    feat["satuan_count"]     = satuan_lower.isin(["unit", "set", "pcs", "point"]).astype(int)
    feat["satuan_weight"]    = satuan_lower.isin(["kg", "ton"]).astype(int)

    return feat


def mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    mask = y_true > 0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def impute_nan_cols(X_train: pd.DataFrame, X_test: pd.DataFrame) -> tuple:
    """
    [FIX] Safety net: jika masih ada NaN setelah build_features(),
    isi dengan median kolom dari X_train.
    """
    nan_cols = X_train.columns[X_train.isnull().any()].tolist()
    if nan_cols:
        log(f"WARNING: NaN ditemukan di kolom {nan_cols} → diisi dengan median X_train")
        for col in nan_cols:
            median_val = X_train[col].median()
            X_train[col] = X_train[col].fillna(median_val)
            X_test[col]  = X_test[col].fillna(median_val)
    nan_cols_test = X_test.columns[X_test.isnull().any()].tolist()
    if nan_cols_test:
        log(f"WARNING: NaN di X_test {nan_cols_test} → diisi 0")
        X_test = X_test.fillna(0)
    return X_train, X_test


# ─────────────────────────────────────────────────────────
#  MULAI TRAINING
# ─────────────────────────────────────────────────────────
log("=" * 70)
log("TRAINING STARTED – HYBRID BOQ ENGINE (VERSI FINAL v2.4)")
log("=" * 70)

files = glob.glob(DATASET_PATH)
if not files:
    raise RuntimeError(
        f"Dataset tidak ditemukan di '{DATASET_PATH}'. "
        "Pastikan folder dataset/500kl/ berisi file .xlsx."
    )

# ─── Muat semua file ──────────────────────────────────────
dfs: list = []
total_raw_rows = 0

for f in sorted(files):
    df_tmp = load_boq(f)
    total_raw_rows += len(df_tmp)
    df_tmp["PROJECT"] = os.path.basename(f)
    dfs.append(df_tmp)
    log(
        f"Loaded  {os.path.basename(f):50s} | "
        f"rows={len(df_tmp):4d} | "
        f"tangki={df_tmp['N_TANK'].iloc[0]} | "
        f"tahun={df_tmp['YEAR'].iloc[0]}"
    )

df = pd.concat(dfs, ignore_index=True)
log(f"TOTAL RAW ROWS : {total_raw_rows}")
log(f"TOTAL FILES    : {len(files)}")

# ─── Normalisasi label lintas proyek ──────────────────────
df["kat_norm"]      = df["Kategori Pekerjaan"].apply(lambda v: normalize_kategori(v, KATEGORI_MAP))
df["sub_norm"]      = df["Sub Kategori"].apply(lambda v: normalize_kategori(v, SUB_KATEGORI_MAP))
df["material_norm"] = df["Material Utama"].map(MATERIAL_MAP).fillna("Miscellaneous")

log(f"Kategori unik   : {df['Kategori Pekerjaan'].nunique():3d} → setelah norm: {df['kat_norm'].nunique():3d}")
log(f"Sub Kategori    : {df['Sub Kategori'].nunique():3d} → setelah norm: {df['sub_norm'].nunique():3d}")
log(f"Material Utama  : {df['Material Utama'].nunique():3d} → setelah norm: {df['material_norm'].nunique():3d}")

# ─── Cleaning ─────────────────────────────────────────────
before_clean = len(df)

df["Volume"]             = pd.to_numeric(df["Volume"], errors="coerce")
df["Jumlah Harga (Rp)"] = pd.to_numeric(df["Jumlah Harga (Rp)"], errors="coerce")

df = df[(df["Volume"] > 0) & (df["Jumlah Harga (Rp)"] > 0)].copy()
df.dropna(subset=["Uraian Pekerjaan"], inplace=True)

df["harga_satuan"] = df["Jumlah Harga (Rp)"] / df["Volume"]

# Outlier filter
df = df[(df["harga_satuan"] > 1_000) & (df["harga_satuan"] < 100_000_000)].copy()

df["uraian_norm"] = df["Uraian Pekerjaan"].apply(normalize_uraian)

# ── [FIX v2.3] Buang baris yang uraian_norm kosong (baris subtotal/total
#    yang lolos karena volume & harga valid tapi teks uraian kosong/NaN) ──
df = df[df["uraian_norm"].str.strip() != ""].copy()

# ── Pastikan N_TANK, YEAR, Satuan tidak ada NaN maupun string "nan" ──
df["N_TANK"] = pd.to_numeric(df["N_TANK"], errors="coerce") \
                 .fillna(df["N_TANK"].mode()[0]) \
                 .astype(int)
df["YEAR"]   = pd.to_numeric(df["YEAR"], errors="coerce") \
                 .fillna(df["YEAR"].mode()[0]) \
                 .astype(int)
df["Satuan"] = df["Satuan"].fillna("UNKNOWN").astype(str)
# Ganti string literal "nan" / "NaN" yang mungkin tersisa
df["Satuan"] = df["Satuan"].replace({"nan": "UNKNOWN", "NaN": "UNKNOWN", "": "UNKNOWN"})

# ── [FIX v2.4] Reset index setelah semua filtering ──────────────────────────
# pd.concat + dropna + filter membuat index tidak kontinu (mis: 0,1,...,520,522,...).
# Saat build_features() meng-assign kolom dari df ke feat, pandas align by index
# sehingga posisi yang "loncat" menghasilkan NaN. Reset index menghilangkan ini.
df = df.reset_index(drop=True)

after_clean = len(df)
log(f"Rows sebelum cleaning : {before_clean}")
log(f"Rows sesudah cleaning : {after_clean}")
log(f"Rows dihapus          : {before_clean - after_clean}")
log(
    f"Harga Satuan (Rp): "
    f"MIN={df['harga_satuan'].min():>15,.0f} | "
    f"MEDIAN={df['harga_satuan'].median():>15,.0f} | "
    f"MAX={df['harga_satuan'].max():>15,.0f}"
)
log(f"NaN tersisa di df  : {df[['N_TANK','YEAR','Satuan']].isnull().sum().to_dict()}")

# ─────────────────────────────────────────────────────────
#  BANGUN KNOWLEDGE BASE
# ─────────────────────────────────────────────────────────
knowledge = defaultdict(lambda: {
    "kategori"       : "",
    "sub_kategori"   : "",
    "satuan"         : Counter(),
    "material"       : Counter(),
    "scope_counter"  : Counter(),
    "tank_id_counter": Counter(),
    "sequence_order" : [],
    "volumes"        : [],
    "prices"         : [],
    "projects"       : set(),
})

for idx, r in df.iterrows():
    k       = r["uraian_norm"]
    satuan  = str(r.get("Satuan", "")).lower()
    tank_id = str(r.get("Tank ID", "")).strip()
    project = str(r.get("PROJECT", ""))

    knowledge[k]["kategori"]     = r["kat_norm"]
    knowledge[k]["sub_kategori"] = r["sub_norm"]
    knowledge[k]["satuan"][r["Satuan"]] += 1
    knowledge[k]["material"][r["material_norm"]] += 1
    knowledge[k]["projects"].add(project)

    if satuan in ["ls", "lot"] or tank_id in ["", "-", "nan"]:
        knowledge[k]["scope_counter"]["GLOBAL"] += 1
    else:
        knowledge[k]["scope_counter"]["PER_TANK"] += 1
        knowledge[k]["tank_id_counter"][tank_id] += 1

    knowledge[k]["sequence_order"].append(idx)
    knowledge[k]["volumes"].append(r["Volume"])
    knowledge[k]["prices"].append(r["harga_satuan"])

log(f"Knowledge items terbentuk: {len(knowledge)}")

# ─────────────────────────────────────────────────────────
#  BANGUN FITUR & ENCODE
# ─────────────────────────────────────────────────────────
encoders: dict = {}
X = build_features(df, encoders, fit=True)

# Cek NaN di seluruh X sebelum split
total_nan = X.isnull().sum().sum()
log(f"Total NaN di X setelah build_features(): {total_nan}")
if total_nan > 0:
    log("Detail NaN per kolom:")
    for col in X.columns[X.isnull().any()]:
        log(f"  {col}: {X[col].isnull().sum()} NaN")

# Log-transform target
y_vol_log = np.log1p(df["Volume"])
y_prc_log = np.log1p(df["harga_satuan"])

X_train, X_test, yvl_train, yvl_test = train_test_split(
    X, y_vol_log, test_size=0.2, random_state=42
)
_, _, ypl_train, ypl_test = train_test_split(
    X, y_prc_log, test_size=0.2, random_state=42
)

# [FIX] Safety net impute NaN sebelum training
X_train, X_test = impute_nan_cols(X_train, X_test)

log(f"Training samples : {len(X_train)}")
log(f"Testing  samples : {len(X_test)}")
log(f"Fitur digunakan  : {list(X.columns)}")

# ─────────────────────────────────────────────────────────
#  LATIH MODEL
# ─────────────────────────────────────────────────────────
log("Melatih model... (sabar sebentar)")

rf_vol = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
gb_vol = GradientBoostingRegressor(
    n_estimators=500, learning_rate=0.03,
    max_depth=5, subsample=0.8, random_state=42
)
rf_prc = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
gb_prc = GradientBoostingRegressor(
    n_estimators=500, learning_rate=0.03,
    max_depth=5, subsample=0.8, random_state=42
)

rf_vol.fit(X_train, yvl_train)
log("  rf_vol selesai")
gb_vol.fit(X_train, yvl_train)
log("  gb_vol selesai")
rf_prc.fit(X_train, ypl_train)
log("  rf_prc selesai")
gb_prc.fit(X_train, ypl_train)
log("  gb_prc selesai")

# ─────────────────────────────────────────────────────────
#  EVALUASI
# ─────────────────────────────────────────────────────────
def evaluate(name: str, y_true_log: np.ndarray, y_pred_log: np.ndarray) -> dict:
    y_true = np.expm1(y_true_log)
    y_pred = np.expm1(y_pred_log)
    mae_val  = mean_absolute_error(y_true, y_pred)
    mape_val = mape(y_true, y_pred)
    log(f"  {name:40s} | MAE={mae_val:>15,.2f} | MAPE={mape_val:>6.1f}%")
    return {"mae": mae_val, "mape": mape_val}

log("─" * 70)
log("EVALUASI MODEL (hold-out 20%)")
log("─" * 70)

pred_vol_rf  = rf_vol.predict(X_test)
pred_vol_gb  = gb_vol.predict(X_test)
pred_vol_ens = (pred_vol_rf + pred_vol_gb) / 2

log("[ VOLUME ]")
metrics_vol_rf  = evaluate("Volume – Random Forest", yvl_test.values, pred_vol_rf)
metrics_vol_gb  = evaluate("Volume – Gradient Boosting", yvl_test.values, pred_vol_gb)
metrics_vol_ens = evaluate("Volume – Ensemble (RF+GB)/2", yvl_test.values, pred_vol_ens)

pred_prc_rf  = rf_prc.predict(X_test)
pred_prc_gb  = gb_prc.predict(X_test)
pred_prc_ens = (pred_prc_rf + pred_prc_gb) / 2

log("[ HARGA SATUAN (Rp) ]")
metrics_prc_rf  = evaluate("Harga  – Random Forest", ypl_test.values, pred_prc_rf)
metrics_prc_gb  = evaluate("Harga  – Gradient Boosting", ypl_test.values, pred_prc_gb)
metrics_prc_ens = evaluate("Harga  – Ensemble (RF+GB)/2", ypl_test.values, pred_prc_ens)

# ─── 5-Fold Cross-Validation ──────────────────────────────
log("─" * 70)
log("CROSS-VALIDATION 5-FOLD (MAPE)")
log("─" * 70)

# [FIX] Impute NaN di X penuh sebelum CV
X_cv = X.copy()
nan_cols_cv = X_cv.columns[X_cv.isnull().any()].tolist()
if nan_cols_cv:
    log(f"WARNING: NaN di X untuk CV {nan_cols_cv} → diisi median")
    for col in nan_cols_cv:
        X_cv[col] = X_cv[col].fillna(X_cv[col].median())

kf = KFold(n_splits=5, shuffle=True, random_state=42)

def cv_mape(model, X_all: pd.DataFrame, y_log_all: pd.Series) -> tuple:
    mapes = []
    for tr, te in kf.split(X_all):
        model.fit(X_all.iloc[tr], y_log_all.iloc[tr])
        pred   = np.expm1(model.predict(X_all.iloc[te]))
        actual = np.expm1(y_log_all.iloc[te])
        mapes.append(mape(actual, pred))
    return float(np.mean(mapes)), float(np.std(mapes))

mean_rf_prc, std_rf_prc = cv_mape(rf_prc, X_cv, y_prc_log)
mean_gb_prc, std_gb_prc = cv_mape(gb_prc, X_cv, y_prc_log)
mean_rf_vol, std_rf_vol = cv_mape(rf_vol, X_cv, y_vol_log)
mean_gb_vol, std_gb_vol = cv_mape(gb_vol, X_cv, y_vol_log)

log(f"  Harga RF  CV-MAPE : {mean_rf_prc:.1f}% ± {std_rf_prc:.1f}%")
log(f"  Harga GB  CV-MAPE : {mean_gb_prc:.1f}% ± {std_gb_prc:.1f}%")
log(f"  Volume RF CV-MAPE : {mean_rf_vol:.1f}% ± {std_rf_vol:.1f}%")
log(f"  Volume GB CV-MAPE : {mean_gb_vol:.1f}% ± {std_gb_vol:.1f}%")

# ─────────────────────────────────────────────────────────
#  FINALISASI KNOWLEDGE BASE
# ─────────────────────────────────────────────────────────
final_knowledge: dict = {}

for uraian, d in knowledge.items():
    vol   = np.array(d["volumes"])
    price = np.array(d["prices"])
    price = price[price > 0]

    if len(price) == 0:
        continue

    if d["scope_counter"]["GLOBAL"] > d["scope_counter"]["PER_TANK"]:
        mode = "GLOBAL"
    else:
        mode = "GROUPED" if len(d["tank_id_counter"]) >= 2 else "INDIVIDUAL"

    final_knowledge[uraian] = {
        "kategori"             : d["kategori"],
        "sub_kategori"         : d["sub_kategori"],
        "application_mode"     : mode,
        "satuan_dominan"       : d["satuan"].most_common(1)[0][0],
        "material_dominan"     : d["material"].most_common(1)[0][0],
        "volume_estimate"      : float(np.median(vol)),
        "volume_p25"           : float(np.percentile(vol, 25)),
        "volume_p75"           : float(np.percentile(vol, 75)),
        "harga_satuan_estimate": float(np.median(price)),
        "harga_satuan_p25"     : float(np.percentile(price, 25)),
        "harga_satuan_p75"     : float(np.percentile(price, 75)),
        "n_samples"            : len(price),
        "n_projects"           : len(d["projects"]),
        "sequence_order"       : int(np.median(d["sequence_order"])),
    }

log(f"Knowledge items final: {len(final_knowledge)}")
log(
    f"  Coverage 1 proyek : "
    f"{sum(1 for v in final_knowledge.values() if v['n_projects']==1)} items"
)
log(
    f"  Coverage 2+ proyek: "
    f"{sum(1 for v in final_knowledge.values() if v['n_projects']>=2)} items"
)

# ─────────────────────────────────────────────────────────
#  SIMPAN SEMUA ARTEFAK
# ─────────────────────────────────────────────────────────
joblib.dump(final_knowledge, f"{MODEL_DIR}/boq_knowledge_base.pkl")
joblib.dump(encoders,        f"{MODEL_DIR}/encoders.pkl")
joblib.dump(rf_vol,          f"{MODEL_DIR}/rf_volume.pkl")
joblib.dump(gb_vol,          f"{MODEL_DIR}/gb_volume.pkl")
joblib.dump(rf_prc,          f"{MODEL_DIR}/rf_price.pkl")
joblib.dump(gb_prc,          f"{MODEL_DIR}/gb_price.pkl")

label_maps = {
    "KATEGORI_MAP"    : KATEGORI_MAP,
    "SUB_KATEGORI_MAP": SUB_KATEGORI_MAP,
    "MATERIAL_MAP"    : MATERIAL_MAP,
}
joblib.dump(label_maps, f"{MODEL_DIR}/label_maps.pkl")

metadata = {
    "method"               : "Hybrid Knowledge Base + Random Forest + Gradient Boosting",
    "version"              : "FINAL v2.4 (Index Reset Fix)",
    "domain"               : "Tangki Timbun BBM 500 kL",
    "n_tank_support"       : [2, 3],
    "total_items_knowledge": len(final_knowledge),
    "total_rows_training"  : after_clean,
    "total_files"          : len(files),
    "features_used"        : list(X.columns),
    "log_transform"        : True,
    "model_rf": {
        "n_estimators": 300,
        "max_depth"   : "unlimited",
    },
    "model_gb": {
        "n_estimators" : 500,
        "learning_rate": 0.03,
        "max_depth"    : 5,
        "subsample"    : 0.8,
    },
    "evaluation": {
        "harga_satuan_rf_mape_cv"      : f"{mean_rf_prc:.1f}%",
        "harga_satuan_gb_mape_cv"      : f"{mean_gb_prc:.1f}%",
        "harga_satuan_ens_mape_holdout": f"{metrics_prc_ens['mape']:.1f}%",
        "volume_rf_mape_cv"            : f"{mean_rf_vol:.1f}%",
        "volume_gb_mape_cv"            : f"{mean_gb_vol:.1f}%",
        "volume_ens_mape_holdout"      : f"{metrics_vol_ens['mape']:.1f}%",
    },
    "normalization": {
        "kategori_map_size"    : len(KATEGORI_MAP),
        "sub_kategori_map_size": len(SUB_KATEGORI_MAP),
        "material_map_size"    : len(MATERIAL_MAP),
    },
    "nan_fix": {
        "build_features_fillna": True,
        "safety_net_impute"    : True,
        "cv_impute"            : True,
    },
    "trained_at": datetime.now().isoformat(),
}

with open(f"{MODEL_DIR}/boq_training_metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=4, ensure_ascii=False)

log("─" * 70)
log("ARTEFAK YANG DISIMPAN:")
for fname in [
    "boq_knowledge_base.pkl",
    "encoders.pkl",
    "label_maps.pkl",
    "rf_volume.pkl",
    "gb_volume.pkl",
    "rf_price.pkl",
    "gb_price.pkl",
    "boq_training_metadata.json",
]:
    fpath = f"{MODEL_DIR}/{fname}"
    size  = os.path.getsize(fpath) / 1024
    log(f"  {fpath:45s} ({size:7.1f} KB)")

log("=" * 70)
log("TRAINING SELESAI – HYBRID BOQ ENGINE (VERSI FINAL v2.4)")
log("=" * 70)
