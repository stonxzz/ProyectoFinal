from machine import UART, Pin
import network
import time
import ujson
import urequests  # necesitas urequests.py en la Pico

# ---------- CONFIGURACIÓN Wi-Fi ----------
SSID = ""
PASSWORD = ""

FIREBASE_URL = "https://caja-seguridad-default-rtdb.firebaseio.com/lecturas.json"

# Cada cuántos segundos quieres guardar en Firebase
INTERVALO_ENVIO = 5   # 5 segundos

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Conectando a Wi-Fi...")
while not wlan.isconnected():
    time.sleep(0.5)
print("Conectado. IP:", wlan.ifconfig()[0])

uart = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1))
print("Esperando datos del Arduino...")

buffer = ""
ultimo_envio = time.time()  # segundos

while True:
    if uart.any():
        raw = uart.read()
        if not raw:
            continue

        try:
            chunk = raw.decode("utf-8")
        except:
            chunk = "".join(chr(b) for b in raw if 32 <= b <= 126)

        buffer += chunk

        while "}" in buffer:
            start = buffer.find("{")
            end = buffer.find("}", start)

            if start == -1 or end == -1:
                buffer = buffer[end + 1:] if end != -1 else ""
                break

            text = buffer[start:end + 1]
            buffer = buffer[end + 1:]

            try:
                data = ujson.loads(text)

                # ¿Ya pasó suficiente tiempo desde el último envío?
                ahora = time.time()
                if ahora - ultimo_envio < INTERVALO_ENVIO:
                    # solo lo ignoramos, seguimos leyendo
                    continue

                ultimo_envio = ahora

                data["pico_ts"] = ahora

                print("Enviando a Firebase:", data)
                headers = {"Content-Type": "application/json"}
                resp = urequests.post(
                    FIREBASE_URL, data=ujson.dumps(data), headers=headers
                )
                print("Status Firebase:", resp.status_code)
                resp.close()

            except Exception as e:
                print("Error al procesar JSON:", e)

    time.sleep(0.05)
