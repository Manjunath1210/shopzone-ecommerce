# ShopZone – AWS DevOps Capstone Practice
Training Ecommerce application using Python Flask and SQLite.

Features: product catalogue, registration/login with hashed passwords, session cart, demo checkout, order history and `/health`.

Local run:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_PATH="$PWD/shopzone.db"
export FLASK_SECRET_KEY="local-practice-secret-change-me"
python app.py
```
Open http://localhost:5000.

Docker:
```bash
docker compose up -d --build
```
Open http://localhost:5000. Data is stored in the `shopzone_data` volume.

Training project only: checkout does not process payments. Use a strong secret and HTTPS before any real deployment.
