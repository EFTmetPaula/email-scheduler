"""
Genereer HTML overzicht van de email funnel met klikbare emailtitels
"""

import json
import os
import re
from datetime import datetime

def laad_funnel_config():
    """Laad funnel configuratie"""
    if os.path.exists('funnel_config.json'):
        with open('funnel_config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def laad_gebruikers():
    """Laad gebruikers data"""
    if os.path.exists('funnel_gebruikers.json'):
        with open('funnel_gebruikers.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Check of het een dict met 'gebruikers' key is of een list
            if isinstance(data, dict) and 'gebruikers' in data:
                return data['gebruikers']
            elif isinstance(data, list):
                return data
            return []
    return []

def escape_html(text):
    """Escape HTML speciale karakters"""
    if not text:
        return ""
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))

def pas_externe_links_aan(html_content):
    """Pas externe links aan zodat ze in een nieuw tabblad openen"""
    # Vind alle <a> tags met href attributen
    pattern = r'<a\s+([^>]*href=["\']([^"\']+)["\'][^>]*)>'
    
    def replace_link(match):
        full_tag = match.group(0)
        attrs = match.group(1)
        href = match.group(2)
        
        # Als het een externe link is (begint met http:// of https://)
        if href.startswith('http://') or href.startswith('https://'):
            # Voeg target="_blank" toe als het nog niet bestaat
            if 'target=' not in attrs:
                # Voeg target="_blank" toe aan de attributen
                full_tag = full_tag.replace('>', ' target="_blank" rel="noopener noreferrer">', 1)
            elif 'target="_blank"' not in attrs:
                # Vervang bestaande target
                full_tag = re.sub(r'target=["\'][^"\']+["\']', 'target="_blank" rel="noopener noreferrer"', full_tag)
        
        return full_tag
    
    return re.sub(pattern, replace_link, html_content)

def maak_email_modal_html(email_data):
    """Maak HTML voor email modal"""
    week = email_data.get('week', '?')
    dag = email_data.get('dag', '?')
    naam = escape_html(email_data.get('naam', 'Onbekend'))
    onderwerp = escape_html(email_data.get('onderwerp', 'Geen onderwerp'))
    inhoud = email_data.get('inhoud', 'Geen inhoud beschikbaar')
    bijlage = email_data.get('bijlage')
    
    modal_id = f"email-modal-{week}-{dag}"
    
    # Escape de inhoud voor gebruik in JavaScript
    inhoud_escaped = json.dumps(inhoud)
    
    return f"""
    <div id="{modal_id}" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal('{modal_id}')">&times;</span>
            <h2>{naam}</h2>
            <p><strong>Week:</strong> {week} | <strong>Dag:</strong> {dag}</p>
            <p><strong>Onderwerp:</strong> {onderwerp}</p>
            {f'<p><strong>Bijlage:</strong> {escape_html(bijlage)}</p>' if bijlage else ''}
            <hr>
            <div class="email-preview">
                {pas_externe_links_aan(inhoud)}
            </div>
        </div>
    </div>
    """

def genereer_html_overzicht():
    """Genereer het HTML overzicht"""
    config = laad_funnel_config()
    gebruikers = laad_gebruikers()
    
    if not config:
        print("Geen funnel configuratie gevonden!")
        return
    
    funnel_emails = config.get('funnel_emails', [])
    
    # Genereer email modals
    modals_html = ""
    emails_data_js = []
    for email in funnel_emails:
        modals_html += maak_email_modal_html(email)
        emails_data_js.append({
            'week': email.get('week'),
            'dag': email.get('dag'),
            'naam': email.get('naam'),
            'onderwerp': email.get('onderwerp'),
            'inhoud': email.get('inhoud', ''),
            'bijlage': email.get('bijlage')
        })
    
    # Genereer gebruikers HTML
    gebruikers_html = ""
    actieve_gebruikers = 0
    totaal_emails_verzonden = 0
    
    for idx, gebruiker in enumerate(gebruikers, 1):
        email = gebruiker.get('email', 'Onbekend')
        naam = gebruiker.get('naam', '(geen naam)')
        actief = gebruiker.get('actief', True)
        aanmeld_datum = gebruiker.get('aanmeld_datum', 'Onbekend')
        verzonden_emails = gebruiker.get('verzonden_emails', [])
        
        if actief:
            actieve_gebruikers += 1
        
        totaal_emails_verzonden += len(verzonden_emails)
        
        # Bereken dagen sinds aanmelding
        try:
            from datetime import datetime as dt
            # Probeer verschillende datum formaten
            try:
                # ISO formaat: 2025-11-26T10:31:58.310812
                if 'T' in aanmeld_datum:
                    aanmeld = dt.fromisoformat(aanmeld_datum.replace('Z', '+00:00'))
                else:
                    # DD-MM-YYYY formaat
                    aanmeld = dt.strptime(aanmeld_datum, '%d-%m-%Y')
                dagen = (dt.now() - aanmeld).days
            except:
                dagen = '?'
        except:
            dagen = '?'
        
        # Formatteer datum voor weergave
        try:
            if 'T' in aanmeld_datum:
                aanmeld_dt = dt.fromisoformat(aanmeld_datum.replace('Z', '+00:00'))
                aanmeld_datum_display = aanmeld_dt.strftime('%d-%m-%Y')
            else:
                aanmeld_datum_display = aanmeld_datum
        except:
            aanmeld_datum_display = aanmeld_datum
        
        status_class = "status-actief" if actief else "status-gedeactiveerd"
        status_text = "✅ Actief" if actief else "❌ Gedeactiveerd"
        
        gebruikers_html += f"""
        <div class="gebruiker-box">
            <h3>{idx}. {naam} ({email})</h3>
            <p><strong>Status:</strong> <span class="{status_class}">{status_text}</span></p>
            <p><strong>Aanmeld datum:</strong> {aanmeld_datum_display}</p>
            <p><strong>Dagen sinds aanmelding:</strong> {dagen}</p>
            <p><strong>Emails verzonden:</strong> {len(verzonden_emails)}/{len(funnel_emails)}</p>
        </div>
        """
    
    # Genereer tabel rijen met klikbare titels
    tabel_rijen = ""
    for email in funnel_emails:
        week = email.get('week', '?')
        dag = email.get('dag', '?')
        naam = escape_html(email.get('naam', 'Onbekend'))
        onderwerp = escape_html(email.get('onderwerp', 'Geen onderwerp'))
        bijlage = email.get('bijlage')
        bijlage_text = f"📎 {escape_html(bijlage)}" if bijlage else "📎 None"
        
        modal_id = f"email-modal-{week}-{dag}"
        tabel_rijen += f"""
        <tr>
            <td>{week}</td>
            <td>{dag}</td>
            <td><a href="#" class="email-link" onclick="openModal('{modal_id}'); return false;">{naam}</a></td>
            <td><a href="#" class="email-link" onclick="openModal('{modal_id}'); return false;">{onderwerp}</a></td>
            <td>{bijlage_text}</td>
        </tr>
        """
    
    # Genereer volledige HTML
    html = f"""<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Email Funnel Overzicht - EFT met Paula</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #4d6965;
            border-bottom: 3px solid #4d6965;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #4d6965;
            margin-top: 30px;
            border-bottom: 2px solid #e0e0e0;
            padding-bottom: 5px;
        }}
        h3 {{
            color: #666;
            margin-top: 20px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4d6965;
            color: white;
        }}
        tr:hover {{
            background-color: #f9f9f9;
        }}
        .email-link {{
            color: #4d6965;
            text-decoration: none;
            font-weight: 500;
            cursor: pointer;
        }}
        .email-link:hover {{
            text-decoration: underline;
            color: #3a524f;
        }}
        .status-actief {{
            color: #28a745;
            font-weight: bold;
        }}
        .status-gedeactiveerd {{
            color: #dc3545;
            font-weight: bold;
        }}
        .gebruiker-box {{
            background: #f9f9f9;
            border-left: 4px solid #4d6965;
            padding: 15px;
            margin: 15px 0;
            border-radius: 4px;
        }}
        .statistieken {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .stat-box {{
            background: #4d6965;
            color: white;
            padding: 20px;
            border-radius: 6px;
            text-align: center;
        }}
        .stat-box h3 {{
            margin: 0;
            color: white;
            font-size: 2em;
        }}
        .stat-box p {{
            margin: 5px 0 0 0;
            opacity: 0.9;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            text-align: center;
            color: #666;
        }}
        .info-box {{
            background: #e7f3ff;
            border-left: 4px solid #4d6965;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}

        .actie-box {{
            background: #f9f9f9;
            border-left: 4px solid #4d6965;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}

        .actie-form {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 12px;
            margin-top: 10px;
        }}

        .actie-form input[type="email"] {{
            width: 100%;
            padding: 12px 14px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 16px;
        }}

        .actie-form input[type="email"]:focus {{
            outline: none;
            border-color: #4d6965;
        }}

        .actie-buttons {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}

        .actie-button {{
            display: inline-block;
            padding: 12px 18px;
            background-color: #4d6965;
            color: white;
            text-decoration: none;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
        }}

        .actie-button:hover {{
            background-color: #3a524f;
        }}

        .actie-button.secondary {{
            background-color: #ffffff;
            color: #4d6965;
            border: 2px solid #4d6965;
        }}

        .actie-button.secondary:hover {{
            background-color: #f0f4f4;
        }}
        
        /* Modal styles */
        .modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            overflow: auto;
            background-color: rgba(0,0,0,0.5);
        }}
        .modal-content {{
            background-color: #fefefe;
            margin: 5% auto;
            padding: 30px;
            border: 1px solid #888;
            border-radius: 8px;
            width: 80%;
            max-width: 800px;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }}
        .close {{
            color: #aaa;
            float: right;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
        }}
        .close:hover,
        .close:focus {{
            color: #000;
        }}
        .email-preview {{
            margin-top: 20px;
            padding: 20px;
            background-color: #f9f9f9;
            border-radius: 4px;
            border: 1px solid #ddd;
        }}
        .email-preview h2 {{
            color: #4d6965;
            margin-top: 0;
        }}
        .email-preview a.button {{
            display: inline-block;
            padding: 12px 24px;
            background-color: #4d6965;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin: 10px 0;
        }}
        .email-preview a.button:hover {{
            background-color: #3a524f;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📧 Email Funnel Overzicht - EFT met Paula</h1>
        <p><strong>Laatst bijgewerkt:</strong> {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}</p>
        
        <div class="info-box">
            <p><strong>💡 Tip:</strong> Klik op een email titel of onderwerp om de volledige inhoud te bekijken.</p>
        </div>

        <div class="actie-box">
            <p><strong>📬 Mailadres aanmelden / afmelden</strong></p>
            <p style="margin-top: 6px; color: #666;">
                Afmelden gaat via de afmeldpagina (email kan automatisch ingevuld worden). Aanmelden doe je via een kort mailtje.
            </p>
            <div class="actie-form">
                <input type="email" id="actieEmail" placeholder="naam@email.nl" autocomplete="email">
                <div class="actie-buttons">
                    <button class="actie-button" type="button" onclick="openAfmelden();">Afmelden</button>
                    <button class="actie-button secondary" type="button" onclick="openAanmelden();">Aanmelden</button>
                </div>
            </div>
        </div>
        
        <h2>📋 Funnel Emails</h2>
        <table>
            <thead>
                <tr>
                    <th>Week</th>
                    <th>Dag</th>
                    <th>Naam</th>
                    <th>Onderwerp</th>
                    <th>Bijlage</th>
                </tr>
            </thead>
            <tbody>
                {tabel_rijen}
            </tbody>
        </table>
        
        <h2>👥 Gebruikers Overzicht</h2>
        {gebruikers_html}
        
        <h2>📊 Statistieken</h2>
        <div class="statistieken">
            <div class="stat-box">
                <h3>{len(gebruikers)}</h3>
                <p>Totaal Gebruikers</p>
            </div>
            <div class="stat-box">
                <h3>{actieve_gebruikers}</h3>
                <p>Actieve Gebruikers</p>
            </div>
            <div class="stat-box">
                <h3>{totaal_emails_verzonden}</h3>
                <p>Emails Verzonden</p>
            </div>
            <div class="stat-box">
                <h3>{len(funnel_emails)}</h3>
                <p>Funnel Emails</p>
            </div>
        </div>
        
        <div class="footer">
            <p>💡 Tip: Gebruik 'python genereer_html_overzicht.py' om dit overzicht te vernieuwen</p>
        </div>
    </div>
    
    <!-- Modals -->
    {modals_html}
    
    <script>
        function getActieEmail() {{
            var input = document.getElementById('actieEmail');
            if (!input) return '';
            return (input.value || '').trim();
        }}

        function openAfmelden() {{
            var email = getActieEmail();
            var baseUrl = 'https://paulasangers.pythonanywhere.com/afmelden';
            if (!email) {{
                window.open(baseUrl, '_blank', 'noopener,noreferrer');
                return;
            }}
            window.open(baseUrl + '?email=' + encodeURIComponent(email), '_blank', 'noopener,noreferrer');
        }}

        function openAanmelden() {{
            var email = getActieEmail();
            var to = 'paulasangers2@gmail.com';
            var subject = 'Aanmelden nieuwsbrief / funnel';
            var body = email
                ? ('Ik wil graag dit emailadres aanmelden voor de funnel:\\n\\n' + email + '\\n\\nDankjewel!')
                : 'Ik wil graag een emailadres aanmelden voor de funnel.\\n\\nEmailadres:';
            window.location.href = 'mailto:' + encodeURIComponent(to)
                + '?subject=' + encodeURIComponent(subject)
                + '&body=' + encodeURIComponent(body);
        }}

        function openModal(modalId) {{
            var modal = document.getElementById(modalId);
            if (modal) {{
                modal.style.display = "block";
            }}
        }}
        
        function closeModal(modalId) {{
            var modal = document.getElementById(modalId);
            if (modal) {{
                modal.style.display = "none";
            }}
        }}
        
        // Sluit modal wanneer je buiten klikt
        window.onclick = function(event) {{
            if (event.target.classList.contains('modal')) {{
                event.target.style.display = "none";
            }}
        }}
        
        // Sluit modal met Escape toets
        document.addEventListener('keydown', function(event) {{
            if (event.key === 'Escape') {{
                var modals = document.getElementsByClassName('modal');
                for (var i = 0; i < modals.length; i++) {{
                    modals[i].style.display = "none";
                }}
            }}
        }});
    </script>
</body>
</html>"""
    
    # Schrijf naar bestand
    with open('funnel_overzicht.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("HTML overzicht gegenereerd: funnel_overzicht.html")
    print(f"   - {len(funnel_emails)} emails gevonden")
    print(f"   - {len(gebruikers)} gebruikers gevonden")

if __name__ == "__main__":
    genereer_html_overzicht()

