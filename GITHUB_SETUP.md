# GitHub Setup - Afmeld Server

Er zijn twee manieren om GitHub te gebruiken voor je afmeld server:

## Optie 1: GitHub Pages (Statische Frontend) + Backend Service

Deze optie gebruikt GitHub Pages voor de frontend en een andere service voor de backend API.

### Stap 1: Repository aanmaken
1. Maak een nieuwe repository aan op GitHub
2. Clone de repository lokaal

### Stap 2: Statische HTML pagina
1. Kopieer `afmeld_static.html` naar de `docs` folder (of `gh-pages` branch)
2. Pas de `API_URL` aan in het JavaScript naar je backend URL
3. Commit en push:
```bash
git add docs/afmeld_static.html
git commit -m "Add afmeld page"
git push origin main
```

### Stap 3: GitHub Pages activeren
1. Ga naar je repository settings
2. Scroll naar "Pages"
3. Selecteer "Deploy from a branch"
4. Kies "main" branch en "/docs" folder
5. Klik "Save"

Je afmeldpagina is nu beschikbaar op: `https://jouwgebruikersnaam.github.io/jouw-repo-naam/afmeld_static.html`

### Stap 4: Backend deployen
Deploy `app.py` naar een hosting provider zoals PythonAnywhere (zie DEPLOY_INSTRUCTIES.md)

### Stap 5: Links updaten
```bash
python update_afmeld_links.py https://jouwgebruikersnaam.github.io/jouw-repo-naam/afmeld_static.html
```

## Optie 2: GitHub als Repository + Automatische Deploy

Deze optie gebruikt GitHub om je code op te slaan en automatisch te deployen.

### Stap 1: Repository aanmaken
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/jouwgebruikersnaam/jouw-repo-naam.git
git push -u origin main
```

### Stap 2: Backend deployen naar PythonAnywhere
1. Volg de instructies in `DEPLOY_INSTRUCTIES.md` voor PythonAnywhere
2. Upload de bestanden via Git:
   - In PythonAnywhere: "Files" tab → "Open Bash console"
   - Clone je repository: `git clone https://github.com/jouwgebruikersnaam/jouw-repo-naam.git`
   - Of gebruik de "Git" tab in PythonAnywhere dashboard

### Stap 3: Automatische updates
Elke keer dat je code pusht naar GitHub, kun je handmatig pullen op PythonAnywhere:
```bash
cd jouw-repo-naam
git pull origin main
```

Of gebruik PythonAnywhere's "Git" tab voor automatische pulls.

## Bestanden structuur

```
email-scheduler/
├── app.py                    # Flask backend (voor hosting)
├── wsgi.py                   # WSGI entry point
├── afmeld_static.html        # Statische versie (voor GitHub Pages)
├── funnel_config.json        # Email configuratie
├── funnel_gebruikers.json    # Gebruikers database
├── update_afmeld_links.py    # Script om links te updaten
├── .github/
│   └── workflows/
│       └── deploy.yml        # GitHub Actions workflow (optioneel)
└── docs/                     # Voor GitHub Pages
    └── afmeld_static.html
```

## Aanbevolen Setup

**Voor productie:**
- Frontend: GitHub Pages (`afmeld_static.html`)
- Backend: PythonAnywhere (`app.py`)
- Database: `funnel_gebruikers.json` op PythonAnywhere

**Voordelen:**
- ✅ Gratis hosting voor frontend (GitHub Pages)
- ✅ Gratis hosting voor backend (PythonAnywhere free tier)
- ✅ Automatische HTTPS/SSL
- ✅ Eenvoudig te onderhouden via Git

## .gitignore

Maak een `.gitignore` bestand:
```
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv
*.log
.DS_Store
```

## Testen

1. Test de frontend: `https://jouwgebruikersnaam.github.io/jouw-repo-naam/afmeld_static.html`
2. Test de backend: `https://jouw-backend-url.nl/api/afmelden`
3. Test de volledige flow: Klik op afmeldlink in email → vul email in → controleer afmelding

## Troubleshooting

**CORS errors:**
Als je GitHub Pages frontend gebruikt met een andere backend, moet je CORS headers toevoegen aan `app.py`:
```python
from flask_cors import CORS
CORS(app)
```

**API URL niet bereikbaar:**
- Controleer of je backend server draait
- Controleer of de URL correct is in `afmeld_static.html`
- Test de API endpoint direct met curl of Postman

