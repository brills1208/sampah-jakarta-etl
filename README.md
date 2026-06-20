# Sampah Jakarta ETL

Sampah Jakarta ETL is an end-to-end data analytics and interactive dashboard application designed to monitor, analyze, and visualize waste management data across the administrative regions of DKI Jakarta, Indonesia. 

The project implements a modular ETL (Extract, Transform, Load) architecture to process raw municipal waste data (including river waste and national registry datasets) and serves it through a production-ready Streamlit web interface.

---

## Project Architecture & Directory Structure

The internal structure of the `SampahJakartaPID` project is organized into modular directories separating data assets, data pipeline stages, and the frontend visualization layer:

```text
SampahJakartaPID/
│
├── data_raw/                          # Source multi-sheet spreadsheets and spatial data
│   ├── dataSIPSNKLHK.xlsx             # National Waste Management Information System data
│   ├── persentasepenanganansampah.xlsx # Waste handling efficiency metric percentages
│   ├── persentasepengelolaansampah.xlsx # General waste management strategy percentages
│   ├── persentasepengurangansampah.xlsx # Waste reduction action initiative percentages
│   └── rata-rata-volume-sampah-sungai-di-dki-jakarta-menurut-kota-administrasi-(1763287692209).xlsx
│
├── data_clean/                        # Processed, schema-validated, clean datasets
│   ├── penanganan_clean.csv           # Normalized waste handling indicators
│   ├── pengelolaan_clean.csv          # Normalized waste management indicators
│   ├── pengurangan_clean.csv          # Normalized waste reduction indicators
│   ├── sipsn_clean.csv                # Standardized environmental registry data
│   └── sungai_clean.csv               # River waste metric data aggregated by city
│
├── src/                               # Core Data Engineering Engine
│   ├── extract.py                     # Subsystem to ingest raw files from multi-sheet sources
│   ├── transform.py                   # Data cleansing, type casting, and anomaly filtering[cite: 1]
│   └── load.py                        # Relational database loading engine via ORM[cite: 1]
│
├── dashboard_final.py                 # Multi-page interactive Streamlit Dashboard application[cite: 1]
├── main.py                            # Central pipeline orchestration script[cite: 1]
├── requirements.txt                   # Explicit project dependencies manifest[cite: 1]
└── volumeperkecamatan.json            # Spatial/geospatial mapping JSON for sub-districts[cite: 1]
