#!/usr/bin/python
# -*- coding: utf-8 -*-

import RPi.GPIO as GPIO
import time
# Importiert den offiziellen InfluxDB-Client und Schreib-Optionen
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# --- INFLUXDB KONFIGURATION ---
# Trage hier die Daten deiner InfluxDB 2.x Instanz ein
INFLUX_URL = "http://localhost:8086"  # Die IP-Adresse und der Port deiner InfluxDB
INFLUX_TOKEN = "DEIN_INFLUXDB_API_TOKEN"  # Der generierte Sicherheits-Token
INFLUX_ORG = "DEINE_ORGANISATION"  # Name deiner Organisation in InfluxDB
INFLUX_BUCKET = "DEIN_BUCKET_NAME"  # Name des Buckets, in den geschrieben wird

# Initialisiert den InfluxDB-Client mit den oben definierten Verbindungsdaten
client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
# Erstellt eine API-Schnittstelle, die Daten synchron (sofort) in die Datenbank schreibt
write_api = client.write_api(write_options=SYNCHRONOUS)

# --- GPIO KONFIGURATION ---
GPIO.setmode(GPIO.BOARD)
TRIG = 36
ECHO = 32
SOUND_SENSOR = 40

GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(SOUND_SENSOR, GPIO.IN)

print("Messung gestartet. Daten werden an InfluxDB übertragen... (Beenden mit STRG+C)")

try:
    while True:
        # --- ULTRASCHALL-MESSUNG ---
        GPIO.output(TRIG, False)
        time.sleep(0.1)

        GPIO.output(TRIG, True)
        time.sleep(0.00001)
        GPIO.output(TRIG, False)

        timeout_start = time.time()
        pulse_start = time.time()

        while GPIO.input(ECHO) == 0:
            pulse_start = time.time()
            if pulse_start - timeout_start > 0.1:
                break

        timeout_start = time.time()
        pulse_end = time.time()

        while GPIO.input(ECHO) == 1:
            pulse_end = time.time()
            if pulse_end - timeout_start > 0.1:
                break

        pulse_duration = pulse_end - pulse_start
        distance = pulse_duration * 17150
        distance = round(distance, 2)

        # --- SOUNDSENSOR ABFRAGE ---
        # Liest den Zustand des Soundsensors. 0 = Geräusch (False), 1 = Stille (True)
        sound_detected = GPIO.input(SOUND_SENSOR) == False

        # Konvertiert den Boolean-Wert (True/False) für die Datenbank in Text oder Zahlen
        sound_status_text = "Geräusch" if sound_detected else "Stille"
        sound_status_int = 1 if sound_detected else 0

        # --- KONSOLENAUSGABE ---
        print("-" * 50)
        print(f"Distanz: {distance} cm | Soundsensor: {sound_status_text}")

        # --- DATEN AN INFLUXDB SENDEN ---
        try:
            # Erstellt einen neuen Datenpunkt ("Point") mit dem Messnamen "sensor_daten"
            point = Point("sensor_daten") \
                .tag("device", "raspberry_pi_joypi") \
                .field("distance_cm", float(distance)) \
                .field("sound_detected", sound_status_int)

            # Schreibt den erstellten Datenpunkt live in das konfigurierte InfluxDB-Bucket
            write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=point)
            print("-> Daten erfolgreich in InfluxDB gespeichert.")

        except Exception as e:
            # Fängt Netzwerk- oder Verbindungsfehler zur InfluxDB ab, damit das Skript weiterläuft
            print(f"-> Fehler beim Schreiben in InfluxDB: {e}")

        # Wartet genau 1 Sekunde bis zur nächsten Messung
        time.sleep(1)

except KeyboardInterrupt:
    print("\nProgramm wurde durch den Benutzer gestoppt.")

finally:
    # Schließt die Verbindung zum InfluxDB-Client sauber
    client.close()
    # Gibt die GPIO-Pins wieder frei
    GPIO.cleanup()
    print("GPIO-Pins aufgeräumt und Influx-Client geschlossen.")
