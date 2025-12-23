# Overzicht Bijwerken na Afmelding

Wanneer iemand zich afmeldt via de PythonAnywhere pagina, wordt het `funnel_gebruikers.json` bestand op de server bijgewerkt. Om deze wijzigingen te zien in je lokale overzicht, moet je het bestand synchroniseren en het overzicht opnieuw genereren.

## Methode 1: Automatische Synchronisatie (Aanbevolen)

### Stap 1: Stel API key in op PythonAnywhere

1. Log in op PythonAnywhere: https://www.pythonanywhere.com/
2. Ga naar de **Web** tab
3. Klik op **Environment variables**
4. Voeg een nieuwe variabele toe:
   - **Name**: `EXPORT_API_KEY`
   - **Value**: Kies een willekeurige geheime code (bijv. `mijn-geheime-key-123`)
5. Klik op **Save**

### Stap 2: Update app.py op PythonAnywhere

Zorg ervoor dat `app.py` op PythonAnywhere de nieuwste versie heeft met de `/api/export-gebruikers` endpoint.

### Stap 3: Synchroniseer lokaal

```bash
python sync_gebruikers.py
```

Je wordt gevraagd om:
- De API URL: `https://paulasangers.pythonanywhere.com/api/export-gebruikers`
- De API key: (de waarde die je hebt ingesteld in stap 1)

**Of gebruik direct:**
```bash
python sync_gebruikers.py https://paulasangers.pythonanywhere.com/api/export-gebruikers jouw-api-key
```

### Stap 4: Genereer het overzicht opnieuw

```bash
python update_overzicht.py
```

## Methode 2: Handmatige Synchronisatie

### Stap 1: Download het bijgewerkte bestand van PythonAnywhere

1. Log in op PythonAnywhere: https://www.pythonanywhere.com/
2. Ga naar de **Files** tab
3. Navigeer naar je project directory
4. Open `funnel_gebruikers.json`
5. Kopieer de inhoud
6. Plak deze in je lokale `funnel_gebruikers.json` bestand

**Of gebruik de PythonAnywhere console:**
```bash
# Op PythonAnywhere, in de console:
cat funnel_gebruikers.json
# Kopieer de output en plak deze in je lokale bestand
```

### Stap 2: Genereer het overzicht opnieuw

```bash
python update_overzicht.py
```

## Stap 3: Open het overzicht

Open `funnel_overzicht.html` in je browser om de bijgewerkte status te zien.

