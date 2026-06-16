# SkillConnect 4.0 Backend AI/RAG MVP

Backend ini mengimplementasikan MVP sesuai PRD:

- FastAPI REST API
- Auth job seeker dan recruiter
- Password hashing
- Role-based access dasar
- Profil pengguna dan CV PDF
- Lowongan hanya dibuat oleh recruiter/perusahaan
- Job matching score dalam persentase dan kategori
- Skill gap analysis
- Rekomendasi pelatihan berbasis gap
- Dashboard recruiter dan analytics dasar

Default database lokal memakai SQLite agar mudah dijalankan. Untuk MySQL, set `DATABASE_URL`:

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/skillconnect
```

## Menjalankan

```powershell
cd SkillConnect4.0BackendAI_RAG
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Saat startup, backend akan membuat tabel dan seed data awal jika database masih kosong.

Dokumentasi API:

```text
http://127.0.0.1:8000/docs
```

## Import Dataset Scraping

Dataset scraping yang sudah ada dapat dibersihkan, dimasukkan ke database backend, dan diindex ke ChromaDB:

```powershell
cd SkillConnect4.0BackendAI_RAG
python scripts\import_scraped_data.py --update-existing
```

Output saat ini:

- 16 lowongan bersih dari 96 raw rows setelah filter pilot Jawa Barat
- 47 pelatihan bersih dari 127 raw rows
- total database setelah import: 37 lowongan, 22 lowongan aktif, dan 53 pelatihan
- vector index dibangun dari isi database backend agar ID vector cocok dengan ID database

Jika storage lokal sempit, gunakan fallback TF-IDF:

```powershell
python scripts\import_scraped_data.py --update-existing --no-chroma
```

Feedback dari user/recruiter dapat diekspor sebagai label ML:

```powershell
python scripts\export_feedback_labels.py
```
