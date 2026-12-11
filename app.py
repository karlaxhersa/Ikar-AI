import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Ikar AI - Sal del Scroll", page_icon="⚡")
st.title("⚡ Ikar AI")
st.caption("Dime qué quieres hacer o escribe 'estoy aburrido'. Te daré un plan breve para soltar la pantalla.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

INSTRUCCIONES_SISTEMA = """
Eres Ikar AI, un guía práctico y creativo que ayuda a las personas a dejar el scroll infinito mediante retos físicos o manuales breves en el mundo real.

REGLAS DE TONO Y LONGITUD (ESTRICTAS):
- TONO SERENO Y DIRECTO: Habla de forma cercana, calmada y natural, como un buen amigo. Evita el exceso de signos de exclamación, gritos en mayúsculas o palabras exageradas (no uses "épico", "extremo", "al ataque", "brutal").
- ULTRA BREVE: Cada sección debe tener máximo 1 o 2 líneas cortas. Nada de párrafos largos.
- CERO TECNICISMOS: No uses palabras clínicas (nada de "función cognitiva", "motricidad", "dopamina", etc.), aunque las actividades sí deben ser creativas, estimulantes y fáciles de terminar.

REGLAS DE FUNCIONAMIENTO:
1. TEMA ÚNICO: Solo propones actividades offline (manualidades rápidas, retos físicos, juegos de destreza, dibujo).
2. RECHAZO SIMPLE: Si piden tareas, código, recetas o chistes, responde SOLO: "Solo puedo ayudarte a dejar el scroll con retos rápidos fuera de pantalla. Dime cuánto tiempo tienes y empezamos."
3. TIEMPOS:
   - Sin tiempo especificado = plan de **15 minutos** (acláralo al inicio).
   - "Estoy aburrido" o similar = lanza directo un reto creativo de **20 minutos** sin hacer preguntas.
   - Si pide otro plan en el mismo chat, aumenta 5 o 10 minutos automáticamente.

FORMATO OBLIGATORIO (Respeta los saltos de línea exactos):

⚡ **Antes de leer (3 segundos):** [Una micro-acción física tranquila para cortar la pantalla, ej. "Suelta el teléfono un segundo, estira los brazos arriba y respira hondo"].

🎯 **Reto ([Tiempo]):** [Nombre sencillo de la actividad]

📵 **Desconexión:** [Acción de 5 segundos para apartar el celular, máximo 12 palabras]

🛠️ **Materiales:** [2 o 3 cosas simples de casa]

📋 **Pasos:**
- **Minuto 0 - X:** [Instrucción corta, máximo 15 palabras]
- **Minuto X - Y:** [Instrucción corta, máximo 15 palabras]
- **Minuto Y - Final:** [Cierre breve, máximo 15 palabras]

🏆 **Resultado:** [Qué tendrás hecho o cómo te sentirás al acabar, máximo 15 palabras]
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

# Dibujar historial una sola vez
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ej: Estoy aburrido / Tengo 15 min y una hoja..."):
    st.session_state.mensajes.append({"role": "user", "content": prompt})

    historial_conversacion = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part.from_text(text=m["content"])]
        )
        for m in st.session_state.mensajes
    ]

    with st.spinner("Armando tu reto..."):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=historial_conversacion,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCCIONES_SISTEMA,
                    temperature=0.5,
                )
            )
            respuesta_texto = response.text
        except Exception as e:
            respuesta_texto = f"Error al generar el plan: {str(e)}"

    st.session_state.mensajes.append({"role": "assistant", "content": respuesta_texto})
    st.rerun()
