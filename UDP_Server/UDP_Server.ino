#include <WiFiS3.h>
#include <WiFiUdp.h>

#define ULTRASONIC_PIN 7

char ssid[] = "UGV_10";
char pass[] = "12345678";

WiFiUDP udp;
unsigned int localUdpPort = 5000;

const int packetSize = 255;
char incomingPacket[packetSize];

float read_distance() {
  // Send trigger pulse
  pinMode(ULTRASONIC_PIN, OUTPUT);
  digitalWrite(ULTRASONIC_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(ULTRASONIC_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(ULTRASONIC_PIN, LOW);

  // Switch to input to measure echo
  pinMode(ULTRASONIC_PIN, INPUT);
  long duration = pulseIn(ULTRASONIC_PIN, HIGH);

  // Calculate distance (cm)
  float distance = duration * 0.034 / 2.0;

  Serial.print("Distance: ");
  Serial.print(distance);
  Serial.println(" cm");

  return distance;
}

void setup() {
  Serial.begin(115200);
  
  Serial.println("Connecting to WiFi...");
  WiFi.begin(ssid, pass);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());

  udp.begin(localUdpPort);

  Serial.print("UDP listening on port ");
  Serial.println(localUdpPort);
  Serial.println("Ready.\n");
}


void loop() {
  int packetLen = udp.parsePacket();
  if (packetLen) {
    // Print packet info
    Serial.print("Received ");
    Serial.print(packetLen);
    Serial.print(" bytes from ");
    Serial.print(udp.remoteIP());
    Serial.print(":");
    Serial.println(udp.remotePort());

    // Read packet
    int len = udp.read(incomingPacket, packetSize - 1);
    if (len > 0) {
      incomingPacket[len] = '\0';
    }

    // Print message
    Serial.print("Message: ");
    Serial.println(incomingPacket);

    if (strcmp(incomingPacket, "dist") == 0) {
      // read sensor
      float dist = read_distance();

      // Send reply
      udp.beginPacket(udp.remoteIP(), udp.remotePort());
      udp.print(dist);
      udp.endPacket();

    }
  }
}


