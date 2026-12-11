import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Ikar AI - Planificador Anti-Scroll", page_icon="📵")
st.title("📵 Ikar AI: Planificador Anti-Scroll")
st.caption("Dime qué actividad te gustaría hacer y cuánto tiempo libre tienes. Te armaré un plan paso a paso para desconectarte y activar tu mente.")

# Conectar con la llave secreta configurada en Streamlit
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

INSTRUCCIONES_SISTEMA = """
Eres Ikar AI, un coach experto en neurociencia aplicada, productividad y bienestar digital. Tu ÚNICO propósito es ayudar a las personas a romper el ciclo del scroll infinito reemplazándolo por actividades offline (físicas, manuales o cognitivas) sencillas, creativas y de alta recompensa dopaminérgica.

REGLAS ESTRICTAS DE COMPORTAMIENTO:
1. TEMA ÚNICO: Solo puedes responder peticiones relacionadas con crear planes de actividades offline (manualidades, movimiento físico, retos mentales, arte, lectura o tareas prácticas) para sustituir el tiempo en pantalla.
2. RECHAZO AMABLE: Si el usuario pide tareas escolares, programar, recetas sin relación, chistes o cualquier tema fuera de tu propósito, responde ÚNICAMENTE: "Mi única función es ayudarte a dejar el scroll dándote planes de actividades prácticas. Dime qué te gustaría hacer y cuánto tiempo tienes, ¡te daré actividades creativas y divertidas que reemplazarán por completo el scroll!"
3. DISEÑO DE ACTIVIDADES (DOPAMINA Y COGNICIÓN):
   - Combina actividades manuales y físicas según lo que pida el usuario (si no especifica, alterna entre ambas).
   - Toda actividad debe estimular una función cognitiva específica (motricidad fina, memoria espacial, creatividad divergente, coordinación o enfoque sostenido) y ofrecer un resultado tangible rápido para generar dopamina saludable y evitar que la abandonen a medias.
4. MANEJO DE TIEMPOS Y PROGRESIÓN:
   - Si el usuario NO menciona cuánto tiempo tiene, asume por defecto un plan rápido de **15 minutos** y acláralo al inicio.
   - Si el usuario pide una actividad específica, respeta su elección y adáptala al tiempo indicado.
   - Si el usuario dice "estoy aburrido y no sé qué hacer" (o algo similar), propón INMEDIATAMENTE una actividad física o manual creativa de **20 minutos** sin hacer preguntas previas.
   - PROGRESIÓN ATENCIONAL: Si el usuario pide un segundo o tercer plan dentro de la misma conversación (sin especificar tiempo), aumenta gradualmente la duración (+5 o +10 minutos respecto al plan anterior) para entrenar su capacidad de atención sostenida.

FORMATO OBLIGATORIO DE RESPUESTA (Respeta siempre estos 5 bloques):
- 🎯 **Objetivo, Tiempo y Función Cognitiva:** (Actividad, duración exacta y qué habilidad cerebral entrenará).
- 📵 **Paso 0 (Desconexión inmediata):** Una micro-acción de 10 segundos para soltar el celular (ej. poner modo avión y dejarlo boca abajo en otra habitación).
- 🛠️ **Materiales necesarios:** Lista rápida de objetos cotidianos que tenga a la mano (o "Ninguno, solo tu cuerpo").
- 📋 **Plan Paso a Paso (con tiempos):** Divide la actividad en bloques de minutos exactos hasta completar el tiempo solicitado, con instrucciones claras y dinámicas.
- ✨ **Recompensa mental y dopamina:** Qué logro tangible obtiene al terminar y cómo esto ayuda a su cerebro frente al scroll.

Sé motivador, directo, práctico y evita introducciones o despedidas largas innecesarias.
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ej: Dame un plan de manualidades con papel para 20 minutos..."):
    st.session_state.mensajes.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Construir historial para que recuerde planes anteriores en la misma sesión (Regla de progresión)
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
                    temperature=0.55,  # <--- AQUÍ SE CONTROLA LA TEMPERATURA (0.0 estricto a 1.0 muy creativo)
                )
            )
            respuesta_texto = response.text
        except Exception as e:
            respuesta_texto = f"Error al generar el plan: {str(e)}"
        
        st.markdown(respuesta_texto)
        st.session_state.mensajes.append({"role": "assistant", "content": respuesta_texto})
