from flask import Flask, jsonify, render_template
import requests

app = Flask(__name__)

FIREBASE_URL = "https://caja-seguridad-default-rtdb.firebaseio.com/lecturas.json"
ULTIMAS_MUESTRAS = 20  # para estadísticas y gráficas


def obtener_datos():
    resp = requests.get(FIREBASE_URL)
    if resp.status_code != 200:
        print("Error al conectar con Firebase:", resp.status_code)
        return []

    data = resp.json() or {}
    registros = []

    for key, val in data.items():
        reg = {
            "id": key,
            "t": float(val.get("t", 0)),
            "pico_ts": float(val.get("pico_ts", 0)),
            "puerta": int(val.get("puerta", 0)),
            "tilt": int(val.get("tilt", 0)),
            "vibra": int(val.get("vibra", 0)),
            "ir_estado": int(val.get("ir_estado", 0)),
            "ir_raw": float(val.get("ir_raw", 0)),
            "ir_dist_raw": float(val.get("ir_dist_raw", 0)),  # Agregar campo ir_dist_raw
        }
        registros.append(reg)

    registros.sort(key=lambda r: r["t"])
    registros = registros[-ULTIMAS_MUESTRAS:]
    return registros


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/datos")
def api_datos():
    registros = obtener_datos()
    if not registros:
        return jsonify({"ok": False, "mensaje": "Sin datos"})

    total = len(registros)

    # --- estadísticas ---
    suma_puerta = sum(r["puerta"] for r in registros)
    suma_tilt = sum(r["tilt"] for r in registros)
    suma_vibra = sum(r["vibra"] for r in registros)
    suma_ir = sum(r["ir_estado"] for r in registros)

    porcentajes = {
        "puerta_abierta": 100 * suma_puerta / total,
        "tilt": 100 * suma_tilt / total,
        "vibra": 100 * suma_vibra / total,
        "ir_activo": 100 * suma_ir / total,
    }

    eventos = {"puerta": 0, "tilt": 0, "vibra": 0, "ir": 0}
    for i in range(1, total):
        prev = registros[i - 1]
        curr = registros[i]
        if prev["puerta"] == 0 and curr["puerta"] == 1:
            eventos["puerta"] += 1
        if prev["tilt"] == 0 and curr["tilt"] == 1:
            eventos["tilt"] += 1
        if prev["vibra"] == 0 and curr["vibra"] == 1:
            eventos["vibra"] += 1
        if prev["ir_estado"] == 0 and curr["ir_estado"] == 1:
            eventos["ir"] += 1

    # --- series para las gráficas ---
    serie_t = [r["t"] / 1000.0 for r in registros]
    serie_puerta = [r["puerta"] for r in registros]
    serie_tilt = [r["tilt"] for r in registros]
    serie_vibra = [r["vibra"] for r in registros]
    serie_ir = [r["ir_estado"] for r in registros]
    serie_ir_dist_raw = [r.get("ir_dist_raw", 0) for r in registros]  # Agregar serie de IR distancia raw

    # --- últimas lecturas para la tabla (solo 50, ordenadas de más nueva a más vieja) ---
    ultimas = registros[-50:]
    ultimas = list(reversed(ultimas))

    lecturas = [
        {
            "t_s": r["t"] / 1000.0,
            "puerta": r["puerta"],
            "tilt": r["tilt"],
            "vibra": r["vibra"],
            "ir_estado": r["ir_estado"],
        }
        for r in ultimas
    ]

    return jsonify(
        {
            "ok": True,
            "total_muestras": total,
            "eventos": eventos,
            "porcentajes": porcentajes,
            "lecturas": lecturas,
            "serie": {
                "t": serie_t,
                "puerta": serie_puerta,
                "tilt": serie_tilt,
                "vibra": serie_vibra,
                "ir": serie_ir,
                "ir_dist_raw": serie_ir_dist_raw,
            },
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
