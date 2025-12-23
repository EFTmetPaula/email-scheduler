"""
Script om funnel_gebruikers.json te synchroniseren van PythonAnywhere
"""

import json
import sys
import urllib.request
import urllib.error

def download_gebruikers(api_url, api_key):
    """Download gebruikers data van PythonAnywhere"""
    try:
        # Maak de URL met API key
        url = f"{api_url}?key={api_key}"
        
        print(f"📥 Downloaden van {api_url}...")
        
        # Download het bestand
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        # Sla lokaal op
        with open('funnel_gebruikers.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        
        print("✅ Bestand succesvol gedownload!")
        print(f"   - {len(data.get('gebruikers', []))} gebruikers gevonden")
        
        # Tel actieve en inactieve gebruikers
        actief = sum(1 for u in data.get('gebruikers', []) if u.get('actief', True))
        inactief = len(data.get('gebruikers', [])) - actief
        print(f"   - {actief} actief, {inactief} afgemeld")
        
        return True
        
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("❌ Fout: Ongeldige API key")
            print("   Controleer of je de juiste API key hebt ingevoerd.")
        else:
            print(f"❌ HTTP Fout {e.code}: {e.reason}")
        return False
    except urllib.error.URLError as e:
        print(f"❌ Fout: Kan niet verbinden met {api_url}")
        print(f"   {e.reason}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Fout: Ongeldige JSON data ontvangen")
        print(f"   {e}")
        return False
    except Exception as e:
        print(f"❌ Onverwachte fout: {e}")
        return False

def main():
    print("=" * 60)
    print("🔄 Synchroniseren van funnel_gebruikers.json")
    print("=" * 60)
    print()
    
    # Vraag om API URL en key
    if len(sys.argv) > 1:
        api_url = sys.argv[1]
    else:
        api_url = input("PythonAnywhere API URL (bijv. https://paulasangers.pythonanywhere.com/api/export-gebruikers): ").strip()
    
    if len(sys.argv) > 2:
        api_key = sys.argv[2]
    else:
        api_key = input("API Key: ").strip()
    
    if not api_url or not api_key:
        print("❌ API URL en API key zijn verplicht!")
        return
    
    print()
    
    if download_gebruikers(api_url, api_key):
        print()
        print("💡 Tip: Genereer nu het overzicht opnieuw:")
        print("   python update_overzicht.py")
    else:
        print()
        print("❌ Synchronisatie mislukt. Controleer de foutmeldingen hierboven.")

if __name__ == "__main__":
    main()

