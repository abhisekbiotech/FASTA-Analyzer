FASTA Analyzer v1.0 | Developed by Dr. Abhisek Dasgupta
Extract into a NEW folder, not over your existing Django project.
Open the extracted folder containing manage.py, type cmd in Explorer address bar.
Run: python -m pip install -r requirements.txt
Optional: set NCBI_EMAIL=your-real-email (recommended for NCBI requests)
Run: python manage.py runserver
Open http://127.0.0.1:8000/
Test accession NM_000546.6 or paste ATGCNN (length 6, GC and AT 33.33% each).
No database or migrations needed. PDF and FASTA downloads use the submitted sequence.
For Render: upload project to GitHub, use render.yaml or its build/start commands.
Set DEBUG=0, SECRET_KEY to a random secret, NCBI_EMAIL to your real contact email.
Public hosting requires request rate limiting/caching appropriate to NCBI usage policies before heavy traffic. No API key is included. Development server is local only.
