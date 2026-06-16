from __future__ import annotations

from sqlalchemy.orm import Session

from .models import Company, JobPosting, TrainingCatalog, User
from .security import hash_password


def seed_database(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    recruiter = User(
        name="HR TechCorp",
        email="hr@techcorp.id",
        phone="+62 812-0000-0001",
        role="recruiter",
        password_hash=hash_password("password123"),
    )
    db.add(recruiter)
    db.flush()
    company = Company(
        user_id=recruiter.id,
        name="TechCorp Indonesia",
        industry="Teknologi Informasi",
        logo="T",
        verification_status="verified",
    )
    db.add(company)
    db.flush()

    jobs = [
        {
            "title": "Software Engineer",
            "company_name": "TechCorp Indonesia",
            "location": "Bandung, Jawa Barat",
            "salary": "Rp 10.000.000 - Rp 16.000.000",
            "type": "Full-time",
            "skills": ["React", "TypeScript", "Node.js", "SQL", "Git"],
            "description": "Mengembangkan aplikasi web modern, API integration, dan dashboard produk digital menggunakan React, TypeScript, Node.js, SQL, dan Git.",
        },
        {
            "title": "Data Analyst",
            "company_name": "Jabar Digital Insight",
            "location": "Bandung, Jawa Barat",
            "salary": "Rp 7.000.000 - Rp 12.000.000",
            "type": "Full-time",
            "skills": ["Data Analysis", "SQL", "Python", "Excel", "Power BI"],
            "description": "Menganalisis data operasional, membuat dashboard Power BI, mengolah data SQL, dan menyusun insight bisnis.",
        },
        {
            "title": "Junior AI Engineer",
            "company_name": "AI Solutions Bandung",
            "location": "Bandung, Jawa Barat",
            "salary": "Rp 9.000.000 - Rp 15.000.000",
            "type": "Full-time",
            "skills": ["Python", "Machine Learning", "Artificial Intelligence", "SQL", "TensorFlow"],
            "description": "Membangun model machine learning awal, melakukan eksperimen AI, dan mengintegrasikan pipeline data berbasis Python.",
        },
        {
            "title": "UI/UX Designer",
            "company_name": "Creative Studio Jabar",
            "location": "Bandung, Jawa Barat",
            "salary": "Rp 6.000.000 - Rp 11.000.000",
            "type": "Hybrid",
            "skills": ["UI/UX", "Figma", "User Research", "Communication"],
            "description": "Mendesain pengalaman pengguna aplikasi web dan mobile, melakukan user research, serta membuat prototype di Figma.",
        },
        {
            "title": "Cloud Support Engineer",
            "company_name": "CloudTech Nusantara",
            "location": "Bekasi, Jawa Barat",
            "salary": "Rp 8.000.000 - Rp 13.000.000",
            "type": "Full-time",
            "skills": ["Cloud Computing", "AWS", "Docker", "Linux", "Communication"],
            "description": "Memberikan dukungan teknis cloud, troubleshooting deployment Docker, dan dokumentasi solusi untuk pelanggan.",
        },
        {
            "title": "Digital Marketing Specialist",
            "company_name": "UMKM Growth Hub",
            "location": "Bogor, Jawa Barat",
            "salary": "Rp 5.000.000 - Rp 9.000.000",
            "type": "Full-time",
            "skills": ["Digital Marketing", "SEO", "Copywriting", "Data Analysis"],
            "description": "Mengelola campaign digital, SEO, copywriting, dan analisis performa marketing untuk klien UMKM.",
        },
    ]
    for item in jobs:
        db.add(JobPosting(recruiter_id=recruiter.id, company_id=company.id, status="active", **item))

    trainings = [
        {
            "title": "Belajar Dasar Pemrograman Web",
            "provider": "Dicoding",
            "category": "software_development",
            "level": "Beginner",
            "duration": "45 jam",
            "price": "Gratis",
            "rating": "4.8",
            "students": "120.000",
            "official_link": "https://www.dicoding.com/academies/list",
            "tags": ["JavaScript", "React", "HTML", "CSS"],
            "description": "Pelatihan dasar web untuk memahami HTML, CSS, JavaScript, dan fondasi frontend modern.",
        },
        {
            "title": "Data Analysis with Python",
            "provider": "DQLab",
            "category": "data_science_ai",
            "level": "Intermediate",
            "duration": "6 minggu",
            "price": "Berbayar",
            "rating": "4.7",
            "students": "35.000",
            "official_link": "https://dqlab.id/programs",
            "tags": ["Python", "Data Analysis", "SQL", "Pandas"],
            "description": "Belajar analisis data menggunakan Python, SQL, Pandas, dan visualisasi data.",
        },
        {
            "title": "Machine Learning Fundamentals",
            "provider": "Digital Talent Scholarship",
            "category": "artificial_intelligence",
            "level": "Intermediate",
            "duration": "8 minggu",
            "price": "Gratis",
            "rating": "4.6",
            "students": "18.000",
            "official_link": "https://digitalent.komdigi.go.id/",
            "tags": ["Machine Learning", "Python", "Artificial Intelligence"],
            "description": "Program pengantar machine learning, supervised learning, model evaluation, dan praktik AI.",
        },
        {
            "title": "AWS Cloud Practitioner Essentials",
            "provider": "AWS Skill Builder",
            "category": "cloud",
            "level": "Beginner",
            "duration": "2 minggu",
            "price": "Gratis",
            "rating": "4.7",
            "students": "80.000",
            "official_link": "https://skillbuilder.aws/",
            "tags": ["AWS", "Cloud Computing", "DevOps"],
            "description": "Dasar layanan AWS, cloud concepts, security, pricing, dan arsitektur cloud awal.",
        },
        {
            "title": "UI/UX Design Fundamentals",
            "provider": "MySkill",
            "category": "design",
            "level": "Beginner",
            "duration": "4 minggu",
            "price": "Berbayar",
            "rating": "4.6",
            "students": "22.000",
            "official_link": "https://myskill.id/",
            "tags": ["UI/UX", "Figma", "User Research"],
            "description": "Belajar prinsip UX, riset pengguna, wireframe, prototype, dan praktik desain Figma.",
        },
        {
            "title": "Digital Marketing Mini Course",
            "provider": "RevoU",
            "category": "digital_marketing",
            "level": "All Levels",
            "duration": "2 minggu",
            "price": "Gratis",
            "rating": "4.5",
            "students": "45.000",
            "official_link": "https://www.revou.co/",
            "tags": ["Digital Marketing", "SEO", "Copywriting", "Data Analysis"],
            "description": "Pengantar digital marketing, SEO, copywriting, campaign measurement, dan analisis performa.",
        },
    ]
    for item in trainings:
        db.add(TrainingCatalog(**item))

    db.commit()
