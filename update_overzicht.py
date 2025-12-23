"""
Script om het HTML overzicht bij te werken
Gebruik dit script nadat je funnel_gebruikers.json hebt bijgewerkt
"""

import subprocess
import sys

def update_overzicht():
    """Genereer het HTML overzicht opnieuw"""
    print("🔄 Overzicht bijwerken...")
    
    try:
        # Voer het genereer script uit
        result = subprocess.run(
            [sys.executable, "genereer_html_overzicht.py"],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            print("✅ Overzicht succesvol bijgewerkt!")
            print(result.stdout)
        else:
            print("❌ Fout bij het bijwerken van het overzicht:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Fout: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("📧 Email Funnel Overzicht Bijwerken")
    print("=" * 50)
    print()
    print("⚠️  Let op: Zorg ervoor dat funnel_gebruikers.json")
    print("   is bijgewerkt voordat je dit script draait.")
    print()
    
    if update_overzicht():
        print()
        print("💡 Tip: Open funnel_overzicht.html in je browser")
        print("   om het bijgewerkte overzicht te bekijken.")
    else:
        print()
        print("❌ Het bijwerken is mislukt. Controleer de foutmeldingen hierboven.")

