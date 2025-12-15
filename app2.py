# Para la ejecución: pip install flet openai python-dotenv (.\venv\Scripts\activate) e instalar (pip install flet)
import flet
from flet import Stack, Image, alignment, Column, Text
from flet import (
    Page, Text, ElevatedButton, Column, TextField, Colors, Container,
    Row, TextStyle, Image, Markdown
)
from openai import OpenAI
from dotenv import load_dotenv
import os
import re
import json
from data_ucv import ucv_data

# Cargar claves desde .env
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Cargar preguntas frecuentes desde faq.json
with open("faq.json", "r", encoding="utf-8") as f:
    faqs = json.load(f)

# Buscar respuesta en archivo faq.json
def buscar_en_faqs(mensaje):
    mensaje = mensaje.lower()
    for item in faqs:
        if item["pregunta"] in mensaje:
            return item["respuesta"]
    return None

# Buscar respuesta local (datos exactos)
def buscar_respuesta_local(mensaje):
    mensaje = mensaje.lower()

    if "teléfono" in mensaje or "número" in mensaje:
        return f"📞 El número de contacto es: {ucv_data['telefono']}"
    if "whatsapp" in mensaje:
        return f"📱 Escríbenos al WhatsApp: {ucv_data['whatsapp']}"
    if "dirección" in mensaje or "dónde queda" in mensaje:
        return f"📍 La sede Los Olivos está en: {ucv_data['direccion']}"
    if "horario" in mensaje or "atención" in mensaje:
        return f"🕒 Horario de atención: {ucv_data['horarios']['atencion_general']}"

    for escuela, enlace in ucv_data["zoom"].items():
        if escuela in mensaje:
            return f"🔗 Zoom de {escuela.title()}: {enlace}"

    if "mapa" in mensaje or "plano" in mensaje:
        return "mapa"

    if "facebook" in mensaje:
        return f"🌐 Facebook: {ucv_data['redes']['facebook']}"
    if "youtube" in mensaje:
        return f"▶️ YouTube: {ucv_data['redes']['youtube']}"
    if "instagram" in mensaje:
        return f"📸 Instagram: {ucv_data['redes']['instagram']}"
    if "linkedin" in mensaje:
        return f"🔗 LinkedIn: {ucv_data['redes']['linkedin']}"
    if "tiktok" in mensaje:
        return f"🎵 TikTok: {ucv_data['redes']['tiktok']}"

    return None

# Llamar a OpenAI si no se encuentra respuesta local o en FAQs
def get_ai_response(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Eres un asistente de la Universidad César Vallejo, sede Los Olivos. Solo responde sobre temas académicos, administrativos, contacto, carreras y servicios de la universidad."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error al consultar IA: {str(e)}"

# Interfaz gráfica
def main(page: Page):
    page.title = "Chatbot UCV - Los Olivos"
    page.bgcolor = Colors.BLUE_GREY_900
    page.theme_mode = "dark"
    page.window_width = 1000
    page.window_height = 600
    page.window_resizable = False

    chat_area = Column(scroll=True, expand=True)

    input_box = TextField(
        label="Escribe tu mensaje",
        border_color=Colors.BLUE_200,
        focused_border_color=Colors.BLUE_400,
        text_style=TextStyle(color=Colors.WHITE),
        expand=True
    )

    def convertir_links(texto):
        return re.sub(r"(https?://\S+)", r"[\1](\1)", texto)

    def send_message(e):
        user_message = input_box.value.strip()
        if not user_message:
            return

        chat_area.controls.append(Text(f"👤 Tú: {user_message}", color=Colors.WHITE))

        respuesta = buscar_respuesta_local(user_message)
        if not respuesta:
            respuesta = buscar_en_faqs(user_message)
        if not respuesta:
            respuesta = get_ai_response(user_message)

        if respuesta == "mapa":
            chat_area.controls.append(Text("🗺️ Este es el mapa del campus:", color=Colors.BLUE_200))
            chat_area.controls.append(Image(src=ucv_data["mapa_img"], width=500))
        elif "http" in str(respuesta):
            chat_area.controls.append(Markdown(convertir_links(respuesta), selectable=True))
        else:
            chat_area.controls.append(Text(f"🤖 Chatbot: {respuesta}", color=Colors.BLUE_200))

        input_box.value = ""
        page.update()

    send_button = ElevatedButton("Enviar", on_click=send_message, bgcolor=Colors.BLUE_700, color=Colors.WHITE)

    # 🔗 Enlaces útiles
    enlaces_utiles = Markdown(
        """
### 🔗 Enlaces UCV
- 📱 [WhatsApp UCV](https://api.whatsapp.com/send?phone=+5112024342)
- 🌐 [Web oficial](https://www.ucv.edu.pe)
- 🧾 [Trilce UCV](https://trilce.ucv.edu.pe/default.aspx)
- 📚 [Blackboard](https://ucv.blackboard.com)
- 💬 [Facebook](https://www.facebook.com/UCV.Peru)
- ▶️ [YouTube](https://www.youtube.com/user/UnivCesarVallejo)
- 🎵 [TikTok](https://www.tiktok.com/@ucv_peru)
- 📸 [Instagram](https://www.instagram.com/ucv_peru/)
- 🔗 [LinkedIn](https://www.linkedin.com/school/ucvperu/)
        """,
        selectable=True,
        extension_set="gitHubWeb"
    )

    # 📌 Panel lateral izquierdo con imagen de fondo y enlaces
    lateral_panel = Container(
        content=Stack(
            controls=[
                Image(
                    src="assets/mapa_ucv.png",
                    width=250,
                    height=600,
                    fit="cover"
                ),
                Container(
                    alignment=alignment.top_left,
                    padding=10,
                    width=250,
                    height=600,
                    bgcolor=Colors.with_opacity(0.75, Colors.BLUE_GREY_900),
                    border_radius=10,
                    content=Column(
                        controls=[enlaces_utiles],
                        spacing=10,
                        alignment="start"
                    )
                )
            ]
        ),
        width=250,
        height=600
    )

    # 📝 Texto de bienvenida debajo del panel
    mensaje_bienvenida = Container(
        content=Text(
            "💬 Inicia tu conversación con el chatbot aquí.",
            color=Colors.WHITE,
            size=12,
            italic=True
        ),
        padding=10,
        width=250,
        bgcolor=Colors.with_opacity(0.08, Colors.WHITE),
        border_radius=10
    )

    # 💬 Área de conversación
    chat_container = Container(
        content=chat_area,
        padding=10,
        bgcolor=Colors.BLUE_GREY_800,
        border_radius=10,
        expand=True
    )

    # 🖊️ Input de mensaje + botón
    input_container = Container(
        content=Row(controls=[input_box, send_button], spacing=10)
    )

    # 🧱 Agregar todo a la página
    page.add(
        Row(
            controls=[
                Column(controls=[lateral_panel, mensaje_bienvenida], spacing=10),
                Column(controls=[chat_container, input_container], expand=True)
            ],
            expand=True
        )
    )

    page.update()



if __name__ == "__main__":
    flet.app(target=main)
