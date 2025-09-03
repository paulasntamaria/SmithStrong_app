import json
import os
from datetime import datetime

DATA_FILE = "data_imc.json"

# --- Helpers para persistencia ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"users": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# --- Lógica de IMC y sugerencias ---
def calcular_imc(peso_kg, altura_m):
    if altura_m <= 0:
        raise ValueError("La altura debe ser mayor que 0.")
    return peso_kg / (altura_m * altura_m)

def categoria_imc(imc):
    if imc < 18.5:
        return "Bajo peso"
    elif imc < 25:
        return "Normal"
    elif imc < 30:
        return "Sobrepeso"
    else:
        return "Obesidad"

def sugerencia_dieta(imc_cat, condiciones):
    base = {
        "Bajo peso": "Aumentar calorías saludables. Comer proteínas en cada comida.",
        "Normal": "Mantener una dieta balanceada: proteínas, carbohidratos complejos, frutas y verduras.",
        "Sobrepeso": "Reducir calorías de azúcares y procesados; aumentar fibra y proteínas.",
        "Obesidad": "Plan hipocalórico supervisado por un profesional. Consultar médico."
    }[imc_cat]

    if "hipertensión" in condiciones:
        base += " Evitar sodio excesivo."
    if "diabetes" in condiciones:
        base += " Controlar carbohidratos; preferir bajos índices glucémicos."
    if "embarazo" in condiciones:
        base = "Seguir pautas de nutrición para embarazo. Consultar con obstetra/nutricionista."
    if "lesión" in condiciones:
        base += " Ajustar actividad física según recuperación."

    return base

def sugerencia_rutina(edad, genero, imc_cat, condiciones):
    edad = int(edad)
    if "embarazo" in condiciones:
        return "Ejercicios de bajo impacto, caminatas y recomendados por el obstetra."
    if edad < 16:
        return "Actividades lúdicas: juegos, natación, bicicleta, supervisión."
    if imc_cat in ("Sobrepeso", "Obesidad"):
        base = "Ejercicios de bajo impacto: caminar, bicicleta, natación. 3-4 veces/semana."
    else:
        base = "Cardio (3x/sem) + fuerza (2x/sem), sesiones de 30-60 min."

    if genero.lower() in ("m", "masculino"):
        base += " Incluir trabajo de fuerza progresivo."
    else:
        base += " Incluir fuerza con énfasis en movilidad y core."

    if "lesión" in condiciones:
        base += " Evitar impacto en zona lesionada."
    if "hipertensión" in condiciones:
        base += " Evitar isométricos intensos; cardio moderado."

    return base

def registrar_historial(data, user, peso, altura, imc, cat, condiciones, dieta, rutina):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = {
        "timestamp": now,
        "peso": peso,
        "altura": altura,
        "imc": round(imc, 2),
        "categoria": cat,
        "condiciones": condiciones,
        "dieta": dieta,
        "rutina": rutina
    }
    data["users"].setdefault(user, {}).setdefault("history", []).append(entry)
    save_data(data)
    return entry
