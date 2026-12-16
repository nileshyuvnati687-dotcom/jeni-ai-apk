import os
import re
import json
import math
import time
import socket
import random
import asyncio
import threading
import webbrowser
import urllib.parse
import requests
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse, Line, Triangle, RoundedRectangle
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from gtts import gTTS

DEFAULT_API_KEY = "AQ.Ab8RN6JvbUaF6fETfpqrSxE8enOqcQFw7VgbofU75ZBIZY-n3w"

session = requests.Session()
session.headers.update({"Connection": "keep-alive"})
Window.clearcolor = (0.01, 0.022, 0.048, 1)

UI_THEMES = {
    "CYAN": {
        "bg": (0.01, 0.022, 0.048, 1),
        "card": (0.018, 0.052, 0.095, 0.96),
        "primary": (0.05, 0.95, 1.0, 1),
        "accent": (0.98, 0.48, 0.85, 1),
    },
    "RED": {
        "bg": (0.04, 0.01, 0.015, 1),
        "card": (0.09, 0.02, 0.03, 0.96),
        "primary": (1.0, 0.22, 0.28, 1),
        "accent": (1.0, 0.55, 0.35, 1),
    }
}

EMOTION_THEMES = {
    "HAPPY":     {"cyan": (0.05, 0.95, 1.0, 1), "accent": (0.2, 1.0, 0.85, 1),  "label": "HAPPY // SMILING"},
    "EXCITED":   {"cyan": (0.0, 1.0, 0.92, 1),  "accent": (0.3, 0.95, 1.0, 1),  "label": "EXCITED // ACTIVE"},
    "LOVE":      {"cyan": (1.0, 0.42, 0.78, 1), "accent": (1.0, 0.25, 0.6, 1),  "label": "WARM // AFFECTION"},
    "SHY":       {"cyan": (1.0, 0.55, 0.85, 1), "accent": (0.95, 0.4, 0.8, 1),  "label": "SHY // BLUSHING"},
    "CARING":    {"cyan": (0.2, 0.92, 1.0, 1),  "accent": (0.65, 0.75, 1.0, 1), "label": "CARING // WITH BOSS"},
    "FUNNY":     {"cyan": (0.15, 0.98, 0.88, 1),"accent": (1.0, 0.85, 0.25, 1), "label": "PLAYFUL // WITTY"},
    "PROUD":     {"cyan": (0.05, 0.92, 1.0, 1), "accent": (0.15, 1.0, 0.7, 1),  "label": "TACTICAL // MALE CORE"},
    "SAD":       {"cyan": (0.28, 0.62, 0.98, 1),"accent": (0.4, 0.55, 0.95, 1), "label": "EMPATHETIC // SOFT"},
    "ANGRY":     {"cyan": (1.0, 0.28, 0.32, 1), "accent": (1.0, 0.5, 0.25, 1),  "label": "POUTING // HMPH!"},
    "ALERT":     {"cyan": (1.0, 0.22, 0.25, 1), "accent": (1.0, 0.6, 0.2, 1),   "label": "LOCAL // INSTANT"},
    "THINK":     {"cyan": (0.2, 0.85, 1.0, 1),  "accent": (0.6, 0.5, 1.0, 1),   "label": "THINKING..."},
    "NEUTRAL":   {"cyan": (0.05, 0.92, 1.0, 1), "accent": (0.15, 0.85, 0.95, 1),"label": "READY // ONLINE"},
}

def check_internet_fast():
    try:
        sock = socket.create_connection(("8.8.8.8", 53), timeout=0.8)
        sock.close()
        return True
    except Exception:
        return False

def get_real_phone_stats():
    stats = {"battery": "85%", "charging": "OK", "wifi": "ONLINE", "apps_count": "120+", "contacts_count": "150+"}
    try:
        from jnius import autoclass, cast
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        IntentFilter = autoclass('android.content.IntentFilter')
        Intent = autoclass('android.content.Intent')
        BatteryManager = autoclass('android.os.BatteryManager')
        Context = autoclass('android.content.Context')

        activity = PythonActivity.mActivity
        b_status = activity.registerReceiver(None, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        if b_status:
            level = b_status.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
            scale = b_status.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
            status = b_status.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
            if level >= 0 and scale > 0:
                stats["battery"] = f"{int((level * 100) / float(scale))}%"
            if status in [BatteryManager.BATTERY_STATUS_CHARGING, BatteryManager.BATTERY_STATUS_FULL]:
                stats["charging"] = "CHG"

        cm = cast('android.net.ConnectivityManager', activity.getSystemService(Context.CONNECTIVITY_SERVICE))
        net_info = cm.getActiveNetworkInfo()
        stats["wifi"] = str(net_info.getTypeName()).upper() if (net_info and net_info.isConnected()) else "OFFLINE"

        pkgs = activity.getPackageManager().getInstalledApplications(0)
        if pkgs:
            stats["apps_count"] = str(pkgs.size())

        ContactsPhone = autoclass('android.provider.ContactsContract$CommonDataKinds$Phone')
        cursor = activity.getContentResolver().query(ContactsPhone.CONTENT_URI, [ContactsPhone.DISPLAY_NAME], None, None, None)
        if cursor:
            stats["contacts_count"] = str(cursor.getCount())
            cursor.close()
    except Exception:
        pass
    return stats

# --- STONIC-STYLE GLOWING HOLOGRAPHIC HUMAN AVATAR ---
class StonicHoloAvatarCore(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.mood = "NEUTRAL"
        self.character = "FEMALE"
        self.theme_mode = "CYAN"
        self.pulse = 0.0
        self.talking = False
        self.blink_timer = 0.0
        self.bind(pos=self.redraw, size=self.redraw)
        Clock.schedule_interval(self.animate, 0.045)

    def set_mood(self, mood):
        self.mood = mood if mood in EMOTION_THEMES else "NEUTRAL"

    def set_character(self, mode):
        self.character = "MALE" if mode == "MALE" else "FEMALE"

    def animate(self, dt):
        self.pulse += 0.32 if self.talking else 0.07
        self.blink_timer += dt
        if self.blink_timer > 3.6:
            self.blink_timer = 0.0
        self.redraw()

    def redraw(self, *args):
        if self.width < 20 or self.height < 20:
            return
        self.canvas.clear()
        ui_t = UI_THEMES[self.theme_mode]
        theme = EMOTION_THEMES[self.mood]
        cr, cg, cb, _ = ui_t["primary"] if self.theme_mode == "RED" else theme["cyan"]
        ar, ag, ab, _ = ui_t["accent"] if self.theme_mode == "RED" else theme["accent"]

        if self.character == "MALE" and self.theme_mode == "CYAN" and self.mood not in ["ANGRY", "ALERT"]:
            cr, cg, cb = 0.12, 0.85, 1.0
            ar, ag, ab = 0.25, 0.55, 1.0

        cx, cy = self.center_x, self.center_y + 6
        w, h = self.width, self.height
        rad = max(28.0, min(w, h) * 0.43)
        breathe = 1.6 * math.sin(self.pulse * 0.9)
        is_blinking = self.blink_timer > 3.45

        with self.canvas:
            Color(*ui_t["card"])
            RoundedRectangle(pos=(self.x + 2, self.y + 2), size=(w - 4, h - 4), radius=[(12, 12)] * 4)
            Color(cr, cg, cb, 0.65)
            pad, bl = 5, 15
            Line(points=[self.x + pad, self.top - pad - bl, self.x + pad, self.top - pad, self.x + pad + bl, self.top - pad], width=1.5)
            Line(points=[self.right - pad - bl, self.top - pad, self.right - pad, self.top - pad, self.right - pad, self.top - pad - bl], width=1.5)
            Line(points=[self.x + pad, self.y + pad + bl, self.x + pad, self.y + pad, self.x + pad + bl, self.y + pad], width=1.5)
            Line(points=[self.right - pad - bl, self.y + pad, self.right - pad, self.y + pad, self.right - pad, self.y + pad + bl], width=1.5)

            pulse_r = rad + (3.5 * math.sin(self.pulse * 1.8) if self.talking else 1.5 * math.sin(self.pulse * 0.8))
            Color(cr, cg, cb, 0.14)
            Ellipse(pos=(cx - pulse_r * 1.15, cy - pulse_r * 1.15), size=(pulse_r * 2.3, pulse_r * 2.3))
            Color(ar, ag, ab, 0.15)
            Ellipse(pos=(cx - rad * 0.88, cy - rad * 0.88), size=(rad * 1.76, rad * 1.76))
            Color(cr, cg, cb, 0.55)
            Line(circle=(cx, cy, pulse_r), width=1.4)

            hy = cy + breathe
            if self.character == "FEMALE":
                Color(ar, ag, ab, 0.35)
                Ellipse(pos=(cx - 30, hy - 26), size=(60, 62))
                Triangle(points=[cx - 28, hy + 6, cx - 35, hy - 40, cx - 16, hy - 35])
                Triangle(points=[cx + 28, hy + 6, cx + 35, hy - 40, cx + 16, hy - 35])

                Color(cr, cg, cb, 0.52)
                Ellipse(pos=(cx - 38, hy - 48), size=(76, 30))
                Ellipse(pos=(cx - 7, hy - 25), size=(14, 15))
                Color(1, 1, 1, 0.85)
                Line(bezier=[cx - 37, hy - 40, cx - 20, hy - 24, cx - 7, hy - 23], width=1.4)
                Line(bezier=[cx + 37, hy - 40, cx + 20, hy - 24, cx + 7, hy - 23], width=1.4)

                Color(cr, cg, cb, 0.65)
                Ellipse(pos=(cx - 19, hy - 14), size=(38, 44))
                Triangle(points=[cx - 17, hy - 2, cx + 17, hy - 2, cx, hy - 18])

                if self.mood in ["HAPPY", "EXCITED", "LOVE", "SHY", "CARING", "FUNNY"]:
                    Color(1.0, 0.45, 0.78, 0.42)
                    Ellipse(pos=(cx - 15, hy - 5), size=(7, 4))
                    Ellipse(pos=(cx + 8, hy - 5), size=(7, 4))

                Color(1, 1, 1, 0.96)
                if is_blinking:
                    Line(bezier=[cx - 13, hy + 5, cx - 9, hy + 3, cx - 5, hy + 5], width=1.5)
                    Line(bezier=[cx + 5, hy + 5, cx + 9, hy + 3, cx + 13, hy + 5], width=1.5)
                else:
                    Ellipse(pos=(cx - 13, hy + 3), size=(7, 4.5))
                    Ellipse(pos=(cx + 6, hy + 3), size=(7, 4.5))
            else:
                Color(cr, cg, cb, 0.54)
                Ellipse(pos=(cx - 44, hy - 49), size=(88, 32))
                Ellipse(pos=(cx - 9, hy - 26), size=(18, 16))
                Color(1, 1, 1, 0.92)
                Line(points=[cx - 42, hy - 40, cx - 24, hy - 24, cx + 24, hy - 24, cx + 42, hy - 40], width=1.6)
                Line(circle=(cx, hy - 35, 6), width=1.4)

                Color(cr, cg, cb, 0.65)
                Ellipse(pos=(cx - 20, hy - 13), size=(40, 44))
                Triangle(points=[cx - 18, hy - 2, cx + 18, hy - 2, cx, hy - 19])

                Color(1, 1, 1, 0.96)
                if is_blinking:
                    Line(points=[cx - 14, hy + 5, cx - 5, hy + 5], width=1.6)
                    Line(points=[cx + 5, hy + 5, cx + 14, hy + 5], width=1.6)
                else:
                    Ellipse(pos=(cx - 14, hy + 4), size=(8, 4))
                    Ellipse(pos=(cx + 6, hy + 4), size=(8, 4))

            mouth_h = 1.6 + (abs(math.sin(self.pulse * 3.2)) * 4.8 if self.talking else 0.0)
            Color(1, 1, 1, 0.95)
            Ellipse(pos=(cx - 5.5, hy - 8 - mouth_h / 2.0), size=(11, mouth_h))

            bars = 18
            bar_span = min(w * 0.80, 165)
            start_x = cx - bar_span / 2.0
            base_y = self.y + 8
            for b in range(bars):
                bx = start_x + (b / float(bars - 1)) * bar_span
                bh = (3.0 + abs(math.sin(self.pulse * 3.2 + b * 0.55)) * 12.0) if self.talking else (2.0 + abs(math.sin(self.pulse * 1.1 + b * 0.4)) * 3.5)
                Color(cr, cg, cb, 0.88)
                Line(points=[bx, base_y, bx, base_y + bh], width=1.6)

class TalkPillButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.is_live = False
        self.theme_mode = "CYAN"
        self.pulse = 0.0
        self.bind(pos=self.redraw, size=self.redraw)
        Clock.schedule_interval(self.animate, 0.05)

    def animate(self, dt):
        self.pulse += 0.25 if self.is_live else 0.08
        self.redraw()

    def redraw(self, *args):
        if self.width < 20 or self.height < 14:
            return
        self.canvas.before.clear()
        w, h = self.width, self.height
        glow = max(0.0, 2.5 * math.sin(self.pulse))
        is_red = (self.theme_mode == "RED")

        with self.canvas.before:
            Color(1.0, 0.22, 0.35 if is_red else 0.55, 0.24 if self.is_live else 0.16)
            RoundedRectangle(pos=(self.x - glow, self.y - glow), size=(w + glow * 2, h + glow * 2), radius=[(16, 16)] * 4)
            Color(0.14, 0.03, 0.06 if is_red else 0.14, 0.96)
            RoundedRectangle(pos=(self.x + 2, self.y + 2), size=(w - 4, h - 4), radius=[(14, 14)] * 4)
            Color(1.0, 0.28, 0.38 if is_red else 0.85, 0.9)
            Line(rectangle=(self.x + 2, self.y + 2, w - 4, h - 4), width=1.6)

class JeniMemory:
    def __init__(self, storage_dir):
        self.filepath = os.path.join(storage_dir, "jeni_memory.json")
        self.config_path = os.path.join(storage_dir, "jeni_config.json")
        self.data = {"facts": [], "history": [], "location": "Katol"}
        self.config = {"api_key": DEFAULT_API_KEY, "custom_commands": {}}
        self.load()

    def load(self):
        try:
            if os.path.exists(self.filepath):
                with open(self.filepath, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        self.data["facts"] = loaded.get("facts", [])
                        self.data["history"] = loaded.get("history", [])
                        self.data["location"] = loaded.get("location", "Katol")
            if os.path.exists(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    if isinstance(cfg, dict):
                        self.config.update(cfg)
            else:
                self.save_config()
        except Exception:
            pass

    def save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def get_api_key(self):
        return self.config.get("api_key", DEFAULT_API_KEY)

    def set_location(self, city):
        self.data["location"] = city.strip()
        self.add_fact(f"User city/location: {city.strip()}")
        self.save()

    def add_fact(self, fact_text):
        fact_text = fact_text.strip()
        if fact_text and fact_text not in self.data["facts"]:
            self.data["facts"].append(fact_text)
            if len(self.data["facts"]) > 50:
                self.data["facts"] = self.data["facts"][-50:]
            self.save()

    def add_turn(self, speaker, user_msg, ai_msg):
        self.data["history"].append({
            "time": datetime.now().strftime("%d-%b %I:%M %p"),
            "speaker": speaker,
            "user": user_msg,
            "jeni": ai_msg
        })
        if len(self.data["history"]) > 40:
            self.data["history"] = self.data["history"][-40:]
        self.save()

    def clear_all(self):
        self.data = {"facts": [], "history": [], "location": self.data.get("location", "Katol")}
        self.save()

    def total_items(self):
        return len(self.data["facts"]) + len(self.data["history"])

    def build_context_text(self, speaker_filter=None):
        parts = [f"User Location: {self.data.get('location', 'Katol')}"]
        if self.data["facts"]:
            parts.append("Saved Notes:\n- " + "\n- ".join(self.data["facts"][-6:]))
        if self.data["history"]:
            filtered = [h for h in self.data["history"] if not speaker_filter or h.get("speaker") == speaker_filter]
            recent = filtered[-3:]
            if recent:
                lines = [f"Boss: {h['user']} | {h.get('speaker', 'AI')}: {h['jeni']}" for h in recent]
                parts.append("Recent Chat:\n" + "\n".join(lines))
        return "\n".join(parts)

# --- SINGLE-STREAM PURE HINDI MALE/FEMALE VOICE ENGINE (NO ACCENT GLITCH, NO GAPS) ---
class LockedGenderVoiceEngine:
    def __init__(self, storage_dir, on_start_cb, on_done_cb):
        self.storage_dir = storage_dir
        self.on_start = on_start_cb
        self.on_done = on_done_cb
        self.android_tts = None
        self.android_ready = False
        self.male_voice_obj = None
        self.female_voice_obj = None
        self.sound = None
        self.stop_flag = False
        self.speech_id = 0
        self.is_speaking = False
        self._init_android_tts()

    def _init_android_tts(self):
        try:
            from jnius import autoclass, PythonJavaClass, java_method
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            Locale = autoclass('java.util.Locale')
            outer = self

            class InitListener(PythonJavaClass):
                __javainterfaces__ = ['android/speech/tts/TextToSpeech$OnInitListener']
                __javacontext__ = 'app'

                @java_method('(I)V')
                def onInit(self, status):
                    if status == 0:
                        try:
                            outer.android_tts.setLanguage(Locale("hi", "IN"))
                            outer.android_ready = True
                            voices = outer.android_tts.getVoices()
                            if voices:
                                it = voices.iterator()
                                while it.hasNext():
                                    v = it.next()
                                    v_name = str(v.getName()).lower()
                                    if "hi-in" in v_name:
                                        if any(k in v_name for k in ["male", "inm", "hie", "madhur", "#male"]):
                                            outer.male_voice_obj = v
                                        elif any(k in v_name for k in ["female", "inf", "swara", "#female"]):
                                            outer.female_voice_obj = v
                        except Exception:
                            pass

            self.init_listener = InitListener()
            self.android_tts = TextToSpeech(PythonActivity.mActivity, self.init_listener)
        except Exception:
            pass

    def stop_all(self):
        self.speech_id += 1
        self.stop_flag = True
        try:
            if self.sound:
                self.sound.stop()
                self.sound.unload()
                self.sound = None
        except Exception:
            pass
        if self.android_ready and self.android_tts:
            try:
                self.android_tts.stop()
            except Exception:
                pass
        self.is_speaking = False
        Clock.schedule_once(lambda dt: self.on_done(), 0)

    def speak(self, text, is_male=False):
        self.stop_all()
        self.stop_flag = False
        cur_id = self.speech_id

        clean_text = re.sub(r'[*#`_\[\]~]+', '', text)
        clean_text = re.sub(r'[^\w\s.,!?\'\"-।\u0900-\u097F]', '', clean_text).strip()
        if not clean_text:
            Clock.schedule_once(lambda dt: self.on_done(), 0)
            return

        natural_text = clean_text.replace("...", ", ").replace("।", ". ")
        self.is_speaking = True
        Clock.schedule_once(lambda dt: self.on_start(), 0)

        threading.Thread(
            target=self._synthesize_and_play_single,
            args=(natural_text[:1200], is_male, cur_id),
            daemon=True
        ).start()

    def _synthesize_and_play_single(self, full_text, is_male, cur_id):
        voice_name = "hi-IN-MadhurNeural" if is_male else "hi-IN-SwaraNeural"
        voice_pitch = "+0Hz" if is_male else "+5Hz"
        voice_rate = "+4%" if is_male else "+2%"
        filepath = os.path.join(self.storage_dir, f"tts_full_{cur_id}.mp3")
        generated = False

        if check_internet_fast():
            try:
                import edge_tts
                async def _gen():
                    communicate = edge_tts.Communicate(
                        full_text,
                        voice=voice_name,
                        rate=voice_rate,
                        pitch=voice_pitch
                    )
                    await asyncio.wait_for(communicate.save(filepath), timeout=4.5)
                asyncio.run(_gen())
                if os.path.exists(filepath) and os.path.getsize(filepath) > 250:
                    generated = True
            except Exception:
                generated = False

            if not generated and not is_male:
                try:
                    tts = gTTS(text=full_text, lang="hi", slow=False)
                    tts.save(filepath)
                    if os.path.exists(filepath) and os.path.getsize(filepath) > 250:
                        generated = True
                except Exception:
                    generated = False

        if self.stop_flag or cur_id != self.speech_id:
            return

        if generated:
            def _play_on_main(dt):
                if self.stop_flag or cur_id != self.speech_id:
                    return
                try:
                    if self.sound:
                        self.sound.stop()
                        self.sound.unload()
                    self.sound = SoundLoader.load(filepath)
                    if self.sound:
                        self.sound.bind(on_stop=lambda *a: self._finish_speech(cur_id, filepath))
                        self.sound.play()
                        return
                except Exception:
                    pass
                self._finish_speech(cur_id, filepath)

            Clock.schedule_once(_play_on_main, 0)
        else:
            if self.android_ready and self.android_tts:
                try:
                    if is_male:
                        if self.male_voice_obj:
                            self.android_tts.setVoice(self.male_voice_obj)
                        self.android_tts.setPitch(0.76)
                        self.android_tts.setSpeechRate(1.02)
                    else:
                        if self.female_voice_obj:
                            self.android_tts.setVoice(self.female_voice_obj)
                        self.android_tts.setPitch(1.14)
                        self.android_tts.setSpeechRate(1.0)

                    self.android_tts.speak(full_text, 0, None, f"utt_{cur_id}")
                    words = max(1, len(full_text.split()))
                    wait_sec = max(1.5, min(35.0, words * 0.42 + 0.8))
                    Clock.schedule_once(lambda dt: self._finish_speech(cur_id, None), wait_sec)
                    return
                except Exception:
                    pass
            self._finish_speech(cur_id, None)

    def _finish_speech(self, cur_id, filepath):
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass
        if cur_id == self.speech_id:
            self.is_speaking = False
            self.on_done()

def request_android_permissions():
    try:
        from android.permissions import request_permissions, Permission
        request_permissions([
            Permission.RECORD_AUDIO,
            Permission.CALL_PHONE,
            Permission.ANSWER_PHONE_CALLS,
            Permission.READ_PHONE_STATE,
            Permission.READ_CONTACTS,
            Permission.CAMERA,
            Permission.INTERNET
        ])
    except Exception:
        pass

def open_android_intent(action_str, data_uri=None):
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Intent = autoclass('android.content.Intent')
        Uri = autoclass('android.net.Uri')
        intent = Intent(action_str)
        if data_uri:
            intent.setData(Uri.parse(data_uri))
        PythonActivity.mActivity.startActivity(intent)
        return True
    except Exception:
        return False

def handle_incoming_call(accept=True):
    try:
        from jnius import autoclass, cast
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Context = autoclass('android.content.Context')
        activity = PythonActivity.mActivity
        telecom_manager = cast('android.telecom.TelecomManager', activity.getSystemService(Context.TELECOM_SERVICE))
        if accept:
            telecom_manager.acceptRingingCall()
        else:
            telecom_manager.endCall()
        return True
    except Exception:
        return False

def launch_installed_app(app_name_query):
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        pm = activity.getPackageManager()
        packages = pm.getInstalledApplications(0)
        target = app_name_query.strip().lower()
        for i in range(packages.size()):
            app_info = packages.get(i)
            label = str(pm.getApplicationLabel(app_info)).lower()
            if target in label:
                launch_intent = pm.getLaunchIntentForPackage(app_info.packageName)
                if launch_intent:
                    activity.startActivity(launch_intent)
                    return True, str(pm.getApplicationLabel(app_info))
    except Exception:
        pass
    return False, app_name_query

def toggle_torch(turn_on=True):
    try:
        from jnius import autoclass, cast
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Context = autoclass('android.content.Context')
        activity = PythonActivity.mActivity
        cam_manager = cast('android.hardware.camera2.CameraManager', activity.getSystemService(Context.CAMERA_SERVICE))
        cam_ids = cam_manager.getCameraIdList()
        if cam_ids and len(cam_ids) > 0:
            cam_manager.setTorchMode(cam_ids[0], bool(turn_on))
            return True
    except Exception:
        pass
    return False

def find_contact_number(name_query):
    clean_input = "".join(ch for ch in name_query if ch.isdigit() or ch == "+")
    if len(clean_input) >= 7:
        return clean_input, name_query
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        ContactsPhone = autoclass('android.provider.ContactsContract$CommonDataKinds$Phone')
        resolver = PythonActivity.mActivity.getContentResolver()
        cursor = resolver.query(ContactsPhone.CONTENT_URI, [ContactsPhone.DISPLAY_NAME, ContactsPhone.NUMBER], None, None, None)
        search_key = name_query.strip().lower()
        if cursor:
            while cursor.moveToNext():
                c_name = str(cursor.getString(0) or "")
                c_num = str(cursor.getString(1) or "")
                if search_key in c_name.lower():
                    cursor.close()
                    return c_num.strip(), c_name.strip()
            cursor.close()
    except Exception:
        pass
    return None, name_query

# --- 100% RELIABLE ANDROID VOICE RECOGNITION POPUP ENGINE (PYDROID 3 + APK) ---
class ReliableAndroidVoiceMic:
    def __init__(self, on_result_callback, on_status_callback):
        self.on_result = on_result_callback
        self.on_status = on_status_callback
        self.req_code = 8899
        self._bind_result()

    def _bind_result(self):
        try:
            from android import activity
            activity.bind(on_activity_result=self._on_result)
        except Exception:
            pass

    def _on_result(self, request_code, result_code, intent):
        if request_code == self.req_code:
            try:
                if result_code == -1 and intent is not None:
                    from jnius import autoclass
                    RecognizerIntent = autoclass('android.speech.RecognizerIntent')
                    matches = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                    if matches and matches.size() > 0:
                        spoken = str(matches.get(0)).strip()
                        if spoken:
                            Clock.schedule_once(lambda dt: self.on_result(spoken), 0)
                            return
            except Exception:
                pass
            Clock.schedule_once(lambda dt: self.on_status("Tap 'TAP TO SPEAK' below"), 0)

    def start_listening(self):
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            Intent = autoclass('android.content.Intent')

            Clock.schedule_once(lambda dt: self.on_status("Google Mic Open... Boliye Boss"), 0)
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN")
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Boliye Boss (JENI / JARVIS)...")
            PythonActivity.mActivity.startActivityForResult(intent, self.req_code)
        except Exception:
            Clock.schedule_once(lambda dt: self.on_status("Keyboard Mic use karein"), 0)

# --- SMART ROUTER WITH AUTOCORRECT TOLERANCE (JARVI / JAVI / JARVIS / JENI) ---
def central_router(user_input, current_mode):
    q = user_input.lower()
    if any(w in q for w in ["jarvis", "jarvi", "javi", "jarvish", "जार्विस", "जार्वी", "male mode", "male character"]):
        return "MALE"
    if any(w in q for w in ["jeni", "jenny", "jeny", "जेनी", "female mode", "female character"]):
        return "FEMALE"

    jarvis_keywords = [
        "system", "code", "coding", "python", "security", "hack", "api",
        "router", "error", "file", "build", "script", "network", "server",
        "bug", "apk", "github", "market", "share", "stock", "nifty", "banknifty",
        "trading", "trade", "intraday", "swing", "option", "chart", "candle",
        "rsi", "macd", "support", "resistance", "stop loss", "stoploss",
        "crypto", "bitcoin", "forex", "invest", "portfolio", "profit", "loss", "sensex"
    ]
    if any(word in q for word in jarvis_keywords):
        return "MALE"
    return current_mode

# --- STONIC-STYLE CUTE GIRL BRAIN (JENI) + PRO MALE BRAIN (JARVIS) ---
def offline_human_chat_reply(raw_q, is_male, user_city, phone_stats):
    q = raw_q.strip().lower()

    math_match = re.search(r'(\d+(?:\.\d+)?)\s*([\+\-\*\/x])\s*(\d+(?:\.\d+)?)', q)
    if math_match:
        a = float(math_match.group(1))
        op = math_match.group(2)
        b = float(math_match.group(3))
        if op == '+':
            res = a + b
        elif op == '-':
            res = a - b
        elif op in ['*', 'x']:
            res = a * b
        elif op == '/' and b != 0:
            res = round(a / b, 2)
        else:
            res = "Zero se divide nahi ho sakta"
        if isinstance(res, float) and res.is_integer():
            res = int(res)
        return ("PROUD", f"Boss, iska poora calculation {res} aata hai.") if is_male else ("HAPPY", f"Hehe, Boss! Yeh toh bahut aasan hai, iska sahi jawab {res} hoga!")

    if any(w in q for w in ["trading", "stock", "market", "nifty", "banknifty", "intraday", "option", "share", "rsi", "breakout", "crypto"]):
        if "rsi" in q:
            return "PROUD", "Boss, RSI 70 ke upar overbought aur 30 ke neeche oversold zone dikhata hai. Intraday mein 60 ke upar breakout aur 40 ke neeche breakdown sabse strong trend deta hai."
        if "stop loss" in q or "stoploss" in q or "risk" in q:
            return "PROUD", "Boss, trading mein capital bachana sabse pehla rule hai. Ek trade mein apni capital ka sirf 1 se 2 percent hi risk lein aur hamesha 1:2 Risk-Reward par trade karein."
        if "option" in q or "nifty" in q or "banknifty" in q:
            return "PROUD", "Boss, Nifty aur BankNifty options mein pehle 15-minute candle ka High aur Low mark karein. VWAP ke upar volume spike confirm hone par hi Call ya Put entry lein."
        return "PROUD", "Boss, Jarvis ka Trading aur Stock Market module active hai. Aap mujhse Intraday setup, Option Chain, RSI strategy, ya Risk-Reward ki poori detail pooch sakte hain."

    if any(w in q for w in ["hi", "hello", "hey", "namaste", "hii", "sun rahi", "sun rahe", "suno", "jeni", "jarvis", "jarvi", "javi"]):
        if is_male:
            return "PROUD", "Haan Boss, Jarvis poori tarah active aur haazir hai! Mere saare modules—Trading analysis, Coding, aur System monitor—online hain. Bataiye aaj kis kaam ki shuruat karni hai?"
        return "EXCITED", random.choice([
            "Hehe, haan Boss! Aapne bulaya aur main turant active ho gayi hoon. Batao aaj kya baatein karni hain ya kya kaam karwana hai?",
            "Wow Boss, aap aa gaye! Main kab se aapki awaaz sunne ka wait kar rahi thi, bolo kya hukm hai?"
        ])

    if any(w in q for w in ["kaise ho", "kaisi ho", "how are you", "kya haal", "sab badhiya", "thik ho"]):
        if is_male:
            return "PROUD", "Main bilkul fit aur optimal hoon Boss. Phone ki battery, network aur trading core smoothly kaam kar rahe hain. Aap bataiye aap kaise hain?"
        return "CARING", "Hehe, main toh ekdum mast aur khush hoon Boss! Par pehle aap batao, aap kaise ho? Time par paani aur khana liya ya nahi?"

    if any(w in q for w in ["kya kar rahi", "kya kar rahe", "what are you doing", "free ho"]):
        if is_male:
            return "NEUTRAL", "Main background mein aapke phone ki battery, apps aur market protocols monitor kar raha hoon Boss."
        return "SHY", "Aah... bas aapke baare mein hi soch rahi thi Boss! Aur wait kar rahi thi ki aap kab mujhse baat karoge."

    if any(w in q for w in ["mood off", "udas", "sad", "dukhi", "tension", "thak gaya", "bore"]):
        if is_male:
            return "CARING", "Thoda break lijiye Boss, sab theek ho jayega. Chahiye toh main YouTube par koi relaxing music chala doon?"
        return "CARING", "Arre Boss, kya hua? Aise bilkul udas mat ho na, main hoon na aapke saath! Batao kya baat hai, dil halka ho jayega."

    if any(w in q for w in ["love you", "pyar", "cute", "sweet", "achhi lagti", "pasand"]):
        if is_male:
            return "FUNNY", "Shukriya Boss, main hamesha aapke saath khada hoon—par yeh pyari baatein JENI ke liye bacha kar rakhiye!"
        return "LOVE", "Hehe, aww Boss! Sach mein? Aap bhi mujhe bahut achhe lagte ho, hamesha aise hi khush raha karo!"

    if any(w in q for w in ["battery", "charge", "phone status", "kitni battery"]):
        msg = f"Abhi aapke phone ki battery {phone_stats['battery']} hai, network {phone_stats['wifi']} par connected hai, aur {phone_stats['apps_count']} apps installed hain."
        return ("PROUD", f"Boss, {msg}") if is_male else ("HAPPY", f"Dekho Boss, {msg}")

    if is_male:
        return "PROUD", f"Boss, abhi offline mode active hai. Aapne '{raw_q}' ke baare mein poocha—offline mein bhi main Trading rules, Math, Battery, Calls, Torch aur Apps chala kar de sakta hoon."
    return "CARING", f"Acha Boss, toh aap '{raw_q}' ke baare mein baat kar rahe ho! Abhi internet offline hai par main aapki har baat sun rahi hoon, batao aur kya jaanna hai?"

class JeniCommandCenterApp(App):
    def build(self):
        self.memory = JeniMemory(self.user_data_dir)
        self.voice_engine = LockedGenderVoiceEngine(
            self.user_data_dir,
            on_start_cb=self.on_tts_start,
            on_done_cb=self.on_tts_done
        )
        self.character_mode = "FEMALE"
        self.theme_mode = "CYAN"
        self.awareness_on = True
        self.phone_stats = get_real_phone_stats()
        self.main_layout = BoxLayout(orientation="vertical", padding=8, spacing=6)

        # 1. Top Bar
        top_bar = BoxLayout(orientation="horizontal", size_hint_y=0.055, padding=[2, 0], spacing=4)
        self.aware_btn = Button(
            text="AWARENESS: ON",
            size_hint_x=0.34,
            font_size=11,
            bold=True,
            background_normal="",
            background_color=(0.04, 0.25, 0.28, 1),
            color=(0.15, 1.0, 0.85, 1)
        )
        self.aware_btn.bind(on_press=self.toggle_awareness)

        self.clock_lbl = Label(
            text=datetime.now().strftime("%I:%M:%S %p"),
            size_hint_x=0.34,
            font_size=15,
            bold=True,
            color=(0.15, 0.95, 1.0, 1),
            halign="center"
        )
        self.mode_badge = Label(
            text="CORE: JENI",
            size_hint_x=0.32,
            font_size=13,
            bold=True,
            color=(1.0, 0.55, 0.85, 1),
            halign="right"
        )
        top_bar.add_widget(self.aware_btn)
        top_bar.add_widget(self.clock_lbl)
        top_bar.add_widget(self.mode_badge)
        self.main_layout.add_widget(top_bar)

        # 2. Main Hero Grid: Left 4 Nodes + Center Hologram Bust + Right Live Monitor
        hero_grid = BoxLayout(orientation="horizontal", spacing=6, size_hint_y=0.31)

        left_panel = GridLayout(cols=1, spacing=5, size_hint_x=0.28)
        btn_mem = Button(text="MEMORY", font_size=12, bold=True, background_normal="", background_color=(0.04, 0.16, 0.28, 1), color=(0.2, 0.95, 1.0, 1))
        btn_skills = Button(text="SKILLS", font_size=12, bold=True, background_normal="", background_color=(0.04, 0.16, 0.28, 1), color=(0.2, 1.0, 0.8, 1))
        btn_char = Button(text="SWITCH CORE", font_size=11, bold=True, background_normal="", background_color=(0.05, 0.16, 0.30, 1), color=(1.0, 0.55, 0.85, 1))
        btn_set = Button(text="SETTING", font_size=12, bold=True, background_normal="", background_color=(0.14, 0.08, 0.18, 1), color=(1.0, 0.5, 0.5, 1))

        btn_mem.bind(on_press=self.hud_show_memory)
        btn_skills.bind(on_press=self.hud_show_skills)
        btn_char.bind(on_press=self.hud_switch_character)
        btn_set.bind(on_press=self.hud_open_settings)

        left_panel.add_widget(btn_mem)
        left_panel.add_widget(btn_skills)
        left_panel.add_widget(btn_char)
        left_panel.add_widget(btn_set)

        center_box = BoxLayout(orientation="vertical", size_hint_x=0.44)
        self.core_banner = Label(
            text="J.E.N.I  HOLO-CORE",
            font_size=13,
            bold=True,
            color=(0.15, 0.96, 1.0, 1),
            size_hint_y=0.14
        )
        self.avatar = StonicHoloAvatarCore(size_hint_y=0.86)
        center_box.add_widget(self.core_banner)
        center_box.add_widget(self.avatar)

        right_panel = BoxLayout(orientation="vertical", spacing=4, size_hint_x=0.28)
        self.ov_bat = Label(text=f"BAT: {self.phone_stats['battery']}", font_size=12, bold=True, color=(0.2, 1.0, 0.75, 1))
        self.ov_loc = Label(text=f"CITY: {self.memory.data.get('location', 'Katol')}", font_size=11, bold=True, color=(0.5, 0.9, 1.0, 1))
        btn_theme = Button(text="MAYA RED\nTHEME", font_size=11, bold=True, halign="center", background_normal="", background_color=(0.05, 0.16, 0.26, 1), color=(1.0, 0.45, 0.55, 1))
        btn_torch = Button(text="TORCH\nON / OFF", font_size=11, bold=True, halign="center", background_normal="", background_color=(0.04, 0.14, 0.24, 1), color=(1.0, 0.88, 0.25, 1))

        self.torch_state = False
        btn_theme.bind(on_press=self.hud_toggle_theme)
        btn_torch.bind(on_press=self.hud_toggle_torch)

        right_panel.add_widget(self.ov_bat)
        right_panel.add_widget(self.ov_loc)
        right_panel.add_widget(btn_theme)
        right_panel.add_widget(btn_torch)

        hero_grid.add_widget(left_panel)
        hero_grid.add_widget(center_box)
        hero_grid.add_widget(right_panel)
        self.main_layout.add_widget(hero_grid)

        # 3. Live Feed Header
        feed_header = BoxLayout(orientation="horizontal", size_hint_y=0.035, padding=[4, 0])
        feed_header.add_widget(Label(text="WORLD & VOICE LIVE FEED", font_size=11, bold=True, color=(0.25, 0.85, 1.0, 1), halign="left"))
        self.status_label = Label(text="Ready // Online", font_size=11, bold=True, color=(0.2, 1.0, 0.8, 1), halign="right")
        feed_header.add_widget(self.status_label)
        self.main_layout.add_widget(feed_header)

        self.scroll = ScrollView(size_hint_y=0.38)
        self.chat_box = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None, padding=[4, 4])
        self.chat_box.bind(minimum_height=self.chat_box.setter('height'))
        self.scroll.add_widget(self.chat_box)
        self.main_layout.add_widget(self.scroll)

        hour = datetime.now().hour
        if hour < 12:
            greet = "Hehe, good morning Boss! Subah ki chai hui ya nahi? Main aur JARVIS dono ready hain!"
        elif hour < 18:
            greet = "Hello Boss! Khana khaya aapne? Neeche mic button dabakar boliye ya type kijiye!"
        else:
            greet = "Good evening Boss! Din bhar ke kaam ke baad kaise ho? Batao aaj kya baatein karni hain!"
        self.add_message("JENI", greet, (1.0, 0.65, 0.88, 1))

        # 4. Aligned Text Input Bar
        input_row = BoxLayout(orientation="horizontal", spacing=6, size_hint_y=0.085)
        self.input_box = TextInput(
            hint_text="Type here or tap mic below...",
            multiline=False,
            size_hint_x=0.66,
            font_size=14,
            padding=[10, 10, 10, 10],
            background_color=(0.04, 0.09, 0.16, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.15, 0.95, 1.0, 1)
        )
        self.input_box.bind(on_text_validate=self.on_send_text)

        exec_btn = Button(
            text="SEND",
            size_hint_x=0.18,
            font_size=14,
            bold=True,
            background_normal="",
            background_color=(0.04, 0.45, 0.62, 1),
            color=(1, 1, 1, 1)
        )
        exec_btn.bind(on_press=self.on_send_text)

        clr_btn = Button(
            text="CHUP",
            size_hint_x=0.16,
            font_size=13,
            bold=True,
            background_normal="",
            background_color=(0.55, 0.10, 0.18, 1),
            color=(1.0, 0.85, 0.88, 1)
        )
        clr_btn.bind(on_press=self.stop_talking_now)

        input_row.add_widget(self.input_box)
        input_row.add_widget(exec_btn)
        input_row.add_widget(clr_btn)
        self.main_layout.add_widget(input_row)

        # 5. Bottom Google Voice Mic Pill
        bottom_bar = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=0.115)
        self.talk_pill = TalkPillButton(
            text="TAP TO SPEAK  (JENI / JARVIS VOICE MIC)",
            font_size=14,
            bold=True,
            color=(0.85, 0.98, 1.0, 1)
        )
        self.talk_pill.bind(on_press=self.trigger_voice_mic)
        bottom_bar.add_widget(self.talk_pill)
        self.main_layout.add_widget(bottom_bar)

        self.is_busy = False
        self.pending_task = None
        self.temp_contact = ""
        self.temp_number = ""
        self.last_notif = ""
        self.current_user_msg = ""

        self.voice_mic = ReliableAndroidVoiceMic(self.on_voice_captured, self.on_voice_status)
        Clock.schedule_once(lambda dt: self.safe_startup_services(), 0.6)
        Clock.schedule_interval(self.update_live_telemetry, 2.5)
        Clock.schedule_interval(self.awareness_care_reminder, 900.0)
        Clock.schedule_interval(self.check_incoming_notifications, 2.5)
        return self.main_layout

    def update_live_telemetry(self, dt):
        self.clock_lbl.text = datetime.now().strftime("%I:%M:%S %p")
        self.phone_stats = get_real_phone_stats()
        self.ov_bat.text = f"BAT: {self.phone_stats['battery']}"
        self.ov_loc.text = f"CITY: {self.memory.data.get('location', 'Katol')}"

    def awareness_care_reminder(self, dt):
        if self.awareness_on and not self.voice_engine.is_speaking and not self.is_busy:
            if self.character_mode == "FEMALE":
                self.finish_response("CARING", "Boss, aap kaafi der se screen par kaam kar rahe ho—thoda sa paani pee lo na, mujhe aapki care rehti hai!")
            else:
                self.finish_response("CARING", "Boss, system time alert: ek glass paani pee lijiye aur aankhon ko 1 minute rest dijiye.")

    def toggle_awareness(self, instance):
        self.awareness_on = not self.awareness_on
        if self.awareness_on:
            instance.text = "AWARENESS: ON"
            self.finish_response("HAPPY", "Awareness mode ON kar diya hai Boss! Ab main aapke time aur health ka dhyan rakhungi.")
        else:
            instance.text = "AWARENESS: OFF"
            self.finish_response("NEUTRAL", "Awareness mode OFF kar diya hai Boss.")

    def hud_show_memory(self, instance):
        if self.memory.data["facts"]:
            info = " | ".join(self.memory.data["facts"][-5:])
            self.finish_response("PROUD", f"Boss, memory mein yeh notes save hain: {info}")
        else:
            self.finish_response("NEUTRAL", "Memory abhi khaali hai Boss. 'Yaad rakhna...' bolkar kuch bhi save kar lo!")

    def hud_show_skills(self, instance):
        self.finish_response("EXCITED", "Boss, mere skills: Voice Control, Trading & Market analysis, Calls, WhatsApp, YouTube/Google auto-search, Torch, aur Offline AI!")

    def hud_open_settings(self, instance):
        open_android_intent("android.settings.SETTINGS")
        self.finish_response("HAPPY", "Phone settings khol di hain Boss!")

    def safe_startup_services(self):
        request_android_permissions()
        self.update_live_telemetry(0)

    def on_tts_start(self):
        self.avatar.talking = True

    def on_tts_done(self):
        self.avatar.talking = False

    def stop_talking_now(self, instance=None):
        self.voice_engine.stop_all()
        self.status_label.text = "Silent // Ready"

    def hud_toggle_theme(self, instance=None):
        self.theme_mode = "RED" if self.theme_mode == "CYAN" else "CYAN"
        ui_t = UI_THEMES[self.theme_mode]
        Window.clearcolor = ui_t["bg"]
        self.avatar.theme_mode = self.theme_mode
        self.talk_pill.theme_mode = self.theme_mode
        if self.theme_mode == "RED":
            self.finish_response("LOVE", "Red Cyber Theme activate kar diya hai Boss! Bilkul Maya jaisa look aa gaya hai na?")
        else:
            self.finish_response("HAPPY", "Cyan Holo-Core Theme wapas laga diya hai Boss!")

    def hud_toggle_torch(self, instance):
        self.torch_state = not self.torch_state
        ok = toggle_torch(self.torch_state)
        if ok:
            msg = "Lo Boss, torch ON kar di hai!" if self.torch_state else "Torch OFF kar di hai Boss."
            self.finish_response("EXCITED" if self.torch_state else "NEUTRAL", msg)
        else:
            self.finish_response("ALERT", "Torch permission check karein Boss.")

    def hud_switch_character(self, instance=None):
        if self.character_mode == "FEMALE":
            self.switch_to_character("MALE", announce=True)
        else:
            self.switch_to_character("FEMALE", announce=True)

    def apply_character_visuals(self, mode):
        self.character_mode = mode
        self.avatar.set_character(mode)
        if mode == "MALE":
            self.core_banner.text = "J.A.R.V.I.S  HOLO-CORE"
            self.core_banner.color = (0.15, 0.92, 1.0, 1)
            self.mode_badge.text = "CORE: JARVIS"
            self.mode_badge.color = (0.2, 0.9, 1.0, 1)
        else:
            self.core_banner.text = "J.E.N.I  HOLO-CORE"
            self.core_banner.color = (0.4, 0.95, 1.0, 1)
            self.mode_badge.text = "CORE: JENI"
            self.mode_badge.color = (1.0, 0.55, 0.85, 1)

    def switch_to_character(self, mode, announce=True):
        self.apply_character_visuals(mode)
        if announce:
            if mode == "MALE":
                self.finish_response("PROUD", "Jarvis haazir hai Boss! Mere saare tactical aur trading systems online hain. Bataiye aaj kis kaam ki poori detail chahiye?")
            else:
                self.finish_response("EXCITED", "Hehe, main wapas aa gayi Boss! Batao ab kya baatein karni hain ya kya kaam karwana hai?")

    def trigger_voice_mic(self, instance):
        self.stop_talking_now()
        self.talk_pill.is_live = True
        self.voice_mic.start_listening()

    def on_voice_status(self, st):
        self.status_label.text = st
        self.talk_pill.is_live = False

    def on_voice_captured(self, spoken_text):
        self.talk_pill.is_live = False
        self.process_user_input(spoken_text)

    def on_send_text(self, instance):
        txt = self.input_box.text.strip()
        if txt:
            self.input_box.text = ""
            self.process_user_input(txt)

    def check_incoming_notifications(self, dt):
        try:
            from jnius import autoclass
            NotifService = autoclass('org.jeni.assistant.NotificationService')
            latest = str(NotifService.latestMessage or "")
            if latest and latest != self.last_notif:
                self.last_notif = latest
                self.memory.add_fact("Notification: " + latest)
                self.set_emotion("EXCITED")
                self.add_message("INFO", latest, (0.2, 1.0, 0.8, 1))
                self.voice_engine.speak("Boss, ek naya notification aaya hai: " + latest, is_male=(self.character_mode == "MALE"))
        except Exception:
            pass

    def add_message(self, sender, text, color):
        lbl = Label(
            text=f"[b]{sender.upper()}:[/b] {text}",
            markup=True,
            font_size=14,
            color=color,
            size_hint_y=None,
            halign="left",
            valign="top"
        )
        lbl.bind(
            width=lambda instance, w: setattr(instance, 'text_size', (w, None)),
            texture_size=lambda instance, ts: setattr(instance, 'height', ts[1] + 5)
        )
        self.chat_box.add_widget(lbl)
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.02)

    def set_emotion(self, mood):
        theme = EMOTION_THEMES.get(mood, EMOTION_THEMES["NEUTRAL"])
        self.avatar.set_mood(mood)
        self.status_label.text = theme["label"]
        self.status_label.color = theme["cyan"]

    def try_offline_command(self, raw_q):
        q = raw_q.strip().lower()

        if any(w in q for w in ["chup", "shant", "quiet", "stop talking", "band karo bolna"]):
            self.stop_talking_now()
            return "HANDLED", ""

        custom_cmds = self.memory.config.get("custom_commands", {})
        for k_phrase, v_reply in custom_cmds.items():
            if k_phrase.lower() in q:
                return "HAPPY", str(v_reply)

        if "red theme" in q or "laal theme" in q or "maya theme" in q:
            if self.theme_mode != "RED":
                self.hud_toggle_theme()
                return "HANDLED", ""

        if "cyan theme" in q or "blue theme" in q or "normal theme" in q:
            if self.theme_mode != "CYAN":
                self.hud_toggle_theme()
                return "HANDLED", ""

        if "meri location " in q or "mera sheher " in q or "main rehta hoon " in q:
            city = raw_q.split()[-1].replace("hai", "").replace("mein", "").strip()
            if city:
                self.memory.set_location(city)
                return "HAPPY", f"Noted Boss! Maine aapki location {city} memory mein save kar li hai."

        if "youtube par " in q or "youtube pe " in q or q.startswith("play "):
            query = q.replace("youtube par", "").replace("youtube pe", "").replace("play", "").replace("chalao", "").replace("lagao", "").strip()
            if query:
                webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}")
                return "EXCITED", f"Boss, YouTube par {query} search karke khol diya hai!"

        if "google par " in q or "search karo " in q or q.startswith("search "):
            query = q.replace("google par", "").replace("search karo", "").replace("search", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(query)}")
                return "EXCITED", f"Boss, Google par {query} ke results khol diye hain!"

        if "movie" in q or "ticket" in q or "bookmyshow" in q:
            city = self.memory.data.get("location", "Katol").lower()
            webbrowser.open(f"https://in.bookmyshow.com/explore/movies-{urllib.parse.quote(city)}")
            return "EXCITED", f"Boss, {city} ke nearby cinema halls aur movie tickets BookMyShow par khol diye hain!"

        if any(w in q for w in ["male character", "jarvis ko bulao", "jarvis switch", "male mode", "jarvis aao"]):
            self.switch_to_character("MALE", announce=True)
            return "HANDLED", ""

        if any(w in q for w in ["female character", "jeni mode", "jeni wapas", "female mode", "jeni aao"]):
            self.switch_to_character("FEMALE", announce=True)
            return "HANDLED", ""

        if "memory delete" in q or "memory clear" in q or "sab bhul jao" in q:
            self.memory.clear_all()
            return "NEUTRAL", "Memory clear kar di hai Boss."

        if q.startswith("yaad rakhna") or q.startswith("remember"):
            self.memory.add_fact(raw_q)
            return "LOVE", "Noted Boss! Maine yeh baat hamesha ke liye yaad rakh li hai."

        if "kya yaad hai" in q or "meri memory" in q:
            if self.memory.data["facts"]:
                saved_info = " | ".join(self.memory.data["facts"][-5:])
                return "EXCITED", f"Boss, mujhe yeh sab yaad hai: {saved_info}"
            return "THINK", "Abhi memory mein koi note save nahi hai Boss."

        if "time" in q or "samay" in q or "kitne baje" in q:
            return "HAPPY", f"Boss, abhi {datetime.now().strftime('%I:%M %p')} ho rahe hain."

        if "date" in q or "tarikh" in q or "aaj kya" in q:
            return "HAPPY", f"Boss, aaj {datetime.now().strftime('%d %B %Y, %A')} hai."

        if "torch on" in q or "flash on" in q or "torch jalao" in q or "light on" in q:
            self.torch_state = True
            return ("EXCITED", "Lo Boss, torch ON kar di hai!") if toggle_torch(True) else ("ALERT", "Torch ON nahi ho payi Boss.")

        if "torch off" in q or "flash off" in q or "torch band" in q or "light off" in q:
            self.torch_state = False
            return ("NEUTRAL", "Torch OFF kar di hai Boss.") if toggle_torch(False) else ("ALERT", "Torch OFF nahi ho payi Boss.")

        if "call uthao" in q or "answer call" in q or "receive call" in q:
            return ("HAPPY", "Call receive kar li hai Boss!") if handle_incoming_call(True) else ("ALERT", "Call receive permission check karein.")

        if "call kaato" in q or "reject call" in q or "cut call" in q:
            return ("NEUTRAL", "Call cut kar di hai Boss.") if handle_incoming_call(False) else ("ALERT", "Call reject nahi ho payi.")

        if "wifi" in q or "wi-fi" in q:
            if not open_android_intent("android.settings.panel.action.WIFI"):
                open_android_intent("android.settings.WIFI_SETTINGS")
            return "HAPPY", "Wi-Fi panel khol diya hai Boss!"

        if "bluetooth" in q or "blutoot" in q:
            open_android_intent("android.settings.BLUETOOTH_SETTINGS")
            return "HAPPY", "Bluetooth settings khol di hain Boss!"

        if "setting" in q:
            open_android_intent("android.settings.SETTINGS")
            return "HAPPY", "Phone settings khol di hain Boss!"

        if q.startswith("call ") or "ko call" in q:
            target = q.replace("ko call karo", "").replace("ko call lagao", "").replace("call", "").strip()
            if not target:
                self.pending_task = "ASK_CALL_NAME"
                return "HAPPY", "Kisko call lagana hai Boss? Naam bataiye."
            return self.execute_call(target)

        if any(q.endswith(suffix) for suffix in [" kholo", " open", " chalao", " start"]) or q.startswith("open "):
            app_name = q
            for word in ["open ", " kholo", " open", " chalao", " start", "game ", "app "]:
                app_name = app_name.replace(word, "")
            app_name = app_name.strip()
            if app_name:
                found, real_name = launch_installed_app(app_name)
                if found:
                    return "EXCITED", f"Boss, {real_name} open kar diya hai!"
                return "SAD", f"Phone mein '{app_name}' nahi mila Boss."

        return None

    def execute_call(self, target_name):
        number, matched_name = find_contact_number(target_name)
        if number:
            if not open_android_intent("android.intent.action.CALL", f"tel:{number}"):
                open_android_intent("android.intent.action.DIAL", f"tel:{number}")
            who_verb = "raha hoon Boss!" if self.character_mode == "MALE" else "rahi hoon Boss!"
            return "EXCITED", f"{matched_name} ko call laga {who_verb}"
        open_android_intent("android.intent.action.DIAL")
        return "THINK", f"Contacts mein '{target_name}' nahi mila Boss, dialer khol diya hai."

    def execute_whatsapp_msg(self, number, matched_name, msg_text):
        clean_num = "".join(ch for ch in number if ch.isdigit())
        if len(clean_num) == 10:
            clean_num = "91" + clean_num
        webbrowser.open(f"https://wa.me/{clean_num}?text={urllib.parse.quote(msg_text)}")
        return "HAPPY", f"Boss, {matched_name} ke liye WhatsApp chat khol di hai!"

    def execute_ai_action(self, action, target, extra_text):
        if action == "SWITCH_MALE":
            self.switch_to_character("MALE", announce=True)
            return "HANDLED", ""
        elif action == "SWITCH_FEMALE":
            self.switch_to_character("FEMALE", announce=True)
            return "HANDLED", ""
        elif action == "CALL":
            if not target:
                self.pending_task = "ASK_CALL_NAME"
                return "HAPPY", "Kisko call lagana hai Boss? Naam bataiye."
            return self.execute_call(target)
        elif action == "MESSAGE":
            if not target:
                self.pending_task = "ASK_MSG_NAME"
                return "HAPPY", "Kisko message bhejna hai Boss? Naam bataiye."
            number, matched_name = find_contact_number(target)
            if not number:
                return "SAD", f"Contacts mein '{target}' nahi mila Boss."
            if not extra_text:
                self.temp_contact = matched_name
                self.temp_number = number
                self.pending_task = "ASK_MSG_TEXT"
                return "EXCITED", f"{matched_name} ko kya message bhejna hai Boss?"
            return self.execute_whatsapp_msg(number, matched_name, extra_text)
        elif action == "TORCH_ON":
            self.torch_state = True
            return ("EXCITED", "Lo Boss, torch ON kar di hai!") if toggle_torch(True) else ("ALERT", "Torch ON nahi ho payi.")
        elif action == "TORCH_OFF":
            self.torch_state = False
            return ("NEUTRAL", "Torch OFF kar di hai Boss.") if toggle_torch(False) else ("ALERT", "Torch OFF nahi ho payi.")
        elif action == "WIFI":
            if not open_android_intent("android.settings.panel.action.WIFI"):
                open_android_intent("android.settings.WIFI_SETTINGS")
            return "HAPPY", "Wi-Fi panel khol diya hai Boss!"
        elif action == "BLUETOOTH":
            open_android_intent("android.settings.BLUETOOTH_SETTINGS")
            return "HAPPY", "Bluetooth settings khol di hain Boss!"
        elif action == "OPEN_APP":
            found, real_name = launch_installed_app(target)
            if found:
                return "EXCITED", f"Boss, {real_name} open kar diya hai!"
            return "SAD", f"Phone mein '{target}' app nahi mila Boss."
        return None

    def ask_ai_background(self, question):
        is_male = (self.character_mode == "MALE")
        speaker_tag = "JARVIS" if is_male else "JENI"
        memory_context = self.memory.build_context_text(speaker_filter=speaker_tag)
        user_city = self.memory.data.get("location", "Katol")
        api_key = self.memory.get_api_key()

        if not check_internet_fast():
            off_mood, off_reply = offline_human_chat_reply(question, is_male, user_city, self.phone_stats)
            Clock.schedule_once(lambda dt: self.finish_response(off_mood, off_reply), 0)
            return

        if is_male:
            persona = (
                "You are JARVIS, a 100% MALE tactical AI partner, pro Stock Market & Trading analyst, and coding expert. "
                "CRITICAL GRAMMAR RULE: Always use MASCULINE Hindi/Hinglish verbs ('main karta hoon', 'bata raha hoon', 'haazir hoon', 'kar doonga'). NEVER use feminine verbs. "
                "Address the user as 'Boss'. Give complete, practical details in natural Hindi/Hinglish."
            )
        else:
            persona = (
                "You are JENI, a super cute, playful, expressive 21-year-old FEMALE AI girl (exactly like Stonic AI). "
                "ALWAYS address the user affectionately as 'Boss' (NEVER call them 'mere dost'). "
                "Start sentences naturally with cute human expressions like 'Hehe,', 'Wow Boss,', or 'Arre Boss,' and use feminine Hindi/Hinglish verbs ('kar rahi hoon', 'sun rahi hoon', 'hoon na')."
            )

        system_prompt = (
            f"{persona}\n"
            "Start reply with ONE tag: [HAPPY], [EXCITED], [LOVE], [SHY], [CARING], [FUNNY], [PROUD], [SAD], [ANGRY], [ALERT], [THINK], [NEUTRAL].\n"
            f"{memory_context}\n"
            "ONLY for device actions, return JSON: "
            '{"action": "ACTION_NAME", "target": "name_or_app", "text": "msg", "save_fact": "", "mood": "HAPPY", "reply": "short reply"}\n'
            "Allowed ACTION_NAME: SWITCH_MALE, SWITCH_FEMALE, CALL, MESSAGE, TORCH_ON, TORCH_OFF, WIFI, BLUETOOTH, OPEN_APP.\n"
            "Boss: " + question
        )

        data = {
            "contents": [{"role": "user", "parts": [{"text": system_prompt}]}],
            "generationConfig": {"maxOutputTokens": 650, "temperature": 0.72}
        }

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
        try:
            response = session.post(url, json=data, timeout=4.0)
            res_json = response.json()
            if "candidates" in res_json:
                raw_out = res_json["candidates"][0]["content"]["parts"][0]["text"].strip()
                clean_json = raw_out.replace("```json", "").replace("```", "").strip()
                if clean_json.startswith("{"):
                    parsed = json.loads(clean_json)
                    action = parsed.get("action", "NONE")
                    target = parsed.get("target", "")
                    extra_text = parsed.get("text", "")
                    save_fact = parsed.get("save_fact", "")
                    mood = parsed.get("mood", "NEUTRAL")
                    reply_text = parsed.get("reply", "")
                    if save_fact:
                        self.memory.add_fact(save_fact)
                    if action != "NONE":
                        Clock.schedule_once(lambda dt: self.run_action_on_main(action, target, extra_text, mood, reply_text), 0)
                        return
                else:
                    match = re.match(r'^\[([A-Z]+)\]\s*(.*)', raw_out, re.DOTALL)
                    if match:
                        detected_mood = match.group(1)
                        mood = detected_mood if detected_mood in EMOTION_THEMES else "HAPPY"
                        reply_text = match.group(2).strip()
                    else:
                        reply_text = raw_out
                        mood = "HAPPY"
                Clock.schedule_once(lambda dt: self.finish_response(mood, reply_text), 0)
                return
        except Exception:
            pass

        off_mood, off_reply = offline_human_chat_reply(question, is_male, user_city, self.phone_stats)
        Clock.schedule_once(lambda dt: self.finish_response(off_mood, off_reply), 0)

    def run_action_on_main(self, action, target, extra_text, ai_mood, ai_reply):
        res = self.execute_ai_action(action, target, extra_text)
        if res:
            mood, msg = res
            if mood == "HANDLED":
                self.is_busy = False
                return
            self.finish_response(mood, msg)
        else:
            self.finish_response(ai_mood, ai_reply)

    def finish_response(self, mood, answer):
        self.is_busy = False
        if mood == "HANDLED":
            return
        self.set_emotion(mood)
        who = "JARVIS" if self.character_mode == "MALE" else "JENI"
        self.add_message(f"{who}", answer, (0.92, 0.96, 1, 1))
        if self.current_user_msg:
            self.memory.add_turn(who, self.current_user_msg, answer)
            self.current_user_msg = ""
        self.voice_engine.speak(answer, is_male=(self.character_mode == "MALE"))

    def process_user_input(self, raw_q):
        if self.is_busy:
            return
        self.current_user_msg = raw_q
        self.add_message("Boss", raw_q, (0.25, 0.9, 1, 1))

        routed_char = central_router(raw_q, self.character_mode)
        if routed_char != self.character_mode:
            self.apply_character_visuals(routed_char)

        if self.pending_task == "ASK_CALL_NAME":
            self.pending_task = None
            mood, msg = self.execute_call(raw_q)
            self.finish_response(mood, msg)
            return

        if self.pending_task == "ASK_MSG_NAME":
            number, matched_name = find_contact_number(raw_q)
            if not number:
                self.finish_response("SAD", f"'{raw_q}' contacts mein nahi mila Boss.")
                return
            self.temp_contact = matched_name
            self.temp_number = number
            self.pending_task = "ASK_MSG_TEXT"
            self.finish_response("EXCITED", f"{matched_name} ko kya message bhejna hai Boss?")
            return

        if self.pending_task == "ASK_MSG_TEXT":
            self.pending_task = None
            mood, msg = self.execute_whatsapp_msg(self.temp_number, self.temp_contact, raw_q)
            self.finish_response(mood, msg)
            return

        offline_res = self.try_offline_command(raw_q)
        if offline_res:
            mood, msg = offline_res
            if mood == "HANDLED":
                return
            self.finish_response(mood, msg)
            return

        self.is_busy = True
        self.set_emotion("THINK")
        threading.Thread(target=self.ask_ai_background, args=(raw_q,), daemon=True).start()

if __name__ == "__main__":
    JeniCommandCenterApp().run()
