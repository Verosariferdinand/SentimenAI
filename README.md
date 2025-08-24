# 🧠 SentimenAI  
Aplikasi Analisis Sentimen Teks Bahasa Indonesia berbasis **Flask + SQLite** dengan metode **Hybrid (Lexicon + TextBlob)**.  

## 🚀 Fitur
- Analisis sentimen teks Bahasa Indonesia (**Positif, Negatif, Netral**)  
- Normalisasi kata slang → baku (contoh: *gk → tidak*, *anjir → anjing*)  
- Kombinasi **Lexicon-based** + **TextBlob** untuk hasil lebih akurat  
- Simpan hasil analisis ke database SQLite  
- History analisis terakhir  
- Statistik hasil analisis (jumlah & persentase)  
- Upload file CSV untuk analisis massal  
- Download hasil analisis ke CSV  
- Hapus history secara otomatis  

---

## 📂 Struktur Project
SentimenAI/ <br>
│── app.py # Backend utama Flask <br>
│── sentiment.db # Database SQLite <br>
│── requirement.txt # Dependensi Python <br>
│── README.md # Dokumentasi project <br>
│── templates/ # HTML template (Flask Jinja2) <br>
│── uploads/ # Folder upload CSV <br>

---

## ⚙️ Instalasi & Menjalankan
1. **Clone repository**
     ```bash
   git clone https://github.com/Verosariferdinand/SentimenAI.git
   cd SentimenAI
Buat virtual environment (opsional tapi disarankan)

    python -m venv venv
    source venv/bin/activate   # Linux/Mac
    venv\Scripts\activate      # Windows
  Install dependencies


    pip install -r requirement.txt
    
  Jalankan aplikasi
  
    python app.py
Aplikasi akan berjalan di:
👉 http://localhost:5000


🛠️ Tech Stack

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white"/>
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white"/>
  <img src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white"/>
</p>

---
<p align="center">
Copyright (c) 2025 Veros Ariferdinand (Vosha). All Rights Reserved. <br>
This software and associated documentation files (the "Software") are the
proprietary property of the author.  <br>
Permission requests: https://github.com/Verosariferdinand
</p>
