"""
Flask web applicatie voor afmelding van email funnel.

Opmerking:
- De afmeldpagina kan op hetzelfde domein draaien (bijv. PythonAnywhere),
  maar kan ook extern gehost worden (bijv. GitHub Pages). Daarom zetten we
  expliciet CORS headers en ondersteunen we OPTIONS (preflight).
"""

from flask import Flask, jsonify, render_template_string, request
import json
import os

app = Flask(__name__)

# CORS support (voor externe afmeldpagina's zoals GitHub Pages)
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response

# HTML template voor afmeldpagina
AFMELD_TEMPLATE = """<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Afmelden - EFT met Paula</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            max-width: 500px;
            width: 100%;
            padding: 40px;
        }
        h1 {
            color: #4d6965;
            margin-bottom: 10px;
            font-size: 28px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            line-height: 1.6;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            color: #333;
            margin-bottom: 8px;
            font-weight: 500;
        }
        input[type="email"] {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        input[type="email"]:focus {
            outline: none;
            border-color: #4d6965;
        }
        .button {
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
        }
        .button:hover {
            background-color: #3a524f;
        }
        .button:disabled {
            background-color: #ccc;
            cursor: not-allowed;
        }
        .message {
            margin-top: 20px;
            padding: 12px;
            border-radius: 6px;
            display: none;
        }
        .message.success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .message.error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .footer {
            margin-top: 30px;
            text-align: center;
            color: #666;
            font-size: 14px;
        }
        .footer a {
            color: #4d6965;
            text-decoration: none;
        }
        .footer a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Afmelden</h1>
        <p class="subtitle">We vinden het jammer dat je je wilt afmelden. Vul hieronder je emailadres in om je uit te schrijven voor de nieuwsbrief.</p>
        
        <form id="afmeldForm">
            <div class="form-group">
                <label for="email">Emailadres:</label>
                <input type="email" id="email" name="email" value="{{ email }}" required placeholder="jouw@email.nl">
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
        
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const email = document.getElementById('email').value.trim();
            
            if (!email) {
                showMessage('Vul een emailadres in', 'error');
                return;
            }
            
            // Disable button
            submitBtn.disabled = true;
            submitBtn.textContent = 'Bezig...';
            
            try {
                const response = await fetch('/api/afmelden', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ email: email })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    showMessage(data.message, 'success');
                    form.style.display = 'none';
                } else {
                    showMessage(data.message, 'error');
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Afmelden';
                }
            } catch (error) {
                showMessage('Er is een fout opgetreden. Probeer het later opnieuw.', 'error');
                submitBtn.disabled = false;
                submitBtn.textContent = 'Afmelden';
            }
        });
        
        function showMessage(text, type) {
            messageDiv.textContent = text;
            messageDiv.className = 'message ' + type;
            messageDiv.style.display = 'block';
        }
    </script>
</body>
</html>"""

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

@app.route('/')
def index():
    """Homepage - redirect naar afmelden"""
    return render_template_string(AFMELD_TEMPLATE, email='')

@app.route('/afmelden')
def afmelden():
    """Afmeldpagina"""
    email = request.args.get('email', '')
    return render_template_string(AFMELD_TEMPLATE, email=email)

@app.route('/api/afmelden', methods=['POST', 'OPTIONS'])
def api_afmelden():
    """API endpoint voor afmelding"""
    # CORS preflight
    if request.method == "OPTIONS":
        return ("", 204)

    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({
                'success': False,
                'message': 'Emailadres is verplicht'
            }), 400
        
        # Meld gebruiker af
        if meld_gebruiker_af(email):
            return jsonify({
                'success': True,
                'message': 'Je bent succesvol afgemeld. Je ontvangt geen emails meer.'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Emailadres niet gevonden in ons systeem.'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Er is een fout opgetreden. Probeer het later opnieuw.'
        }), 500

@app.route('/health')
def health():
    """Health check endpoint voor hosting providers"""
    return jsonify({'status': 'ok'}), 200

@app.route('/api/export-gebruikers')
def export_gebruikers():
    """Export gebruikers data (beveiligd met API key)"""
    # Eenvoudige beveiliging: controleer API key in query parameter
    api_key = request.args.get('key', '')
    
    # Vervang dit met je eigen geheime API key
    # Je kunt deze instellen als environment variable op PythonAnywhere
    expected_key = os.environ.get('EXPORT_API_KEY', 'jouw-geheime-key-hier')
    
    if api_key != expected_key:
        return jsonify({
            'error': 'Ongeldige API key'
        }), 401
    
    # Laad en retourneer gebruikers data
    gebruikers, data = laad_gebruikers()
    return jsonify(data), 200

if __name__ == '__main__':
    # Voor lokale ontwikkeling
    app.run(debug=True, host='0.0.0.0', port=8000)
else:
    # Voor productie (bijv. PythonAnywhere, Heroku)
    # De hosting provider zal de app starten via WSGI
    pass







