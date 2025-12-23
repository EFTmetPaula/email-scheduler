"""
Update alle afmeldlinks in funnel_config.json naar de nieuwe webpagina
"""

import json
import re
import sys

def update_afmeld_links(config_file='funnel_config.json', afmeld_url='http://localhost:8000/afmelden'):
    """Update alle afmeldlinks in de emails"""
    
    # Laad configuratie
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    updated_count = 0
    
    # Update elke email
    for email in config.get('funnel_emails', []):
        inhoud = email.get('inhoud', '')
        originele_inhoud = inhoud
        
        # Vervang verschillende varianten van afmeldlinks
        patterns = [
            # mailto link
            r'<a href=["\']mailto:paulasangers2@gmail.com\?subject=Afmelden["\']>.*?afmelden.*?</a>',
            # localhost link
            r'<a href=["\']http://localhost:8000/afmelden["\']>.*?</a>',
            # https localhost link
            r'<a href=["\']https://localhost:8000/afmelden["\']>.*?</a>',
            # GitHub Pages link
            r'<a href=["\']https://eftmetpaula\.github\.io/email-scheduler/afmeld_static\.html["\']>.*?</a>',
        ]
        
        new_link = f'<a href="{afmeld_url}">Geen mails meer ontvangen? Klik hier om je af te melden.</a>'
        
        for pattern in patterns:
            inhoud = re.sub(pattern, new_link, inhoud, flags=re.IGNORECASE)
        
        if inhoud != originele_inhoud:
            email['inhoud'] = inhoud
            updated_count += 1
    
    # Sla op
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    
    print(f"[OK] Alle afmeldlinks zijn bijgewerkt naar: {afmeld_url}")
    print(f"   {updated_count} van {len(config.get('funnel_emails', []))} emails bijgewerkt")
    
    if updated_count == 0:
        print("   [WAARSCHUWING] Geen links gevonden om bij te werken. Controleer of de links al correct zijn.")

if __name__ == "__main__":
    # Standaard URL, kan worden aangepast via command line argument
    afmeld_url = 'http://localhost:8000/afmelden'
    if len(sys.argv) > 1:
        afmeld_url = sys.argv[1]
    else:
        print("Gebruik: python update_afmeld_links.py <URL>")
        print("Voorbeeld: python update_afmeld_links.py https://jouwsite.nl/afmelden")
        print()
        print("Gebruik je localhost voor testen? Druk Enter om door te gaan...")
        input()
    
    update_afmeld_links(afmeld_url=afmeld_url)
