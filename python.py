from flask import Flask, request, jsonify, make_response
import random
import string
import re
import os

app = Flask(__name__)

# Store scripts (use database in production)
scripts_db = {}

def generate_random_id():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=15))

ACCESS_DENIED_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Access Denied</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #0a0a0a;
            color: #e0e0e0;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            text-align: center;
        }
        .container {
            max-width: 600px;
            padding: 40px;
            border: 1px solid #ff4444;
            border-radius: 8px;
            background-color: #111111;
        }
        h1 {
            color: #ff4444;
        }
        hr {
            margin: 30px 0;
            border-color: #333;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Access Denied</h1>
        <p>This script is protected and cannot be viewed or copied from a browser.</p>
        <h2>PROTECTED CONTENT</h2>
        <p>This endpoint serves Lua scripts exclusively to authorized Roblox executors.</p>
        <p><strong>Browser access is not allowed</strong></p>
        <hr>
        <p><strong>Panda VSS</strong><br>Virtual Script Storage Protection</p>
    </div>
</body>
</html>"""

@app.after_request
def add_cors(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

@app.route('/api/protect', methods=['POST', 'OPTIONS'])
def protect():
    if request.method == 'OPTIONS':
        return '', 200
    
    data = request.json
    lua_source = data.get('lua_source', '').strip()
    
    if not lua_source:
        return jsonify({'success': False, 'error': 'No script provided'}), 400
    
    script_id = generate_random_id()
    scripts_db[script_id] = lua_source
    
    # Get base URL from environment or request
    base_url = os.environ.get('BASE_URL', request.host_url.rstrip('/'))
    protected_url = f"{base_url}/virtual/file/{script_id}"
    
    return jsonify({
        'success': True,
        'script_id': script_id,
        'url': protected_url,
        'executor_code': f'loadstring(game:HttpGet("{protected_url}"))()'
    })

@app.route('/virtual/file/<script_id>', methods=['GET'])
def get_script(script_id):
    user_agent = request.headers.get('User-Agent', '')
    is_browser = bool(re.search(r'Mozilla|Chrome|Safari|Firefox|Edge', user_agent))
    
    if is_browser:
        return make_response(ACCESS_DENIED_HTML), 403
    
    script = scripts_db.get(script_id)
    if script:
        return make_response(script, 200, {'Content-Type': 'text/plain'})
    return 'Error: Script not found', 404

@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({'status': 'ok', 'message': 'Panda VSS API is running'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)