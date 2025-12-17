# Deploy Instructies - Afmeld Server

Dit document bevat instructies voor het online zetten van de afmeld server.

## Optie 1: PythonAnywhere (Aanbevolen - Gratis)

### Stap 1: Account aanmaken
1. Ga naar https://www.pythonanywhere.com/
2. Maak een gratis account aan

### Stap 2: Code uploaden
1. Log in op PythonAnywhere
2. Ga naar de "Files" tab
3. Upload de volgende bestanden naar je account:
   - `app.py`
   - `wsgi.py`
   - `funnel_gebruikers.json`
   - `requirements.txt`

### Stap 3: Dependencies installeren
1. Ga naar de "Tasks" tab
2. Open een Bash console
3. Voer uit: `pip3.10 install --user flask`

### Stap 4: WSGI configureren
1. Ga naar de "Web" tab
2. Klik op "Add a new web app"
3. Kies "Manual configuration"
4. Kies Python 3.10
5. Klik op "Next"
6. In het WSGI configuration file veld, voeg toe:
```python
import sys
path = '/home/jouwgebruikersnaam'
if path not in sys.path:
    sys.path.append(path)

from wsgi import app as application
```
(Vervang `jouwgebruikersnaam` met je PythonAnywhere gebruikersnaam)

### Stap 5: Reload
1. Klik op de groene "Reload" knop
2. Je app zou nu moeten werken op: `https://jouwgebruikersnaam.pythonanywhere.com`

### Stap 6: Update email links
1. Update de afmeldlinks in `funnel_config.json`:
```bash
python update_afmeld_links.py https://jouwgebruikersnaam.pythonanywhere.com/afmelden
```

## Optie 2: Heroku

### Stap 1: Heroku CLI installeren
1. Download en installeer Heroku CLI van https://devcenter.heroku.com/articles/heroku-cli

### Stap 2: Heroku account aanmaken
1. Ga naar https://www.heroku.com/
2. Maak een gratis account aan

### Stap 3: Project voorbereiden
Maak een `Procfile` bestand:
```
web: gunicorn app:app
```

Update `requirements.txt`:
```
schedule==1.2.0
flask==3.0.0
gunicorn==21.2.0
```

### Stap 4: Deployen
```bash
heroku login
heroku create jouw-app-naam
git init
git add .
git commit -m "Initial commit"
git push heroku main
```

### Stap 5: Update email links
```bash
python update_afmeld_links.py https://jouw-app-naam.herokuapp.com/afmelden
```

## Optie 3: Eigen Server (VPS)

### Stap 1: Server setup
1. Installeer Python 3 en pip op je server
2. Installeer dependencies: `pip install flask gunicorn`

### Stap 2: Code uploaden
Upload alle bestanden naar je server (bijv. via SFTP of Git)

### Stap 3: Gunicorn starten
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Stap 4: Nginx configureren (optioneel)
Voor productie gebruik je best Nginx als reverse proxy:
```nginx
server {
    listen 80;
    server_name jouw-domein.nl;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Stap 5: SSL certificaat (Let's Encrypt)
```bash
sudo certbot --nginx -d jouw-domein.nl
```

## Testen

Na het deployen, test de afmeldpagina:
1. Ga naar: `https://jouw-url.nl/afmelden`
2. Vul een test emailadres in
3. Controleer of de gebruiker is afgemeld in `funnel_gebruikers.json`

## Belangrijk

- Zorg dat `funnel_gebruikers.json` schrijfbaar is op de server
- Voor productie: gebruik HTTPS (SSL certificaat)
- Overweeg een backup systeem voor `funnel_gebruikers.json`
- Monitor de server logs voor eventuele fouten

## Troubleshooting

**Probleem: 500 Internal Server Error**
- Controleer de server logs
- Zorg dat alle dependencies geïnstalleerd zijn
- Controleer of `funnel_gebruikers.json` bestaat en schrijfbaar is

**Probleem: Afmelding werkt niet**
- Controleer of de email exact overeenkomt (case-insensitive)
- Controleer server logs voor errors
- Test de API endpoint direct: `curl -X POST https://jouw-url.nl/api/afmelden -H "Content-Type: application/json" -d '{"email":"test@example.com"}'`

