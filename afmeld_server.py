"""
Web server voor afmelding van email funnel
"""

import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import urllib.parse

def laad_gebruikers():
    """Laad gebruikers data"""
    if os.path.exists('funnel_gebruikers.json'):
        with open('funnel_gebruikers.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict) and 'gebruikers' in data:
                return data['gebruikers'], data
            elif isinstance(data, list):
                return data, {'gebruikers': data}
            return [], {'gebruikers': []}
    return [], {'gebruikers': []}

def sla_gebruikers_op(data):
    """Sla gebruikers data op"""
    with open('funnel_gebruikers.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def meld_gebruiker_af(email):
    """Meld een gebruiker af"""
    gebruikers, data = laad_gebruikers()
    
    gevonden = False
    for gebruiker in gebruikers:
        if gebruiker.get('email', '').lower() == email.lower():
            gebruiker['actief'] = False
            gevonden = True
            break
    
    if gevonden:
        sla_gebruikers_op(data)
        return True
    return False

class AfmeldHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle GET requests - toon afmeldpagina"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/afmelden':
            # Haal email uit query parameter als die er is
            query_params = parse_qs(parsed_path.query)
            email = query_params.get('email', [None])[0]
            
            html = self.maak_afmeld_pagina(email)
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 - Pagina niet gevonden')
    
    def do_POST(self):
        """Handle POST requests - verwerk afmelding"""
        if self.path == '/api/afmelden':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            try:
                # Parse JSON data
                data = json.loads(post_data)
                email = data.get('email', '').strip()
                
                if not email:
                    self.send_json_response({'success': False, 'message': 'Emailadres is verplicht'}, 400)
                    return
                
                # Meld gebruiker af
                if meld_gebruiker_af(email):
                    self.send_json_response({
                        'success': True, 
                        'message': 'Je bent succesvol afgemeld. Je ontvangt geen emails meer.'
                    })
                else:
                    self.send_json_response({
                        'success': False, 
                        'message': 'Emailadres niet gevonden in ons systeem.'
                    }, 404)
                    
            except json.JSONDecodeError:
                self.send_json_response({'success': False, 'message': 'Ongeldige data'}, 400)
        else:
            self.send_response(404)
            self.end_headers()
    
    def send_json_response(self, data, status=200):
        """Stuur JSON response"""
        self.send_response(status)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def maak_afmeld_pagina(self, email=None):
        """Genereer HTML voor afmeldpagina"""
        email_value = urllib.parse.unquote(email) if email else ''
        
        return f"""<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Afmelden - EFT met Paula</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            max-width: 500px;
            width: 100%;
            padding: 40px;
        }}
        h1 {{
            color: #4d6965;
            margin-bottom: 10px;
            font-size: 28px;
        }}
        .subtitle {{
            color: #666;
            margin-bottom: 30px;
            line-height: 1.6;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        label {{
            display: block;
            color: #333;
            margin-bottom: 8px;
            font-weight: 500;
        }}
        input[type="email"] {{
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 16px;
            transition: border-color 0.3s;
        }}
        input[type="email"]:focus {{
            outline: none;
            border-color: #4d6965;
        }}
        .button {{
            width: 100%;
            padding: 14px;
            background-color: #4d6965;
            color: white;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.3s;
        }}
        .button:hover {{
            background-color: #3a524f;
        }}
        .button:disabled {{
            background-color: #ccc;
            cursor: not-allowed;
        }}
        .message {{
            margin-top: 20px;
            padding: 12px;
            border-radius: 6px;
            display: none;
        }}
        .message.success {{
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        .message.error {{
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }}
        .footer {{
            margin-top: 30px;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .footer a {{
            color: #4d6965;
            text-decoration: none;
        }}
        .footer a:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Afmelden</h1>
        <p class="subtitle">We vinden het jammer dat je je wilt afmelden. Vul hieronder je emailadres in om je uit te schrijven voor de nieuwsbrief.</p>
        
        <form id="afmeldForm">
            <div class="form-group">
                <label for="email">Emailadres:</label>
                <input type="email" id="email" name="email" value="{email_value}" required placeholder="jouw@email.nl">
            </div>
            <button type="submit" class="button" id="submitBtn">Afmelden</button>
        </form>
        
        <div id="message" class="message"></div>
        
        <div class="footer">
            <p>Wil je je weer aanmelden? <a href="mailto:paulasangers2@gmail.com">Neem contact op</a></p>
        </div>
    </div>
    
    <script>
        const form = document.getElementById('afmeldForm');
        const messageDiv = document.getElementById('message');
        const submitBtn = document.getElementById('submitBtn');
        
        form.addEventListener('submit', async function(e) {{
            e.preventDefault();
            
            const email = document.getElementById('email').value.trim();
            
            if (!email) {{
                showMessage('Vul een emailadres in', 'error');
                return;
            }}
            
            // Disable button
            submitBtn.disabled = true;
            submitBtn.textContent = 'Bezig...';
            
            try {{
                const response = await fetch('/api/afmelden', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json'
                    }},
                    body: JSON.stringify({{ email: email }})
                }});
                
                const data = await response.json();
                
                if (data.success) {{
                    showMessage(data.message, 'success');
                    form.style.display = 'none';
                }} else {{
                    showMessage(data.message, 'error');
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Afmelden';
                }}
            }} catch (error) {{
                showMessage('Er is een fout opgetreden. Probeer het later opnieuw.', 'error');
                submitBtn.disabled = false;
                submitBtn.textContent = 'Afmelden';
            }}
        }});
        
        function showMessage(text, type) {{
            messageDiv.textContent = text;
            messageDiv.className = 'message ' + type;
            messageDiv.style.display = 'block';
        }}
    </script>
</body>
</html>"""

def run_server(port=8000):
    """Start de afmeld server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, AfmeldHandler)
    print(f"=" * 60)
    print("Afmeld Server gestart!")
    print(f"=" * 60)
    print(f"Server draait op: http://localhost:{port}")
    print(f"Afmeldpagina: http://localhost:{port}/afmelden")
    print(f"Voor afmelding met email: http://localhost:{port}/afmelden?email=voorbeeld@email.nl")
    print("=" * 60)
    print("\nDruk op Ctrl+C om te stoppen\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServer gestopt.")
        httpd.server_close()

if __name__ == "__main__":
    import sys
    
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Ongeldige poort. Gebruik: python afmeld_server.py [poort]")
            sys.exit(1)
    
    run_server(port)

