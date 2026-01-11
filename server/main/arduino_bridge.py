import serial
import serial.tools.list_ports
import requests
import json
import time
import sys

# Server URL
SERVER_URL = 'http://localhost:5000/api/rfid'

def find_arduino():
    """Automatically find Arduino port"""
    print('🔍 Searching for Arduino...')
    ports = serial.tools.list_ports.comports()
    
    for port in ports:
        print(f'   Found: {port.device} - {port.description}')
        
        # Look for Arduino, CH340, or USB Serial
        if any(keyword in port.description.upper() for keyword in ['ARDUINO', 'CH340', 'USB', 'SERIAL']):
            return port.device
    
    return None

def main():
    print('\n╔════════════════════════════════════════╗')
    print('║  Arduino → Server Bridge               ║')
    print('║  RFID Data Forwarder                   ║')
    print('╚════════════════════════════════════════╝\n')
    
    # Auto-detect Arduino
    port = find_arduino()
    
    if not port:
        print('❌ No Arduino found!')
        print('\n Available ports:')
        ports = serial.tools.list_ports.comports()
        for p in ports:
            print(f'   - {p.device}: {p.description}')
        
        print('\n💡 Manually enter COM port (e.g., COM3):')
        port = input('   Port: ').strip()
    
    print(f'\n✅ Using port: {port}')
    print(f'📡 Server: {SERVER_URL}\n')
    
    try:
        # Connect to Arduino
        print('🔗 Connecting to Arduino...')
        ser = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)  # Wait for connection
        print('✅ Connected!\n')
        
        print('Listening for RFID scans...')
        print('='*50 + '\n')
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                
                # Check if it's JSON
                if line.startswith('{') and line.endswith('}'):
                    try:
                        data = json.loads(line)
                        
                        print(f'🏷️  RFID Scanned:')
                        print(f'   Drug: {data.get("drugName", "Unknown")}')
                        print(f'   Location: {data.get("location", "Unknown")}')
                        print(f'   Tag ID: {data.get("tagID", "Unknown")}')
                        
                        # Send to server
                        print('   📡 Sending to server...', end=' ')
                        
                        response = requests.post(SERVER_URL, json=data, timeout=5)
                        
                        if response.status_code == 200:
                            print('✅ Success!')
                        else:
                            print(f'❌ Error: {response.status_code}')
                        
                        print('='*50 + '\n')
                        
                    except json.JSONDecodeError:
                        print(f'⚠️  Invalid JSON: {line}')
                    except requests.exceptions.RequestException as e:
                        print(f'❌ Server error: {e}')
                    except Exception as e:
                        print(f'❌ Error: {e}')
                
                # Print non-JSON output from Arduino
                elif line and not line.startswith('='):
                    print(f'Arduino: {line}')
    
    except serial.SerialException as e:
        print(f'\n❌ Serial error: {e}')
        print('\n💡 Troubleshooting:')
        print('   1. Close Arduino IDE Serial Monitor')
        print('   2. Unplug and replug Arduino USB cable')
        print('   3. Check Device Manager for correct port')
        print('   4. Try running as Administrator')
    
    except KeyboardInterrupt:
        print('\n\n👋 Bridge stopped by user')
    
    except Exception as e:
        print(f'\n❌ Error: {e}')
    
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print('🔌 Serial connection closed')

if __name__ == '__main__':
    main()