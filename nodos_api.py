from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

NODOS_FILE = 'nodos_modificados.json'

# --- Nodos API ---
def load_nodos():
    if os.path.exists(NODOS_FILE):
        with open(NODOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_nodos(nodos):
    with open(NODOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(nodos, f, ensure_ascii=False, indent=2)

@app.route('/api/nodos', methods=['GET'])
def get_nodos():
    return jsonify(load_nodos())

@app.route('/api/nodos', methods=['POST'])
def update_nodo():
    data = request.json
    nodos = load_nodos()
    # Buscar nodo por nombre
    found = False
    for idx, nodo in enumerate(nodos):
        if nodo.get('NOMBRE') == data.get('NOMBRE'):
            nodos[idx].update(data)
            found = True
            break
    if not found:
        nodos.append(data)
    save_nodos(nodos)
    return jsonify({'ok': True})

# --- Integrar con el backend principal ---
# (Puedes copiar este bloque al backend.py principal)
