#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>

// Cấu hình WiFi
const char* ssid = "Hung";      // thay bằng WiFi của bạn
const char* password = "244466666";  // thay bằng mật khẩu

ESP8266WebServer server(80);

#define RELAY_PIN D1   // Relay gắn chân D1 (GPIO5)
bool relayState = false;

void handleRoot() {
  server.send(200, "text/plain", "ESP8266 Relay Controller");
}

void handleRelay() {
  if (server.hasArg("state")) {
    String state = server.arg("state");
    if (state == "on") {
      digitalWrite(RELAY_PIN, LOW);  // module relay thường active LOW
      relayState = true;
      server.send(200, "text/plain", "Relay ON");
    } else if (state == "off") {
      digitalWrite(RELAY_PIN, HIGH);
      relayState = false;
      server.send(200, "text/plain", "Relay OFF");
    } else {
      server.send(400, "text/plain", "Sai tham so! Dung: /relay?state=on hoac off");
    }
  } else {
    server.send(400, "text/plain", "Thieu tham so! Dung: /relay?state=on hoac off");
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH); // Relay OFF ban đầu

  WiFi.begin(ssid, password);
  Serial.println("Dang ket noi WiFi...");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.print("Da ket noi, IP ESP8266: ");
  Serial.println(WiFi.localIP());

  server.on("/", handleRoot);
  server.on("/relay", handleRelay);

  server.begin();
  Serial.println("Web server da bat dau!");
}

void loop() {
  server.handleClient();
}
