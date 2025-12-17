# GitHub Repository Setup - Email Scheduler

Volg deze stappen om een nieuwe GitHub repository aan te maken en je code te pushen.

## Stap 1: Nieuwe Repository aanmaken op GitHub

1. Ga naar https://github.com/new
2. Log in met je GitHub account
3. Vul in:
   - **Repository name**: `email-scheduler` (of een andere naam)
   - **Description**: "Email funnel systeem voor EFT met Paula nieuwsbrieven"
   - **Visibility**: Private (aanbevolen) of Public
   - **DON'T** initialiseer met README, .gitignore of licentie (we hebben die al)
4. Klik op "Create repository"

## Stap 2: Remote toevoegen en pushen

Na het aanmaken van de repository, GitHub geeft je instructies. Voer deze uit:

```bash
# Voeg de nieuwe remote toe (vervang USERNAME en REPO-NAME)
git remote add origin https://github.com/USERNAME/REPO-NAME.git

# Of met SSH (als je SSH keys hebt ingesteld):
# git remote add origin git@github.com:USERNAME/REPO-NAME.git

# Push naar GitHub
git branch -M main
git push -u origin main
```

## Stap 3: Verificatie

Ga naar je GitHub repository pagina en controleer of alle bestanden er zijn.

## Belangrijke Bestanden

De volgende bestanden zijn al gecommit:
- ✅ `app.py` - Flask backend
- ✅ `wsgi.py` - WSGI entry point
- ✅ `funnel_config.json` - Alle 13 emails
- ✅ `genereer_html_overzicht.py` - Overzicht generator
- ✅ `update_afmeld_links.py` - Link updater
- ✅ `README.md` - Project documentatie
- ✅ `.gitignore` - Git ignore regels

**Niet gecommit** (staan in `.gitignore`):
- ❌ `email_config.json` - Bevat gevoelige SMTP gegevens
- ❌ `funnel_gebruikers.json` - Gebruikers database (optioneel)

## Volgende Stappen

Na het pushen naar GitHub:

1. **Backend deployen**: Volg `DEPLOY_INSTRUCTIES.md` om de Flask app online te zetten
2. **Frontend deployen**: Volg `GITHUB_SETUP.md` voor GitHub Pages setup
3. **Links updaten**: Gebruik `update_afmeld_links.py` om de afmeldlinks te updaten naar je publieke URL

## GitHub Pages Setup (Optioneel)

Als je de afmeldpagina op GitHub Pages wilt hosten:

1. Maak een `docs` folder aan
2. Kopieer `afmeld_static.html` naar `docs/index.html`
3. Pas de `API_URL` aan naar je backend URL
4. Ga naar Repository Settings → Pages
5. Selecteer "Deploy from a branch" → "main" → "/docs"
6. Klik "Save"

Je afmeldpagina is dan beschikbaar op:
`https://USERNAME.github.io/REPO-NAME/`

## Troubleshooting

**Error: remote origin already exists**
```bash
git remote remove origin
git remote add origin https://github.com/USERNAME/REPO-NAME.git
```

**Error: failed to push**
- Controleer of je ingelogd bent: `git config --global user.name` en `git config --global user.email`
- Controleer of je de juiste rechten hebt op de repository

**Bestanden niet zichtbaar op GitHub**
- Controleer `.gitignore` - sommige bestanden worden mogelijk genegeerd
- Voeg handmatig toe: `git add -f bestandsnaam`

