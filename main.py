from src.extract import load_excel
from src.transform import clean_columns, handle_missing, detect_outliers
from src.load import load_to_csv, load_to_postgres

DB_URL = "postgresql://postgres:admin123@localhost:5432/PID"

print("\n=== ETL PIPELINE MULAI ===")

# === 1. EXTRACT ===
df_sipsn = load_excel("data_raw/dataSIPSNKLHK.xlsx")
df_sungai = load_excel("data_raw/rata-rata-volume-sampah-sungai-di-dki-jakarta-menurut-kota-administrasi-(1763287692209).xlsx")
df_pengurangan = load_excel("data_raw/persentasepengurangansampah.xlsx")
df_penanganan = load_excel("data_raw/persentasepenanganansampah.xlsx")
df_pengelolaan = load_excel("data_raw/persentasepengelolaansampah.xlsx")

print("✔ Data berhasil dibaca")

# === 2. TRANSFORM ===
dfs = [df_sipsn, df_sungai, df_pengurangan, df_penanganan, df_pengelolaan]
dfs = [clean_columns(x) for x in dfs]
dfs = [handle_missing(x) for x in dfs]

df_sipsn, df_sungai, df_pengurangan, df_penanganan, df_pengelolaan = dfs

print("✔ Transform selesai")

# === 3. LOAD CSV ===
load_to_csv(df_sipsn, "data_clean", "sipsn_clean.csv")
load_to_csv(df_sungai, "data_clean", "sungai_clean.csv")
load_to_csv(df_pengurangan, "data_clean", "pengurangan_clean.csv")
load_to_csv(df_penanganan, "data_clean", "penanganan_clean.csv")
load_to_csv(df_pengelolaan, "data_clean", "pengelolaan_clean.csv")

# === 4. LOAD POSTGRES ===
load_to_postgres(df_sungai,      "fact_volume_sungai",      DB_URL)
load_to_postgres(df_pengurangan, "fact_pengurangan_sampah", DB_URL)
load_to_postgres(df_penanganan,  "fact_penanganan_sampah",  DB_URL)
load_to_postgres(df_pengelolaan, "fact_pengelolaan_sampah", DB_URL)
# dan df_sipsn → raw_sipsn / fact_sipsn sesuai yang kamu pakai

print("✔ Semua dataset berhasil disimpan ke CSV dan PostgreSQL")
print("=== ETL SELESAI ===")
