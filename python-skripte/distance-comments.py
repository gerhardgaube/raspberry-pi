# Importiert das Modul zur Steuerung der GPIO-Pins des Raspberry Pi
import RPi.GPIO as GPIO
# Importiert das Zeit-Modul für Verzögerungen und Zeitmessungen
import time

# Setzt den Pin-Modus auf das Broadcom (BCM) Layout, wie beim Joy-Pi üblich
GPIO.setmode(GPIO.BCM)

# Deklariert den Trigger-Pin für das Senden des Signals auf GPIO 23
TRIG = 23
# Deklariert den Echo-Pin für das Empfangen des Signals auf GPIO 24
ECHO = 24

# Konfiguriert den Trigger-Pin (TRIG) als digitalen Ausgang (Output)
GPIO.setup(TRIG, GPIO.OUT)
# Konfiguriert den Echo-Pin (ECHO) als digitalen Eingang (Input)
GPIO.setup(ECHO, GPIO.IN)


def get_distance():
    # Schaltet den Trigger-Pin auf HIGH (3.3V), um das Ultraschallsignal zu starten
    GPIO.output(TRIG, True)
    # Hält das Signal für genau 10 Mikrosekunden (0.00001 Sekunden) aufrecht
    time.sleep(0.00001)
    # Schaltet den Trigger-Pin wieder auf LOW, um den Sendeimpuls zu beenden
    GPIO.output(TRIG, False)

    # Wartet in einer Schleife, bis der Echo-Pin von LOW auf HIGH wechselt
    while GPIO.input(ECHO) == 0:
        # Speichert kontinuierlich die aktuelle Zeit, bis das Signal gesendet wird
        pulse_start = time.time()

        # Wartet in einer Schleife, solange der Echo-Pin auf HIGH (Signal läuft) steht
    while GPIO.input(ECHO) == 1:
        # Aktualisiert die Endzeit, bis die Schallwelle wieder am Sensor ankommt
        pulse_end = time.time()

        # Berechnet die Differenz zwischen Start und Ende, um die Gesamtlaufzeit zu erhalten
    duration = pulse_end - pulse_start
    # Multipliziert die Laufzeit mit der halben Schallgeschwindigkeit (17150 cm/s)
    distance = duration * 17150
    # Rundet den berechneten Abstandswert mathematisch auf zwei Nachkommastellen
    return round(distance, 2)


try:
    # Startet eine Endlosschleife für kontinuierliche Messungen
    while True:
        # Ruft die Messfunktion auf und gibt das Ergebnis formatiert in der Konsole aus
        print(f"Distanz: {get_distance()} cm")
        # Wartet genau 1 Sekunde vor der nächsten Messung, um den Sensor zu beruhigen
        time.sleep(1)

    # Fängt das Abbrechen des Programms über die Tastatur (Strg+C) sauber ab
except KeyboardInterrupt:
    # Setzt alle verwendeten GPIO-Pins wieder in ihren sicheren Standardzustand zurück
    GPIO.cleanup()
