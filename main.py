
import json
import os
import threading
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout

KV = """
<JarvisUI>:
    orientation: "vertical"
    padding: "10dp"
    spacing: "8dp"

    Label:
        text: "J.A.R.V.I.S"
        font_size: "28sp"
        bold: True
        size_hint_y: None
        height: "50dp"

    TextInput:
        id: api
        hint_text: "Gemini API Key"
        password: True
        multiline: False
        size_hint_y: None
        height: "48dp"

    Button:
        text: "Save API Key"
        size_hint_y: None
        height: "45dp"
        on_release: root.save_key()

    ScrollView:
        Label:
            id: chat
            text: root.chat
            size_hint_y: None
            height: self.texture_size[1] + dp(30)
            text_size: self.width, None
            halign: "left"
            valign: "top"

    TextInput:
        id: prompt
        hint_text: "JARVIS se baat karein..."
        size_hint_y: None
        height: "90dp"

    Button:
        text: "SEND"
        size_hint_y: None
        height: "50dp"
        on_release: root.send()

"""

class JarvisUI(BoxLayout):
    chat = StringProperty(
        "JARVIS: Assalam-o-Alaikum! Main JARVIS hoon.\\n"
    )

    def key_file(self):
        return os.path.join(
            App.get_running_app().user_data_dir,
            "settings.json"
        )

    def save_key(self):
        key = self.ids.api.text.strip()
        if not key:
            self.add("JARVIS", "API key paste karein.")
            return

        with open(self.key_file(), "w") as f:
            json.dump({"key": key}, f)

        self.add("JARVIS", "API key save ho gayi.")

    def add(self, who, message):
        self.chat += f"\\n{who}: {message}\\n"

    def send(self):
        prompt = self.ids.prompt.text.strip()

        if not prompt:
            return

        key = self.ids.api.text.strip()

        if not key:
            self.add("JARVIS", "Pehle Gemini API key save karein.")
            return

        self.ids.prompt.text = ""
        self.add("YOU", prompt)
        self.add("JARVIS", "Jawab tayyar ho raha hai...")

        threading.Thread(
            target=self.ask,
            args=(prompt, key),
            daemon=True
        ).start()

    def ask(self, prompt, key):
        try:
            url = (
                "https://generativelanguage.googleapis.com/"
                "v1beta/models/gemini-2.0-flash:generateContent"
            )

            response = requests.post(
                url,
                headers={
                    "x-goog-api-key": key,
                    "Content-Type": "application/json"
                },
                json={
                    "contents": [{
                        "parts": [{"text": prompt}]
                    }]
                },
                timeout=45
            )

            data = response.json()

            if response.ok:
                answer = data["candidates"][0]["content"]["parts"][0]["text"]
            else:
                answer = data.get("error", {}).get(
                    "message", "API error"
                )

        except Exception as error:
            answer = str(error)

        Clock.schedule_once(
            lambda dt: self.add("JARVIS", answer)
        )

class JARVISApp(App):
    def build(self):
        Builder.load_string(KV)
        return JarvisUI()

if __name__ == "__main__":
    JARVISApp().run()
