# --- Endpoints de Alarmas ---
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
 
FRONTEND_ORIGINS = [
    "http://localhost:8080"       # Tu entorno local opcional
]

CORS(
    app,
    resources={r"/api/*": {"origins": FRONTEND_ORIGINS}},
    supports_credentials=True
)

CONEXIONES_FILE = 'conexiones.json'
NODOS_FILE = 'DWDM_Location.json'
ALARMAS_FILE = 'alarmas.json'
MANUAL_ALARMS_FILE = 'manual_alarms.json'
EQUIPOS_FILE = 'DWDM_Name.json'
HIDDEN_ALARMS_FILE = 'hidden_alarms.json'
ALARM_FILTER_FILE = 'alarm_filter.json'

def load_alarm_filter():
    if os.path.exists(ALARM_FILTER_FILE):
        with open(ALARM_FILTER_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_alarm_filter(filtro):
    with open(ALARM_FILTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(filtro, f, ensure_ascii=False)

def load_hidden_alarms():
    try:
        if os.path.exists(HIDDEN_ALARMS_FILE):
            with open(HIDDEN_ALARMS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading hidden alarms: {e}")
    return []

def save_hidden_alarms(hidden_keys):
    with open(HIDDEN_ALARMS_FILE, 'w', encoding='utf-8') as f:
        json.dump(list(hidden_keys), f, ensure_ascii=False)

def _load_nodos_data():
    nodos_json = load_nodos()
    return nodos_json.get('data', [])

def load_equipos():
    if os.path.exists(EQUIPOS_FILE):
        with open(EQUIPOS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            if isinstance(data, list):
                return {"data": data}
    return {"data": []}

def save_equipos(equipos):
    data = equipos
    if isinstance(equipos, dict):
        data = equipos.get('data', [])
    elif not isinstance(equipos, list):
        data = []
    with open(EQUIPOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_conexiones():
    if os.path.exists(CONEXIONES_FILE):
        with open(CONEXIONES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_conexiones(conexiones):
    with open(CONEXIONES_FILE, 'w', encoding='utf-8') as f:
        json.dump(conexiones, f, ensure_ascii=False, indent=2)

def load_nodos():
    if os.path.exists(NODOS_FILE):
        with open(NODOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"data": []}

def save_nodos(nodos):
    with open(NODOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(nodos, f, ensure_ascii=False, indent=2)

def load_alarmas():
    if os.path.exists(ALARMAS_FILE):
        with open(ALARMAS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_alarmas(alarmas):
    with open(ALARMAS_FILE, 'w', encoding='utf-8') as f:
        json.dump(alarmas, f, ensure_ascii=False, indent=2)

def load_manual_alarmas():
    if os.path.exists(MANUAL_ALARMS_FILE):
        with open(MANUAL_ALARMS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return []

def save_manual_alarmas(alarmas):
    with open(MANUAL_ALARMS_FILE, 'w', encoding='utf-8') as f:
        json.dump(alarmas, f, ensure_ascii=False, indent=2)

# --- Endpoints de Conexiones ---
@app.route('/api/conexiones', methods=['GET'])
def get_conexiones():
    nodos = _load_nodos_data()
    id_to_nombre = {str(n.get('ID_SITE')): n.get('NOMBRE') for n in nodos}
    conexiones = load_conexiones()
    enriched = []
    for conn in conexiones:
        copy_conn = dict(conn)
        n1 = str(copy_conn.get('id1') or copy_conn.get('nodo1') or '')
        n2 = str(copy_conn.get('id2') or copy_conn.get('nodo2') or '')
        copy_conn['id1'] = n1
        copy_conn['id2'] = n2
        copy_conn.pop('nodo1', None)
        copy_conn.pop('nodo2', None)
        copy_conn['nombre1'] = id_to_nombre.get(n1, copy_conn.get('nombre1') or copy_conn.get('fallback1') or '')
        copy_conn['nombre2'] = id_to_nombre.get(n2, copy_conn.get('nombre2') or copy_conn.get('fallback2') or '')
        enriched.append(copy_conn)
    return jsonify(enriched)

@app.route('/api/conexiones', methods=['POST'])
def add_conexion():
    data = request.json
    if not data:
        return jsonify({'error': 'sin datos'}), 400
    conexiones = load_conexiones()
    new_conn = {
        'id1': str(data.get('id1') or data.get('nodo1') or ''),
        'id2': str(data.get('id2') or data.get('nodo2') or ''),
        'tipo': data.get('tipo'),
        'nombre1': data.get('nombre1'),
        'nombre2': data.get('nombre2')
    }
    if not new_conn['id1'] or not new_conn['id2'] or not new_conn['tipo']:
        return jsonify({'error': 'faltan campos'}), 400
    exists = any(
        str(c.get('id1') or c.get('nodo1')) == new_conn['id1'] and
        str(c.get('id2') or c.get('nodo2')) == new_conn['id2'] and
        c.get('tipo') == new_conn['tipo']
        for c in conexiones
    )
    if not exists:
        conexiones.append(new_conn)
        save_conexiones(conexiones)
    return jsonify({'ok': True})

@app.route('/api/conexiones', methods=['DELETE'])
def delete_conexion():
    data = request.json
    conexiones = load_conexiones()
    id1 = str(data.get('id1') or data.get('nodo1') or '')
    id2 = str(data.get('id2') or data.get('nodo2') or '')
    tipo = data.get('tipo')
    conexiones = [
        c for c in conexiones
        if not (
            str(c.get('id1') or c.get('nodo1')) == id1 and
            str(c.get('id2') or c.get('nodo2')) == id2 and
            c.get('tipo') == tipo
        )
    ]
    save_conexiones(conexiones)
    return jsonify({'ok': True})

# --- Endpoints de Nodos ---
@app.route('/api/nodos', methods=['GET'])
def get_nodos():
    return jsonify(load_nodos())

@app.route('/api/nodos', methods=['POST'])
def update_nodo():
    data = request.json or {}
    nodos_json = load_nodos()
    nodos = nodos_json.get('data', [])
    target_id = data.get('_originalId') or data.get('ID_SITE')
    target_id_str = str(target_id) if target_id is not None else None
    data_to_save = dict(data)
    data_to_save.pop('_originalId', None)
    found = False
    if target_id_str is not None:
        for idx, nodo in enumerate(nodos):
            if str(nodo.get('ID_SITE')) == target_id_str:
                nodos[idx].update(data_to_save)
                found = True
                break
    if not found:
        nodos.append(data_to_save)
    nodos_json['data'] = nodos
    save_nodos(nodos_json)
    return jsonify({'ok': True})

@app.route('/api/nodos/<id_site>', methods=['DELETE'])
def delete_nodo(id_site):
    id_site_str = str(id_site)
    nodos_json = load_nodos()
    nodos = nodos_json.get('data', [])
    nodos = [n for n in nodos if str(n.get('ID_SITE')) != id_site_str]
    nodos_json['data'] = nodos
    save_nodos(nodos_json)

    equipos_json = load_equipos()
    equipos = equipos_json.get('data', [])
    equipos = [e for e in equipos if str(e.get('ID_SITE')) != id_site_str]
    equipos_json['data'] = equipos
    save_equipos(equipos_json)

    conexiones = load_conexiones()
    conexiones = [c for c in conexiones if str(c.get('id1') or c.get('nodo1')) != id_site_str and str(c.get('id2') or c.get('nodo2')) != id_site_str]
    save_conexiones(conexiones)

    return jsonify({'ok': True})

# --- Endpoints de Equipos ---
@app.route('/api/equipos', methods=['GET'])
def get_equipos():
    return jsonify(load_equipos())

@app.route('/api/equipos', methods=['POST'])
def add_equipo():
    data = request.json
    equipos_json = load_equipos()
    equipos = equipos_json.get('data', [])

    def nombre_equipo(entry):
        return entry.get('NOMBRE_EQUIPO') or entry.get('NOMBRE') or ''

    data_nombre = nombre_equipo(data)
    data_id = str(data.get('ID_SITE'))

    if data.get('_delete'):
        equipos = [eq for eq in equipos if not (str(eq.get('ID_SITE')) == data_id and nombre_equipo(eq) == data_nombre)]
    elif data.get('_originalNombre'):
        original_nombre = data.get('_originalNombre')
        for idx, equipo in enumerate(equipos):
            if str(equipo.get('ID_SITE')) == data_id and nombre_equipo(equipo) == original_nombre:
                equipos[idx].update(data)
                break
    else:
        found = False
        for idx, equipo in enumerate(equipos):
            if str(equipo.get('ID_SITE')) == data_id and nombre_equipo(equipo) == data_nombre:
                equipos[idx].update(data)
                found = True
                break
        if not found:
            equipos.append(data)

    equipos_json['data'] = equipos
    save_equipos(equipos_json)
    return jsonify({'ok': True})

@app.route('/api/equipos/<idsite>', methods=['DELETE'])
def delete_equipos_por_nodo(idsite):
    equipos_json = load_equipos()
    equipos = equipos_json.get('data', [])
    equipos = [eq for eq in equipos if eq.get('ID_SITE') != idsite]
    equipos_json['data'] = equipos
    save_equipos(equipos_json)
    return jsonify({'ok': True})

# --- Endpoints de Alarmas ---
@app.route('/api/alarmas', methods=['POST'])
def post_alarmas():
    alarmas = request.json
    save_alarmas(alarmas)
    return jsonify({'ok': True})

@app.route('/api/alarmas', methods=['GET'])
def get_alarmas():
    alarmas = load_alarmas()
    conexiones = load_conexiones()
    nodos = _load_nodos_data()
    id_to_nombre = {str(n.get('ID_SITE')): (n.get('NOMBRE') or '').strip().lower().replace(' ', '') for n in nodos}
    # Unificar alarmas por hora/minuto (independientemente del nodo)
    alarmas_por_hora = {}
    from datetime import datetime
    for alarma in alarmas:
        hora_raw = alarma.get('ULTIMA_HORA', '').replace('T', ' ').strip()
        try:
            # Parsear ignorando segundos, acepta 'YYYY-MM-DD HH:MM:SS' o 'YYYY-MM-DD HH:MM'
            dt = datetime.strptime(hora_raw, '%Y-%m-%d %H:%M:%S')
            hora = dt.strftime('%Y-%m-%d %H:%M')
        except Exception:
            try:
                dt = datetime.strptime(hora_raw, '%Y-%m-%d %H:%M')
                hora = dt.strftime('%Y-%m-%d %H:%M')
            except Exception:
                hora = hora_raw[:16]
        if hora not in alarmas_por_hora:
            alarmas_por_hora[hora] = []
        alarmas_por_hora[hora].append(alarma)

    alarmas_resultado = []
    for hora, alarmas_grupo in alarmas_por_hora.items():
        # Fusionar en un solo objeto
        nodos = set()
        nodosB = set()
        alarmas_texto = set()
        for a in alarmas_grupo:
            nodos.add(a.get('NE_NAME', ''))
            if a.get('TO', ''):
                nodosB.add(a.get('TO', ''))
            alarmas_texto.add(a.get('ALARMA', ''))
        evento = {
            'ULTIMA_HORA': hora,
            'NODOS': list(nodos),
            'NODOS_B': list(nodosB),
            'ALARMAS': list(alarmas_texto),
            'CONEXION_ALARMADA': False
        }
        # Marcar si hay conexión alarmada
        def normalizar(nombre):
            return nombre.strip().lower().replace(' ', '')
        for nodoA in nodos:
            for nodoB in nodosB:
                a = normalizar(nodoA)
                b = normalizar(nodoB)
                for conexion in conexiones:
                    id1 = str(conexion.get('id1') or conexion.get('nodo1') or '')
                    id2 = str(conexion.get('id2') or conexion.get('nodo2') or '')
                    cn1 = id_to_nombre.get(id1, normalizar(str(conexion.get('nodo1') or '')))
                    cn2 = id_to_nombre.get(id2, normalizar(str(conexion.get('nodo2') or '')))
                    if ((cn1 == a and cn2 == b) or (cn1 == b and cn2 == a)):
                        evento['CONEXION_ALARMADA'] = True
        alarmas_resultado.append(evento)
    return jsonify(alarmas_resultado)

# --- Endpoints de alarmas manuales ---
from uuid import uuid4
from datetime import datetime, timedelta

def _coerce_manual_alarm(data):
    if not isinstance(data, dict):
        return None
    id_site1 = str(data.get('id1') or data.get('nodo1') or '').strip()
    id_site2 = str(data.get('id2') or data.get('nodo2') or '').strip()
    tipo = (data.get('tipo') or '').strip().upper()
    if not id_site1 or not id_site2 or not tipo:
        return None
    expires_in = data.get('expires_in_minutes')
    try:
        expires_in = int(expires_in)
    except Exception:
        expires_in = 0
    expires_at = None
    if expires_in > 0:
        expires_at = (datetime.utcnow() + timedelta(minutes=expires_in)).isoformat()
    payload = {
        'id': data.get('id') or uuid4().hex,
        'id1': id_site1,
        'id2': id_site2,
        'tipo': tipo,
        'autor': data.get('autor') or 'manual',
        'nota': data.get('nota') or '',
        'created_at': data.get('created_at') or datetime.utcnow().isoformat()
    }
    if expires_at:
        payload['expires_at'] = expires_at
    return payload

def _purge_manual_alarmas(items):
    if not items:
        return []
    now = datetime.utcnow()
    cleaned = []
    for alarm in items:
        expires = alarm.get('expires_at')
        if expires:
            try:
                if datetime.fromisoformat(expires) < now:
                    continue
            except Exception:
                pass
        cleaned.append(alarm)
    return cleaned

@app.route('/api/manual-alarms', methods=['GET'])
def get_manual_alarms():
    nodos = _load_nodos_data()
    id_to_nodo = {str(n.get('ID_SITE')): n for n in nodos}
    items = _purge_manual_alarmas(load_manual_alarmas())
    save_manual_alarmas(items)
    enriched = []
    for alarm in items:
        enriched_alarm = dict(alarm)
        nodo1 = id_to_nodo.get(str(alarm['id1']))
        nodo2 = id_to_nodo.get(str(alarm['id2']))
        if nodo1:
            enriched_alarm['nodo1'] = nodo1
        if nodo2:
            enriched_alarm['nodo2'] = nodo2
        enriched.append(enriched_alarm)
    return jsonify(enriched)

@app.route('/api/manual-alarms', methods=['POST'])
def create_manual_alarm():
    data = request.json or {}
    alarm = _coerce_manual_alarm(data)
    if not alarm:
        return jsonify({'error': 'Datos incompletos'}), 400
    items = _purge_manual_alarmas(load_manual_alarmas())
    items.append(alarm)
    save_manual_alarmas(items)
    return jsonify(alarm)

@app.route('/api/manual-alarms/<alarm_id>', methods=['DELETE'])
def delete_manual_alarm(alarm_id):
    items = load_manual_alarmas()
    filtered = [a for a in items if a.get('id') != alarm_id]
    save_manual_alarmas(filtered)
    return jsonify({'ok': True})

@app.route('/api/manual-alarms', methods=['DELETE'])
def clear_manual_alarms():
    save_manual_alarmas([])
    return jsonify({'ok': True})

# --- Endpoints de Alarmas Ocultadas ---
@app.route('/api/hidden-alarms', methods=['GET'])
def get_hidden_alarms():
    try:
        return jsonify(load_hidden_alarms())
    except Exception as e:
        print(f"Error in get_hidden_alarms: {e}")
        return jsonify([])

@app.route('/api/hidden-alarms', methods=['POST'])
def update_hidden_alarms():
    data = request.json
    if isinstance(data, list):
        save_hidden_alarms(data)
    elif isinstance(data, dict):
        keys_list = data.get('keys')
        if keys_list is not None:
            save_hidden_alarms(set(keys_list))
        else:
            hidden_keys = set(load_hidden_alarms())
            action = data.get('action')
            key = data.get('key')
            if action == 'add' and key:
                hidden_keys.add(key)
            elif action == 'remove' and key:
                hidden_keys.discard(key)
            elif action == 'set':
                hidden_keys = set(data.get('keys', []))
            save_hidden_alarms(hidden_keys)
    return jsonify({'ok': True})

# --- Endpoints de Filtro de Alarmas ---
@app.route('/api/alarm-filter', methods=['GET'])
def get_alarm_filter():
    return jsonify(load_alarm_filter())

@app.route('/api/alarm-filter', methods=['POST'])
def update_alarm_filter():
    filtro = request.json
    if isinstance(filtro, list):
        save_alarm_filter(filtro)
    return jsonify({'ok': True})

if __name__ == '__main__':
    app.run(port=5050, debug=False)
