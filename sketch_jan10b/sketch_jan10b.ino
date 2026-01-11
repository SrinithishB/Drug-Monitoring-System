#include <SPI.h>
#include <MFRC522.h>

#define SS_PIN 10
#define RST_PIN 9
MFRC522 rfid(SS_PIN, RST_PIN);

String currentLocation = "Pharmacy";

void setup() {
  Serial.begin(9600);
  SPI.begin();
  rfid.PCD_Init();
  
  Serial.println("====================================");
  Serial.println("RFID Drug Traceability System");
  Serial.println("====================================");
  Serial.println("Current Location: " + currentLocation);
  Serial.println("Scan drug to track...\n");
}

void loop() {
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) {
    return;
  }
  
  // Read tag ID
  String tagID = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    tagID += String(rfid.uid.uidByte[i] < 0x10 ? "0" : "");
    tagID += String(rfid.uid.uidByte[i], HEX);
  }
  tagID.toUpperCase();
  
  String drugName = getDrugName(tagID);
  unsigned long timestamp = millis() / 1000;
  
  // Send JSON to Serial (can be read by Python script)
  Serial.print("{");
  Serial.print("\"tagID\":\"" + tagID + "\",");
  Serial.print("\"drugName\":\"" + drugName + "\",");
  Serial.print("\"location\":\"" + currentLocation + "\",");
  Serial.print("\"timestamp\":" + String(timestamp));
  Serial.println("}");
  
  rfid.PICC_HaltA();
  delay(2000);
}

String getDrugName(String tagID) {
  // Map your actual RFID tag IDs here
  if (tagID == "YOUR_TAG_1_ID") return "Insulin Batch-001";
  if (tagID == "YOUR_TAG_2_ID") return "Vaccine Batch-002";
  if (tagID == "YOUR_TAG_3_ID") return "Biologics Batch-003";
  return "Unknown Drug [" + tagID + "]";
}