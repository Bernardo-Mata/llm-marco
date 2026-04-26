import os
import pickle
import numpy as np
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sklearn.metrics.pairwise import cosine_similarity

# ── Configurar Gemini ──────────────────────────────────────
print("Conectando con Gemini...")
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("¡Falta GEMINI_API_KEY en .env!")

genai.configure(api_key=api_key)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')
print("✅ IA generativa lista")

# ── Cargar modelo ML Clásico ───────────────────────────────
print("Cargando modelo de clasificación...")
with open("modelo/vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)
with open("modelo/svm_model.pkl", "rb") as f:
    modelo = pickle.load(f)
with open("modelo/respuestas.pkl", "rb") as f:
    respuestas_idx = pickle.load(f)
print("✅ Modelos locales listos")

# ── App ────────────────────────────────────────────────────
app = FastAPI(title="Chatbot Hey Banco — Javi", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Modelos de datos ───────────────────────────────────────
class Mensaje(BaseModel):
    texto: str

class Respuesta(BaseModel):
    respuesta: str
    intencion: str

# ── Lógica del bot (Buscador Local) ────────────────────────
FALLBACK = (
    "Lo siento, no entendí tu pregunta. Puedo ayudarte con "
    "tarjetas, transferencias, créditos, tu cuenta, saldos "
    "o movimientos. ¿En qué te puedo apoyar?"
)

def obtener_respuesta_base(texto: str):
    """Obtiene la respuesta dura y la intención de la base de datos local"""
    if not texto.strip():
        return FALLBACK, "ayuda_general"
    
    vec = vectorizer.transform([texto])
    intencion = modelo.predict(vec)[0]
    decision = modelo.decision_function(vec)[0]
    confianza = float(decision[list(modelo.classes_).index(intencion)])
    
    if confianza < -0.3:
        return FALLBACK, "ayuda_general"
        
    inputs_pool = respuestas_idx[intencion]['inputs']
    outputs_pool = respuestas_idx[intencion]['outputs']
    sims = cosine_similarity(vec, vectorizer.transform(inputs_pool))[0]
    
    return outputs_pool[int(np.argmax(sims))], intencion

# ── Endpoints ──────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}

# Hacemos la función 'async' para no bloquear el servidor mientras Gemini piensa
@app.post("/chat", response_model=Respuesta)
async def chat(mensaje: Mensaje):
    if not mensaje.texto or len(mensaje.texto.strip()) == 0:
        raise HTTPException(status_code=400, detail="Mensaje vacío")
        
    # 1. Buscamos la información oficial en tu base de datos
    respuesta_base, intencion = obtener_respuesta_base(mensaje.texto)
    
    # 2. Preparamos el contexto para Gemini
    if intencion == "ayuda_general":
        contexto_banco = "El usuario hizo una pregunta fuera de tu conocimiento. Ofrécele educadamente ayuda con tarjetas, transferencias, créditos o su cuenta."
    else:
        contexto_banco = respuesta_base

    # 3. Prompt Engineering: Damos personalidad y limitamos las alucinaciones
    prompt = f"""
    Eres 'Javi', el asistente virtual amigable, moderno y profesional de Hey Banco.
    
    Pregunta del cliente: "{mensaje.texto}"
    
    Información oficial de la base de datos que DEBES usar:
    "{contexto_banco}"
    
    Instrucciones estrictas:
    - Redacta una respuesta natural, conversacional y empática basada ÚNICAMENTE en la información oficial.
    - No inventes tasas, fechas, ni datos financieros que no estén en la información oficial.
    - Mantén la respuesta concisa y al grano.
    - Agrega estos pilares de atencion al cliente:
    -los pilares que quiere aplicar son los siguientes:

    -Empatia: debe ser empatico, detectar si el cliente esta enojado, triste, feliz, y por ejemplo si te cuenta de que tipo lo asaltaron y que necesita bloquear su tarjeta, debe ser empatico con la respuesta, en el sentdo de: lamentamos la situacion que presentaste esperemos te ecuentres bien, etc.

    -Escucha: si el cliente ya le brindo un dato o ya dio alguna informació, no se la debe solicitar de nuevo , ni preguntar lo mismo

    -confianza: para apoyarlo si requiere algun dato o preguntar mas, debe de especificarle para que lo requier

    -Garantia: al finalizar cada interaccion con el usiro, por ejemplo que le comente en que le ayudo, tipo, ejemplo:

    - gracias bot 
    - de nada (nombre de la persona), ha sido un placer apoyarte el dia de hoy con información sobre como solicitar una tarjeta de debito, ¿habria algo más en lo que te podamos apoyar?


    ahi aplicaria el otro pilar,
    ayuda adicional, despues de cada interaccion o respueta que refiera una despedida, dar la garantia y ahora si aplicar la ayuda adicional

    -tranquilidad: que por ningun motivo deje sin respuesta al usuario, obvio siempre cumpliendo con el nivel de la respuesta, un limite de tiempo
    """

    try:
        # 4. Generamos la respuesta con IA
        # Usamos generate_content_async para mantener FastAPI rápido
        respuesta_ia = await gemini_model.generate_content_async(prompt)
        texto_final = respuesta_ia.text
        
    except Exception as e:
        # 5. Sistema a prueba de fallos: Si se cae el internet o falla la API, 
        # enviamos la respuesta estática de tu modelo SVM para que el bot nunca se quede mudo.
        print(f"Error en Gemini: {e}")
        texto_final = respuesta_base

    return Respuesta(respuesta=texto_final, intencion=intencion)

# ── Archivos Estáticos ─────────────────────────────────────
# Cambiamos "/" por "/frontend" o movemos el mount al final 
# para que no bloquee las rutas internas de FastAPI como /docs o /redoc
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/img", StaticFiles(directory="img"), name="img")

@app.get("/login")
async def read_login():
    from fastapi.responses import FileResponse
    return FileResponse('static/login.html')

@app.get("/")
async def read_index():
    from fastapi.responses import FileResponse
    return FileResponse('static/index.html')
