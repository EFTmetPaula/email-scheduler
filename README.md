# Email Scheduler - EFT met Paula

Email funnel systeem voor het automatisch versturen van wekelijkse EFT nieuwsbrieven.

## 📋 Overzicht

Dit systeem beheert een 13-weken email funnel die automatisch emails verstuurt aan gebruikers die zich hebben aangemeld voor de EFT-app. Elke week ontvangen gebruikers een email met uitleg, oefeningen en tips over EFT (Emotional Freedom Techniques).

## ✨ Functionaliteiten

- **Automatisch email versturen**: Verstuurt emails op basis van aanmelddatum
- **Gebruikersbeheer**: Voeg gebruikers toe, bekijk overzicht, meld gebruikers af
- **Web interface**: HTML overzicht met klikbare emailtitels
- **Afmeld systeem**: Webpagina waar gebruikers zich kunnen afmelden
- **Email configuratie**: 13 volledige emails (Week 0 t/m Week 12) met HTML formatting

## 📁 Bestandsstructuur

```
email-scheduler/
├── app.py                      # Flask backend voor afmeld server
├── wsgi.py                     # WSGI entry point voor hosting
├── afmeld_static.html          # Statische HTML voor GitHub Pages
├── email_scheduler.py          # Email verzend systeem
├── genereer_html_overzicht.py  # Genereert HTML overzicht
├── update_afmeld_links.py      # Update afmeldlinks in emails
├── funnel_config.json          # Email configuratie (13 emails)
├── funnel_gebruikers.json      # Gebruikers database
├── email_config.json           # SMTP configuratie
├── oefenblad.pdf              # Bijlage voor Week 12 email
└── requirements.txt            # Python dependencies
```

## 🚀 Snelstart

### Installatie

1. Clone de repository:
```bash
git clone https://github.com/EFTmetPaula/email-scheduler.git
cd email-scheduler
```

2. Installeer dependencies:
```bash
pip install -r requirements.txt
```

3. Configureer email instellingen:
   - Bewerk `email_config.json` met je SMTP gegevens

### Gebruik

**Overzicht bekijken:**
```bash
python genereer_html_overzicht.py
```
Open `funnel_overzicht.html` in je browser.

**Emails versturen:**
```bash
python email_scheduler.py
```

**Afmeld server starten (lokaal):**
```bash
python app.py
```
Open `http://localhost:8000/afmelden` in je browser.

## 📧 Email Funnel

De funnel bestaat uit 13 emails:
- **Week 0**: Welkom Email
- **Week 1**: Dag 7 - Ontspanning
- **Week 2**: Week 2 - Slapen
- **Week 3**: Week 3 - Onrustig hoofd
- **Week 4**: Week 4 - Piekeren
- **Week 5**: Week 5 - Gespannen spieren
- **Week 6**: Week 6 - Kort lontje
- **Week 7**: Week 7 - Me-time
- **Week 8**: Week 8 - Werkdruk
- **Week 9**: Week 9 - Verwachtingen
- **Week 10**: Week 10 - Perfectionisme
- **Week 11**: Week 11 - Onzekerheid
- **Week 12**: Week 12 - Afsluiting (met bijlage)

## 🌐 Hosting

### Backend (Flask App)
De backend kan worden gehost op:
- **PythonAnywhere** (gratis tier beschikbaar)
- **Heroku**
- **Eigen VPS**

Zie `DEPLOY_INSTRUCTIES.md` voor gedetailleerde instructies.

### Frontend (Afmeld Pagina)
De afmeldpagina kan worden gehost op:
- **GitHub Pages** (gratis)
- **Eigen webserver**

Zie `GITHUB_SETUP.md` voor GitHub Pages setup.

## 📝 Configuratie

### Email Configuratie (`email_config.json`)
```json
{
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "verzender_email": "jouw@email.nl",
    "verzender_wachtwoord": "jouw_app_wachtwoord"
}
```

### Funnel Configuratie (`funnel_config.json`)
Bevat alle 13 emails met:
- Week en dag nummer
- Onderwerp
- HTML inhoud
- Bijlage informatie

## 🔒 Beveiliging

- **Gevoelige data**: `email_config.json` staat in `.gitignore`
- **Gebruikers data**: `funnel_gebruikers.json` kan optioneel in `.gitignore`
- **HTTPS**: Gebruik altijd HTTPS voor productie

## 📚 Documentatie

- `QUICK_START.md` - Snelle start gids
- `DEPLOY_INSTRUCTIES.md` - Hosting instructies
- `GITHUB_SETUP.md` - GitHub setup
- `README_EMAIL_SCHEDULER.md` - Uitgebreide documentatie

## 🤝 Bijdragen

Dit is een privé project voor EFT met Paula. Voor vragen of suggesties, neem contact op via paulasangers2@gmail.com.

## 📄 Licentie

Privé project - Alle rechten voorbehouden.

## 👤 Auteur

Paula Sangers - Coach bij spanning en stress
- Website: www.paulasangers.nl
- Email: paulasangers2@gmail.com
- Telefoon: 06-22400995
