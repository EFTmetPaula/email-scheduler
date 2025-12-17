# 📧 EFT Periodieke Email Scheduler

Een automatisch systeem voor het versturen van periodieke mailings (dagelijks, wekelijks, maandelijks).

## 🚀 Installatie

### Stap 1: Installeer dependencies
```bash
pip install -r requirements.txt
```

### Stap 2: Configureer je email instellingen

Bewerk `email_config.json` met jouw gegevens:

```json
{
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "verzender_email": "jouw.email@gmail.com",
    "verzender_wachtwoord": "jouw_app_wachtwoord",
    "ontvangers": [
        "ontvanger1@example.com",
        "ontvanger2@example.com"
    ]
}
```

### Stap 3: Gmail App Wachtwoord aanmaken (voor Gmail gebruikers)

1. Ga naar je Google Account instellingen
2. Selecteer "Beveiliging"
3. Zet "Verificatie in twee stappen" aan (indien nog niet gedaan)
4. Ga naar "App-wachtwoorden"
5. Selecteer "Mail" en "Windows Computer"
6. Kopieer het gegenereerde wachtwoord naar `email_config.json`

**Andere email providers:**
- **Outlook/Hotmail**: `smtp-mail.outlook.com`, poort 587
- **Yahoo**: `smtp.mail.yahoo.com`, poort 587
- **Custom SMTP**: Vraag je email provider naar SMTP instellingen

## 📅 Schema van mailings

Het systeem verstuurt automatisch:

- **Dagelijks om 09:00**: Dagelijkse reminder
- **Elke maandag om 10:00**: Wekelijkse nieuwsbrief
- **1e dag van de maand om 14:00**: Maandelijkse update

## 💻 Gebruik

### Test of alles werkt
```bash
python email_scheduler.py test
```

### Verstuur direct een specifieke mailing
```bash
python email_scheduler.py dagelijks    # Verstuur dagelijkse reminder nu
python email_scheduler.py wekelijks    # Verstuur wekelijkse nieuwsbrief nu
python email_scheduler.py maandelijks  # Verstuur maandelijkse update nu
```

### Start de automatische scheduler
```bash
python email_scheduler.py
```

De scheduler blijft dan draaien en verstuurt automatisch emails volgens het schema.

## 🔄 Automatisch laten draaien bij opstarten (Windows)

### Optie 1: Windows Task Scheduler

1. Open "Taakplanner" (Task Scheduler)
2. Klik op "Taak maken" (Create Task)
3. **Algemeen**:
   - Naam: "EFT Email Scheduler"
   - Selecteer "Uitvoeren of de gebruiker is aangemeld of niet"
4. **Triggers**:
   - Nieuwe trigger: "Bij opstarten"
5. **Acties**:
   - Nieuwe actie: "Programma starten"
   - Programma: Pad naar Python (bijv. `C:\Python39\python.exe`)
   - Argumenten: Pad naar script (bijv. `C:\Users\paula\OneDrive\Bureaublad\eft-met-paula\email_scheduler.py`)
   - Beginnen in: Map van het script
6. Klik op OK

### Optie 2: Als achtergrondproces

Maak een bestand `start_scheduler.bat`:

```batch
@echo off
cd /d "C:\Users\paula\OneDrive\Bureaublad\eft-met-paula"
python email_scheduler.py
pause
```

Plaats dit in de Windows Opstartmap:
- Druk op `Win + R`
- Typ `shell:startup`
- Kopieer het `.bat` bestand hierheen

## ✏️ Emails aanpassen

Bewerk de volgende functies in `email_scheduler.py`:

### Dagelijkse reminder aanpassen
```python
def verstuur_dagelijkse_reminder(self):
    # Pas de inhoud aan naar wens
```

### Wekelijkse nieuwsbrief aanpassen
```python
def verstuur_wekelijkse_nieuwsbrief(self):
    # Pas de inhoud aan naar wens
```

### Maandelijkse update aanpassen
```python
def verstuur_maandelijkse_update(self):
    # Pas de inhoud aan naar wens
```

### Schema aanpassen

In de functie `start_scheduler()`:

```python
# Wijzig de tijden naar wens
schedule.every().day.at("09:00").do(self.verstuur_dagelijkse_reminder)
schedule.every().monday.at("10:00").do(self.verstuur_wekelijkse_nieuwsbrief)

# Voeg nieuwe schema's toe:
schedule.every().tuesday.at("15:00").do(je_eigen_functie)
schedule.every(2).days.at("12:00").do(andere_functie)  # Om de 2 dagen
```

## 🎨 HTML Template aanpassen

De `maak_nieuwsbrief_html()` functie genereert mooie HTML emails. Je kunt:

- Kleuren aanpassen in de `<style>` sectie
- Logo toevoegen in de header
- Footer tekst wijzigen
- Eigen CSS styling toevoegen

## 📊 Ontvangers beheren

### Ontvangers toevoegen/verwijderen

Bewerk `email_config.json`:

```json
"ontvangers": [
    "persoon1@example.com",
    "persoon2@example.com",
    "persoon3@example.com"
]
```

### Dynamische ontvangers (vanuit database)

Pas de code aan om ontvangers uit een database te halen:

```python
def haal_ontvangers_op(self):
    # Haal ontvangers op uit je database
    # Retourneer lijst met email adressen
    return ["email1@example.com", "email2@example.com"]
```

## 🛡️ Beveiliging

⚠️ **Belangrijk:**
- Deel je `email_config.json` nooit met anderen
- Voeg `email_config.json` toe aan `.gitignore` als je Git gebruikt
- Gebruik altijd app-wachtwoorden (niet je hoofdwachtwoord)
- Bewaar backups van je configuratie op een veilige plek

## 🐛 Troubleshooting

### "Authentication failed" error
- Controleer of je email en wachtwoord correct zijn
- Bij Gmail: gebruik een App-wachtwoord (geen normaal wachtwoord)
- Check of "Minder veilige apps" is ingeschakeld (voor sommige providers)

### Emails komen niet aan
- Check spam/junk folder
- Verifieer SMTP server en poort nummers
- Test eerst met `python email_scheduler.py test`

### Scheduler stopt
- Zorg dat je computer aan blijft staan
- Of gebruik een cloud server (Heroku, AWS, etc.)
- Check Windows Event Viewer voor errors

## 📈 Geavanceerde opties

### Email met bijlagen toevoegen

```python
from email.mime.base import MIMEBase
from email import encoders

# In je verstuur_email functie:
with open("bestand.pdf", "rb") as f:
    part = MIMEBase('application', 'octet-stream')
    part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', 'attachment; filename=bestand.pdf')
    msg.attach(part)
```

### Logging toevoegen

```python
import logging

logging.basicConfig(
    filename='email_scheduler.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

## 📞 Support

Voor vragen of problemen, neem contact op of bekijk de code voor meer details.

---

**Veel succes met je automatische mailings! 🎉**



