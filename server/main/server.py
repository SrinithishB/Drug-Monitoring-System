from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# In-memory storage
temperature_data = []
rfid_data = []

@app.route('/')
def home():
    return 'Drug Monitoring Server Running ✅'

@app.route('/api/temperature', methods=['POST'])
def receive_temperature():
    data = request.json
    temperature = data.get('temperature')
    humidity = data.get('humidity')
    storage_id = data.get('storageID')
    timestamp = data.get('timestamp')
    
    print(f'📊 Temperature Data Received:')
    print(f'   Storage ID: {storage_id}')
    print(f'   Temperature: {temperature}°C')
    print(f'   Humidity: {humidity}%')
    
    # Check threshold
    TEMP_MIN = 2.0
    TEMP_MAX = 8.0
    HUM_MAX = 60
    is_violation = temperature < TEMP_MIN or temperature > TEMP_MAX or humidity > HUM_MAX
    
    if is_violation:
        print('   ⚠️  ALERT: Temperature or Humidity violation!')
    
    record = {
        'storageID': storage_id,
        'temperature': temperature,
        'humidity': humidity,
        'timestamp': timestamp,
        'isViolation': is_violation,
        'receivedAt': datetime.now().isoformat()
    }
    
    temperature_data.append(record)
    
    return jsonify({
        'success': True,
        'message': 'Data received',
        'isViolation': is_violation,
        'data': record
    })

@app.route('/api/rfid', methods=['POST'])
def receive_rfid():
    data = request.json
    tag_id = data.get('tagID')
    drug_name = data.get('drugName')
    location = data.get('location')
    timestamp = data.get('timestamp')
    
    print(f'🏷️  RFID Data Received:')
    print(f'   Tag ID: {tag_id}')
    print(f'   Drug: {drug_name}')
    print(f'   Location: {location}')
    
    record = {
        'tagID': tag_id,
        'drugName': drug_name,
        'location': location,
        'timestamp': timestamp,
        'receivedAt': datetime.now().isoformat()
    }
    
    rfid_data.append(record)
    
    return jsonify({
        'success': True,
        'message': 'RFID data logged',
        'data': record
    })

@app.route('/api/temperature', methods=['GET'])
def get_temperature():
    return jsonify({
        'success': True,
        'count': len(temperature_data),
        'data': temperature_data
    })

@app.route('/api/rfid', methods=['GET'])
def get_rfid():
    return jsonify({
        'success': True,
        'count': len(rfid_data),
        'data': rfid_data
    })

if __name__ == '__main__':
    print('╔════════════════════════════════════════╗')
    print('║  Drug Monitoring Server Started ✅      ║')
    print('║  Running on: http://localhost:5000     ║')
    print('╚════════════════════════════════════════╝')
    app.run(host='0.0.0.0', port=5000, debug=True)