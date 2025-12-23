"""
EFT Periodieke Mailing Systeem
Verstuurt automatisch emails op basis van een ingesteld schema
"""

import smtplib
import schedule
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import json
import os


class EmailScheduler:
    def __init__(self, config_file='email_config.json'):
        """Initialiseer de email scheduler"""
        self.config_file = config_file
        self.config = self.laad_configuratie()

    def laad_funnel_gebruikers(self, gebruikers_file="funnel_gebruikers.json"):
        """Laad funnel gebruikers uit JSON (dict met 'gebruikers' of list)."""
        if not os.path.exists(gebruikers_file):
            return []

        with open(gebruikers_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict) and "gebruikers" in data and isinstance(data["gebruikers"], list):
            return data["gebruikers"]
        if isinstance(data, list):
            return data
        return []

    def haal_ontvangers_op(self):
        """
        Bepaal ontvangers, met respect voor afmeldingen.

        Regels:
        - Als `funnel_gebruikers.json` bestaat en `email_config.json["ontvangers"]` leeg is:
          verstuur naar alle actieve gebruikers (`actief != False`).
        - Als `email_config.json["ontvangers"]` wel gevuld is:
          filter iedereen weg die in funnel-gebruikers voorkomt en `actief == False` is.
          (adressen die niet in funnel-gebruikers staan blijven intact).
        """
        configured = self.config.get("ontvangers", []) or []
        gebruikers = self.laad_funnel_gebruikers()

        if not gebruikers:
            return configured

        status = {}
        for u in gebruikers:
            email = (u.get("email") or "").strip().lower()
            if not email:
                continue
            status[email] = bool(u.get("actief", True))

        if not configured:
            return [e for e, is_actief in status.items() if is_actief]

        ontvangers = []
        for raw in configured:
            email = (raw or "").strip()
            if not email:
                continue
            is_actief = status.get(email.lower(), True)
            if is_actief:
                ontvangers.append(email)
        return ontvangers
    
    def laad_configuratie(self):
        """Laad email configuratie vanuit JSON bestand"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Standaard configuratie
            default_config = {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "verzender_email": "jouw.email@gmail.com",
                "verzender_wachtwoord": "jouw_app_wachtwoord",
                "ontvangers": [
                    "ontvanger1@example.com",
                    "ontvanger2@example.com"
                ]
            }
            self.sla_configuratie_op(default_config)
            return default_config
    
    def sla_configuratie_op(self, config):
        """Sla configuratie op naar JSON bestand"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    
    def verstuur_email(self, ontvangers, onderwerp, bericht_html, bericht_tekst=None):
        """Verstuur een email naar één of meerdere ontvangers"""
        try:
            # Maak het bericht
            msg = MIMEMultipart('alternative')
            msg['From'] = self.config['verzender_email']
            msg['To'] = ', '.join(ontvangers) if isinstance(ontvangers, list) else ontvangers
            msg['Subject'] = onderwerp
            
            # Voeg tekst versie toe (fallback)
            if bericht_tekst:
                part1 = MIMEText(bericht_tekst, 'plain', 'utf-8')
                msg.attach(part1)
            
            # Voeg HTML versie toe
            part2 = MIMEText(bericht_html, 'html', 'utf-8')
            msg.attach(part2)
            
            # Verbind met SMTP server
            server = smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'])
            server.starttls()
            server.login(self.config['verzender_email'], self.config['verzender_wachtwoord'])
            
            # Verstuur email
            server.send_message(msg)
            server.quit()
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] ✓ Email succesvol verzonden naar {len(ontvangers) if isinstance(ontvangers, list) else 1} ontvanger(s)")
            return True
            
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] ✗ Fout bij versturen email: {str(e)}")
            return False
    
    def maak_nieuwsbrief_html(self, titel, inhoud):
        """Maak een mooie HTML nieuwsbrief"""
        html = f"""
        <!DOCTYPE html>
        <html lang="nl">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background-color: #4A90E2;
                    color: white;
                    padding: 30px;
                    text-align: center;
                    border-radius: 10px 10px 0 0;
                }}
                .content {{
                    background-color: #f9f9f9;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .footer {{
                    text-align: center;
                    padding: 20px;
                    font-size: 12px;
                    color: #666;
                }}
                h1 {{
                    margin: 0;
                    font-size: 28px;
                }}
                .button {{
                    display: inline-block;
                    padding: 12px 24px;
                    background-color: #4A90E2;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{titel}</h1>
            </div>
            <div class="content">
                {inhoud}
            </div>
            <div class="footer">
                <p>Dit is een geautomatiseerde email van EFT met Paula</p>
                <p>© {datetime.now().year} Alle rechten voorbehouden</p>
            </div>
        </body>
        </html>
        """
        return html
    
    def verstuur_wekelijkse_nieuwsbrief(self):
        """Verstuur de wekelijkse nieuwsbrief"""
        onderwerp = f"EFT Nieuwsbrief - Week {datetime.now().isocalendar()[1]}"
        
        inhoud = """
        <h2>Welkom bij je wekelijkse EFT update!</h2>
        <p>Deze week hebben we weer interessante inzichten en tips voor je:</p>
        
        <h3>📌 Tip van de week</h3>
        <p>Neem elke dag 5 minuten voor mindfulness oefeningen om stress te verminderen.</p>
        
        <h3>🎯 Komende sessies</h3>
        <p>Vergeet niet om je volgende sessie in te plannen!</p>
        
        <h3>💡 Artikel van de week</h3>
        <p>Lees meer over de kracht van EFT technieken in onze nieuwste blog post.</p>
        
        <a href="#" class="button">Lees meer</a>
        """
        
        html = self.maak_nieuwsbrief_html("Je Wekelijkse EFT Update", inhoud)
        tekst = "Bekijk deze email in een HTML-compatible email client voor de beste ervaring."
        
        ontvangers = self.haal_ontvangers_op()
        if not ontvangers:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Geen ontvangers (alles afgemeld of leeg).")
            return

        self.verstuur_email(
            ontvangers,
            onderwerp,
            html,
            tekst
        )
    
    def verstuur_dagelijkse_reminder(self):
        """Verstuur een dagelijkse reminder"""
        onderwerp = "Je Dagelijkse EFT Reminder 🌟"
        
        inhoud = """
        <h2>Goedemorgen!</h2>
        <p>Een kleine reminder om vandaag even tijd te nemen voor jezelf.</p>
        
        <h3>✨ Quote van de dag</h3>
        <blockquote style="border-left: 4px solid #4A90E2; padding-left: 15px; margin: 20px 0;">
            "De reis van duizend mijl begint met één stap."
        </blockquote>
        
        <p>Succes vandaag!</p>
        """
        
        html = self.maak_nieuwsbrief_html("Dagelijkse Reminder", inhoud)
        tekst = "Dagelijkse reminder: Neem vandaag tijd voor jezelf!"
        
        ontvangers = self.haal_ontvangers_op()
        if not ontvangers:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Geen ontvangers (alles afgemeld of leeg).")
            return

        self.verstuur_email(
            ontvangers,
            onderwerp,
            html,
            tekst
        )
    
    def verstuur_maandelijkse_update(self):
        """Verstuur een maandelijkse update"""
        maand = datetime.now().strftime("%B %Y")
        onderwerp = f"Maandelijkse Update - {maand}"
        
        inhoud = f"""
        <h2>Jouw maandelijkse overzicht</h2>
        <p>Een overzicht van deze maand:</p>
        
        <h3>📊 Statistieken</h3>
        <ul>
            <li>Aantal sessies deze maand: -</li>
            <li>Voortgang: Uitstekend</li>
        </ul>
        
        <h3>🎯 Doelen voor volgende maand</h3>
        <p>Blijf consistent met je oefeningen en plan regelmatig sessies in.</p>
        
        <a href="#" class="button">Bekijk volledig rapport</a>
        """
        
        html = self.maak_nieuwsbrief_html(f"Maandelijkse Update - {maand}", inhoud)
        tekst = f"Maandelijkse update voor {maand}"
        
        ontvangers = self.haal_ontvangers_op()
        if not ontvangers:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Geen ontvangers (alles afgemeld of leeg).")
            return

        self.verstuur_email(
            ontvangers,
            onderwerp,
            html,
            tekst
        )
    
    def start_scheduler(self):
        """Start de scheduler met alle geplande taken"""
        print("=" * 60)
        print("EFT Email Scheduler gestart!")
        print("=" * 60)
        print(f"Verzender: {self.config['verzender_email']}")
        ontvangers = self.haal_ontvangers_op()
        print(f"Aantal ontvangers (na afmeld-filter): {len(ontvangers)}")
        print("\nGeplande taken:")
        print("  • Dagelijkse reminder: 09:00")
        print("  • Wekelijkse nieuwsbrief: Maandag 10:00")
        print("  • Maandelijkse update: 1e dag van de maand om 14:00")
        print("=" * 60)
        print("\nDruk op Ctrl+C om te stoppen\n")
        
        # Plan taken in
        schedule.every().day.at("09:00").do(self.verstuur_dagelijkse_reminder)
        schedule.every().monday.at("10:00").do(self.verstuur_wekelijkse_nieuwsbrief)
        schedule.every().day.at("14:00").do(self.check_en_verstuur_maandelijks)
        
        # Draai de scheduler
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check elke minuut
        except KeyboardInterrupt:
            print("\n\nScheduler gestopt door gebruiker.")
    
    def check_en_verstuur_maandelijks(self):
        """Check of het de eerste dag van de maand is"""
        if datetime.now().day == 1:
            self.verstuur_maandelijkse_update()
    
    def test_email(self):
        """Verstuur een test email"""
        print("Test email versturen...")
        onderwerp = "Test Email - EFT Scheduler"
        inhoud = """
        <h2>Test Email</h2>
        <p>Dit is een test email van je EFT Email Scheduler.</p>
        <p>Als je deze email ontvangt, werkt alles correct! ✓</p>
        """
        html = self.maak_nieuwsbrief_html("Test Email", inhoud)
        ontvangers = self.haal_ontvangers_op()
        if not ontvangers:
            print("Geen ontvangers (alles afgemeld of leeg).")
            return False
        return self.verstuur_email(
            ontvangers,
            onderwerp,
            html,
            "Dit is een test email"
        )


if __name__ == "__main__":
    import sys
    
    scheduler = EmailScheduler()
    
    # Check command line argumenten
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "test":
            scheduler.test_email()
        elif command == "dagelijks":
            scheduler.verstuur_dagelijkse_reminder()
        elif command == "wekelijks":
            scheduler.verstuur_wekelijkse_nieuwsbrief()
        elif command == "maandelijks":
            scheduler.verstuur_maandelijkse_update()
        else:
            print("Onbekende command. Gebruik: test, dagelijks, wekelijks, of maandelijks")
    else:
        # Start de automatische scheduler
        scheduler.start_scheduler()



