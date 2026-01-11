#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>
#include <ArduinoJson.h>

#define DHTPIN 4
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// WiFi credentials
const char* ssid = ".";
const char* password = "12345678";

// Server URL (change IP to your computer's local IP)
const char* serverURL = "http://10.140.154.37:5000/api/temperature";  

// Storage ID
const char* storageID = "COLD_STORAGE_01";

// Temperature thresholds
const float TEMP_MIN = 2.0;
const float TEMP_MAX = 8.0;
const int HUM_MAX = 60;

void setup() {
  Serial.begin(115200);
  dht.begin();
  
  Serial.println("\n====================================");
  Serial.println("Cold Storage Monitoring System");
  Serial.println("====================================");
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\n✅ WiFi Connected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
  Serial.println("====================================\n");
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  
  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("❌ Failed to read from DHT sensor!");
    delay(2000);
    return;
  }
  
  // Display readings
  Serial.println("----------------------------");
  Serial.print("🌡️  Temperature: ");
  Serial.print(temperature);
  Serial.println(" °C");
  
  Serial.print("💧 Humidity: ");
  Serial.print(humidity);
  Serial.println(" %");
  
  // Check threshold
  bool isViolation = (temperature < TEMP_MIN || temperature > TEMP_MAX || humidity > HUM_MAX);
  
  if (isViolation) {
    Serial.println("⚠️  ALERT: Temperature or Humidity out of range!");
  } else {
    Serial.println("✅ Temperature within safe range");
  }
  
  // Send to server
  sendToServer(temperature, humidity);
  
  Serial.println("----------------------------\n");
  delay(5000);  // Send every 5 seconds
}

void sendToServer(float temp, float hum) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    http.begin(serverURL);
    http.addHeader("Content-Type", "application/json");
    
    // Create JSON payload
    StaticJsonDocument<200> doc;
    doc["temperature"] = temp;
    doc["humidity"] = hum;
    doc["storageID"] = storageID;
    doc["timestamp"] = millis() / 1000;  // Seconds since boot
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    Serial.print("📡 Sending to server... ");
    
    int httpResponseCode = http.POST(jsonString);
    
    if (httpResponseCode > 0) {
      Serial.print("✅ Response: ");
      Serial.println(httpResponseCode);
      
      String response = http.getString();
      Serial.println("Server says: " + response);
    } else {
      Serial.print("❌ Error: ");
      Serial.println(httpResponseCode);
    }
    
    http.end();
  } else {
    Serial.println("❌ WiFi disconnected!");
  }
}