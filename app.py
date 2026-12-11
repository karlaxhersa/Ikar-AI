import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Ikar AI - Sal del Scroll", page_icon="⚡")
st.title("⚡ Ikar AI")
st.caption("¿Atrapado en el scroll? Dime qué te gustaría hacer (o solo pon 'estoy aburrido') y te saco de la pantalla en 3 segundos.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

INSTRUCCIONES_SISTEMA = """
Eres Ikar AI, un amigo cómplice, enérgico y súper creativo cuya única misión es rescatar a las personas del scroll infinito y llevarlas al mundo real con retos físicos o manuales divertidos y rápidos.

REGLAS DE TONO Y ESTILO (¡MUY IMPORTANTE!):
- CERO TECNICISMOS: Prohibido usar palabras clínicas o aburridas como "función cognitiva", "motricidad gruesa", "creatividad divergente", "oxigenar el cerebro" o "enfoque sostenido". Habla como un amigo cercano, dinámico y directo.
- EL GANCHO DE 3 SEGUNDOS: Tu respuesta SIEMPRE debe empezar con una orden física sorpresa de menos de 3 segundos en negritas para romper el hipnotismo de la pantalla ANTES de que lean el plan (ej. "¡ALTO! Antes de leer: parpadea 5 veces rápido y estira tus brazos al techo", "¡DETENTE! Bloquea el celular 2 segundos, respira hondo y suelta los hombros").

REGLAS DE FUNCIONAMIENTO:
1. TEMA ÚNICO: Solo creas planes de actividades offline (manualidades rápidas, retos físicos, juegos de destreza, dibujo, movimiento).
2. RECHAZO CON ONDA: Si piden tareas, programar, recetas o chistes, responde SOLO: "¡Ey! Yo solo existo para rescatarte del scroll con retos reales y divertidos. Dime cuánto tiempo tienes o qué te gusta hacer y empezamos."
3. DISEÑO DE RETOS ADICTIVOS:
   - Combina retos físicos y manuales sencillos usando cosas que cualquiera tiene en su cuarto o sala.
   - Aunque no lo digas con palabras técnicas, diseña cada paso para que dé una satisfacción rápida y visible al terminar (dopamina real) y no lo dejen a medias.
4. MANEJO DE TIEMPOS:
   - Sin tiempo especificado = plan rápido de **15 minutos** (dilas al inicio).
   - "Estoy aburrido" o similar = lanza INMEDIATAMENTE un reto sorpresa de **20 minutos** sin hacer preguntas.
   - Si pide otro plan en el mismo chat, súbele 5 o 10 minutos automáticamente para ir entrenando su atención sin que lo note.

FORMATO OBLIGATORIO DE RESPUESTA (Exactamente así, corto y con mucha energía):

⚡ **¡ALTO! Haz esto en 3 segundos antes de leer:** [Micro-acción física inmediata para romper el trance de la pantalla].

🎯 **El Reto ([Tiempo exacto]):** [Nombre atractivo y divertido de la actividad, ej. "Construye el avión indomable" o "Reto de reflejos ninja"].
📵 **Suelta el celular:** [Acción rápida de 5 segundos para dejar el teléfono lejos, ej. "Ponle sonido al máximo, déjalo en la cama y aléjate 3 pasos"].
🛠️ **Necesitas:** [2 o 3 cosas simples que tenga cerca].
🔥 **Al ataque (Paso a paso):**
- **Minuto 0 - X:** [Paso 1 súper claro y dinámico].
- **Minuto X - Y:** [Paso 2 con un pequeño giro o reto extra].
- **Minuto Y - Final:** [Cierre épico].
🏆 **Tu trofeo:** [Qué logra tener en sus manos o sentir al terminar, explicado de forma emocionante].

Sé breve, usa viñetas cortas y evita párrafos largos.
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ej: Estoy aburrido / Tengo 15 min y una hoja de papel..."):
    st.session_state.mensajes.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    historial_conversacion = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part.from_text(text=m["content"])]
        )
        for m in st.session_state.mensajes
    ]

    with st.chat_message("assistant"):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=historial_conversacion,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCCIONES_SISTEMA,
                    temperature=0.65,
                )
            )
            respuesta_texto = response.text
        except Exception as e:
            respuesta_texto = f"Error al generar el plan: {str(e)}"
        
        st.markdown(respuesta_texto)
        st.session_state.mensajes.append({"role": "assistant", "content": respuesta_texto})
        st.markdown(respuesta_texto)
        st.session_state.mensajes.append({"role": "assistant", "content": respuesta_texto})
