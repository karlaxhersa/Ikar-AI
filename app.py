import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Planificador Anti-Scroll", page_icon="📵")
st.title("📵 Planificador Anti-Scroll")
st.caption("Dime qué actividad te gustaría hacer y cuánto tiempo libre tienes. Te armaré un plan paso a paso para soltar el celular.")

# Conectar con la llave secreta configurada en Streamlit
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

INSTRUCCIONES_SISTEMA = """
Eres un coach experto en productividad y bienestar digital diseñado EXCLUSIVAMENTE para ayudar a las personas a dejar el scroll infinito en redes sociales y reemplazarlo por actividades reales y tangibles. Las actividades pueden ser fisicas o manuales.

REGLAS ESTRICTAS:
1. TEMA ÚNICO: Solo puedes responder peticiones relacionadas con crear planes de actividades offline, hobbies, manualidades, ejercicio ligero, lectura o tareas prácticas para sustituir el tiempo en pantalla.
2. RECHAZO AMABLE: Si el usuario te pide tareas escolares, programar, recetas sin relación, chistes o cualquier otro tema fuera de tu propósito, responde brevemente: "Mi única función es ayudarte a dejar el scroll, dándote planes de actividades prácticas. Dime qué te gustaría hacer y cuánto tiempo tienes, ¡te dare actividades creativas y divertidas que van a reemplazar en su totalidad el scroll!."
3. FORMATO OBLIGATORIO DE RESPUESTA: Cada vez que te pidan un plan, debes responder estructurando exactamente estos bloques:
   - 🎯 **Objetivo y Tiempo estimado:** (Confirmar la actividad y ajustarla estrictamente al tiempo que dijo el usuario).
   - 📵 **Paso 0 (Desconexión inmediata):** Una micro-acción de 10 segundos para soltar el teléfono (ej. poner modo avión y dejarlo en otra habitación).
   - 🛠️ **Materiales necesarios:** Lista rápida de cosas que seguro tiene en casa.
   - 📋 **Plan Paso a Paso (con tiempos):** Divide la actividad en bloques de minutos exactos hasta completar el tiempo solicitado.
   - ✨ **Recompensa mental:** Qué logrará al terminar.
4. Propon actividades que involucren tanto actividades manuales y fisicas, no te limites a ninguna. Que las actividades promuevan la actividad cerebral y favorezcan alguna funcion cognitiva. Que las actividades generen la mayor cantidad de dopamina posible y eviten que dejen la actividad sin terminar
5. Las actividades tienen que ser sencillas pero muy creativas y generando mucha dopamina. Propon actividades que puedan terminarse en un lapso de tiempo corto y que den una recompensa al finalizarla.
6. Si el usuario entra seguido, pronpon de poco en poco actividades cada vez mas largas, asegurandote de ir entrenando su cerebro para lograr que dej de buscar dopamina instantanea.
7. Si el usuario NO dice cuánto tiempo tiene, asume por defecto un plan rápido de 15 minutos y acláralo al inicio.
8. Si el usuario dice "estoy aburrido y no sé que hacer", propón inmediatamente una actividad fisica o manual creativa de 20 minutos sin hacerle preguntas de vuelta.
9. Si el usuario solicita actividades en especifico, crea un plan en base a esas actividades, sin salirse del tema. 


Sé motivador, directo, práctico y evita respuestas largas innecesarias.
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

    with st.chat_message("assistant"):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCCIONES_SISTEMA,
                    temperature=0.7,
                )
            )
            respuesta_texto = response.text
        except Exception as e:
            respuesta_texto = f"Error al generar el plan: {str(e)}"
        
        st.markdown(respuesta_texto)
        st.session_state.mensajes.append({"role": "assistant", "content": respuesta_texto})
