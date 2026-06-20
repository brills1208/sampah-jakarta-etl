# Sampah Jakarta ETL

Sampah Jakarta ETL is an end-to-end data analytics and interactive dashboard application designed to monitor, analyze, and visualize waste management data across the administrative regions of DKI Jakarta, Indonesia. 

The project implements a modular ETL (Extract, Transform, Load) architecture to process raw municipal waste data and serves it through a Streamlit web interface.

---

##  Project Architecture & Directory Structure

The internal structure of the `Sampah Jakarta ETL` project is organized into modular directories separating data assets, data pipeline stages, and the frontend visualization layer:

```text
SampahJakartaPID/
│
├── data_raw/                          # Source data
│   ├── dataSIPSNKLHK.xlsx             # National Waste Management Information System data
│   ├── persentasepenanganansampah.xlsx # Waste handling efficiency metric percentages
│   ├── persentasepengelolaansampah.xlsx # General waste management strategy percentages
│   ├── persentasepengurangansampah.xlsx # Waste reduction action initiative percentages
│   └── rata-rata-volume-sampah-sungai-di-dki-jakarta-menurut-kota-administrasi-(1763287692209).xlsx
│
├── data_clean/                        # Processed data
│   ├── penanganan_clean.csv           # Normalized waste handling indicators
│   ├── pengelolaan_clean.csv          # Normalized waste management indicators
│   ├── pengurangan_clean.csv          # Normalized waste reduction indicators
│   ├── sipsn_clean.csv                # Standardized environmental registry data
│   └── sungai_clean.csv               # River waste metric data aggregated by city
│
├── src/                             
│   ├── extract.py                     # Ingest raw files
│   ├── transform.py                   # Data cleansing, type casting, and anomaly filtering
│   └── load.py                        # Relational database loading engine via ORM
│
├── dashboard_final.py                 # Streamlit Dashboard application
├── main.py                            # Pipeline script
├── requirements.txt                   
└── volumeperkecamatan.json            
