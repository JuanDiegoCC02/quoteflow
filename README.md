# QuoteFlow
## Run the backend locally
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        
# Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env            
python manage.py migrate
python manage.py test
python manage.py runserver
```

See [architecture and plan](docs/ARCHITECTURE.md).
