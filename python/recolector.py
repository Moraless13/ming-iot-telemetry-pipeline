import json
import os
import time
import requests
import paho.mqtt.client as mqtt

URL = "https://api.open-meteo.com/v1/forecast?latitude=36.8381&longitude=-2.4597&current=temperature_2m,relative_humidity_2m,surface_pressure"
BROKER = "mosquitto_ming"
PORT = int(os.getenv("MOSQUITTO_PORT", "1883"))
TOPIC = "almeria/clima"
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASS")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
if MQTT_USER and MQTT_PASS:
    client.username_pw_set(MQTT_USER, MQTT_PASS)
client.connect(BROKER, PORT, 60)
client.loop_start()

while True:
    try:
        respuesta = requests.get(URL, timeout=10)
        respuesta.raise_for_status()

        datos = respuesta.json()["current"]
        payload = json.dumps({
            "temperatura": datos["temperature_2m"],
            "humedad": datos["relative_humidity_2m"],
            "presion": datos["surface_pressure"]
        })
        client.publish(TOPIC, payload)
        print("Publicado:", payload, flush=True)
    except Exception as e:
        print("Error de conexion:", e, flush=True)

    time.sleep(300)