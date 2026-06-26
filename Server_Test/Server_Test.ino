
#include <WiFiS3.h>
#include <WiFiUdp.h>

// Primary network to connect to
const char* target_ssid = "UGV_10";
const char* target_password = "12345678";

// Fallback AP settings
const char* ap_ssid = "Arduino_AP";
const char* ap_password = "arduino123";

// UDP settings
WiFiUDP udp;
unsigned int localUdpPort = 5000;
const int packetSize = 255;
char incomingPacket[packetSize];

// HTTP server for WiFi setup
WiFiServer server(80);

// State variables
bool is_connected = false;
bool is_ap_mode = false;
String connected_ssid = "";

// Ultrasonic sensor pin
#define ULTRASONIC_PIN 7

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
  long duration = pulseIn(ULTRASONIC_PIN, HIGH, 30000); // 30ms timeout

  // Calculate distance (cm)
  if (duration == 0) return -1; // Timeout
  float distance = duration * 0.034 / 2.0;

  return distance;
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n=== Arduino WiFi + UDP Distance Sensor ===");
  
  // Try to connect to target network
  Serial.print("Attempting to connect to: ");
  Serial.println(target_ssid);
  
  WiFi.begin(target_ssid, target_password);
  
  int attempts = 0;
  while (attempts < 20 && WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  Serial.println();
  
  if (WiFi.status() == WL_CONNECTED) {
    // Successfully connected
    is_connected = true;
    connected_ssid = target_ssid;
    
    Serial.println("Connected to WiFi!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    
    // Start UDP server
    udp.begin(localUdpPort);
    Serial.print("UDP server listening on port ");
    Serial.println(localUdpPort);
    Serial.println("Ready for distance measurements.\n");
    
  } else {
    // Connection failed - start AP mode
    Serial.println("Connection failed!");
    Serial.println("Starting Access Point for WiFi setup...");
    
    WiFi.beginAP(ap_ssid, ap_password);
    is_ap_mode = true;
    
    Serial.print("AP created: ");
    Serial.println(ap_ssid);
    Serial.print("AP IP: ");
    Serial.println(WiFi.localIP());
    Serial.println("Connect to AP and visit: http://192.168.4.1/");
    
    // Start HTTP server for WiFi setup
    server.begin();
  }
}

void loop() {
  if (is_connected) {
    // Normal operation mode - handle UDP requests
    handleUDP();
    
  } else if (is_ap_mode) {
    // AP mode - handle HTTP setup requests
    handleHTTP();
  }
}

void handleUDP() {
  int packetLen = udp.parsePacket();
  
  if (packetLen) {
    // Read packet
    int len = udp.read(incomingPacket, packetSize - 1);
    if (len > 0) {
      incomingPacket[len] = '\0';
    }

    Serial.print("Received from ");
    Serial.print(udp.remoteIP());
    Serial.print(": ");
    Serial.println(incomingPacket);

    // Handle distance request
    if (strcmp(incomingPacket, "dist") == 0) {
      float dist = read_distance();
      
      Serial.print("Distance: ");
      Serial.print(dist);
      Serial.println(" cm");

      // Send reply
      udp.beginPacket(udp.remoteIP(), udp.remotePort());
      udp.print(dist);
      udp.endPacket();
    }
  }
}

void handleHTTP() {
  WiFiClient client = server.available();
  
  if (client) {
    Serial.println("HTTP client connected");
    
    String header = "";
    
    while (client.connected()) {
      if (client.available()) {
        char c = client.read();
        header += c;
        
        // End of HTTP request
        if (c == '\n' && header.endsWith("\r\n\r\n")) {
          
          // Parse credentials if submitted
          String ssid = extractParam(header, "ssid=");
          String password = extractParam(header, "password=");
          
          if (ssid.length() > 0 && password.length() > 0) {
            Serial.println("New credentials received:");
            Serial.println("SSID: " + ssid);
            
            // Try to connect with new credentials
            if (connectToWiFi(ssid, password)) {
              // Success - switch to UDP mode
              is_connected = true;
              is_ap_mode = false;
              connected_ssid = ssid;
              
              // Start UDP server
              udp.begin(localUdpPort);
              Serial.println("UDP server started");
            }
          }
          
          // Send response page
          sendSetupPage(client);
          break;
        }
      }
    }
    
    delay(10);
    client.stop();
  }
}

String extractParam(String header, String param) {
  int start = header.indexOf(param);
  if (start == -1) return "";
  
  start += param.length();
  int end = header.indexOf("&", start);
  if (end == -1) end = header.indexOf(" ", start);
  if (end == -1) end = header.indexOf("\r", start);
  
  String value = header.substring(start, end);
  value.replace("+", " ");
  value.replace("%20", " ");
  value.replace("%21", "!");
  value.replace("%40", "@");
  value.replace("%23", "#");
  
  return value;
}

bool connectToWiFi(String ssid, String password) {
  Serial.println("Attempting new connection...");
  
  // End AP mode
  WiFi.end();
  delay(1000);
  
  // Try to connect
  WiFi.begin(ssid.c_str(), password.c_str());
  
  int attempts = 0;
  while (attempts < 20 && WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  Serial.println();
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("Connected!");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());
    return true;
    
  } else {
    Serial.println("Connection failed - staying in AP mode");
    
    // Restart AP
    WiFi.beginAP(ap_ssid, ap_password);
    server.begin();
    
    return false;
  }
}

void sendSetupPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  
  client.println("<!DOCTYPE html><html><head>");
  client.println("<meta name='viewport' content='width=device-width,initial-scale=1'>");
  client.println("<title>Arduino WiFi Setup</title>");
  client.println("<style>");
  client.println("body{font-family:Arial;margin:20px;background:#f5f5f5}");
  client.println(".box{background:white;padding:30px;border-radius:8px;max-width:400px;margin:auto}");
  client.println("input{width:100%;padding:12px;margin:10px 0;border:2px solid #ddd;border-radius:4px;box-sizing:border-box;font-size:16px}");
  client.println("button{background:#4CAF50;color:white;padding:14px;width:100%;border:none;border-radius:4px;cursor:pointer;font-size:16px;margin-top:10px}");
  client.println("button:hover{background:#45a049}");
  client.println(".status{padding:15px;margin:20px 0;border-radius:4px;text-align:center}");
  client.println(".success{background:#d4edda;color:#155724}");
  client.println(".error{background:#f8d7da;color:#721c24}");
  client.println("h1{color:#333;text-align:center}");
  client.println("</style></head><body>");
  
  client.println("<div class='box'>");
  client.println("<h1>WiFi Setup</h1>");
  
  // Status message
  if (is_connected) {
    client.println("<div class='status success'>");
    client.println("✓ Connected to: " + connected_ssid + "<br>");
    client.println("IP: " + WiFi.localIP().toString() + "<br>");
    client.println("UDP Server: Port " + String(localUdpPort));
    client.println("</div>");
  } else {
    client.println("<div class='status error'>");
    client.println("⚠ Not connected<br>Enter WiFi credentials below");
    client.println("</div>");
  }
  
  // Form
  client.println("<form method='get'>");
  client.println("<label style='font-weight:bold'>WiFi Network:</label>");
  client.println("<input type='text' name='ssid' placeholder='Enter SSID' required>");
  client.println("<label style='font-weight:bold'>Password:</label>");
  client.println("<input type='password' name='password' placeholder='Enter Password' required>");
  client.println("<button type='submit'>Connect to Network</button>");
  client.println("</form>");
  
  client.println("<p style='text-align:center;color:#666;margin-top:30px;font-size:14px'>");
  client.println("UDP Distance Sensor Server<br>Port: " + String(localUdpPort));
  client.println("</p>");
  
  client.println("</div></body></html>");
}

