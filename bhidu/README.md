# Bhidu — Aapka Voice Assistant 🎙️

**Bhidu** ek voice assistant hai jo aapke **Windows laptop** ko aawaz se control
karta hai. Use bulao, command bolo — wo apps kholega, websites kholega, search
karega, volume/brightness badlega, screenshot lega, system status batayega,
screen lock/shutdown karega, jokes sunayega, aur bahut kuch.

> Bina mic ke try karna hai? **Text mode** hai — keyboard se command type karke
> sab kuch test kar sakte ho.

---

## ⚡ Quick start (Windows)

1. **Python install karo** (3.9+): https://www.python.org/downloads/
   Install karte waqt *"Add Python to PATH"* zaroor tick karna.
2. Yeh project download/clone karo.
3. Folder me `run.bat` par **double-click** karo.
   - Pehli baar yeh khud virtual environment banakar saari dependencies install
     karega, phir Bhidu start ho jayega.
4. Bhidu ready bole, to pehle **"Bhidu"** bolo, phir apni command. Jaise:
   - *"Bhidu, notepad kholo"*
   - *"Bhidu, youtube par arijit singh chalao"*
   - *"Bhidu, kitne baje hain"*

### Manual setup (agar `.bat` na chalana ho)
```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## 🎛️ Chalane ke options

| Command | Kya karta hai |
|---|---|
| `python main.py` | Voice mode (microphone chahiye) |
| `python main.py --text` | **Text mode** — bina mic ke, command type karo |
| `python main.py --no-wake` | Wake word ("Bhidu") ki zaroorat nahi, seedha command |
| `python main.py --lang hi-IN` | Hindi me sun-na (default `en-IN` = Hinglish) |
| `python main.py --name jarvis` | Wake word / naam badlo |
| `python main.py --voice Heera` | Koi khaas TTS voice chuno |

---

## 🗣️ Bhidu kya-kya samajhta hai

| Aap bolo (Hinglish) | Bhidu karega |
|---|---|
| "namaste" / "kaise ho" | Greeting |
| "tumhara naam kya hai" | Apna intro |
| "kitne baje hain" / "aaj kaunsa din hai" | Time / date |
| "notepad kholo", "chrome kholo", "calculator khol do" | App launch |
| "youtube kholo", "gmail kholo", "github kholo" | Website kholna |
| "youtube par `<gaana>` chalao" | YouTube par search/play |
| "`<topic>` search karo" / "google karo `<topic>`" | Google search |
| "`<vyakti>` ke baare me batao" / "who is `<X>`" | Wikipedia summary |
| "volume badha do / kam karo / mute karo" | Volume control |
| "brightness 70" | Brightness set |
| "screenshot le lo" | Screenshot (home folder me save) |
| "battery kitni hai" | Battery status |
| "cpu usage batao" | CPU/RAM usage |
| "screen lock kar do" | Screen lock |
| "laptop shutdown karo" / "restart karo" / "sula do" | Power control |
| "cancel shutdown" | Shutdown rok do |
| "note likho `<baat>`" | Note save (`bhidu_notes.txt`) |
| "joke sunao" | Chutkula |
| "help" | Saari cheezein batata hai |
| "bye" / "stop" / "band karo" | Bhidu band |

> Shutdown/restart 20 second ke delay se hota hai — galti se bol diya to
> *"cancel shutdown"* bolkar rok sakte ho.

---

## ⚙️ Customize karo

Sab settings `bhidu/config.py` me hain:
- **Naam / wake word** badlo (`name`).
- **Wake word band** karo (`require_wake_word = False`).
- Apne **apps** aur **websites** ke shortcuts `DEFAULT_APPS` / `DEFAULT_WEBSITES`
  me add karo.
- Bolne ki **speed / volume / voice** (`tts_rate`, `tts_volume`, `tts_voice`).

---

## 🧩 Troubleshooting

### "Microphone setup nahi ho raha" / mic kaam nahi kar raha
Isi order me try karo:
0. **Error me `No module named 'aifc'` ya `'audioop'` dikhe?** Tum **Python 3.13**
   par ho (3.13 me ye modules hata diye gaye hain). Fix:
   ```bat
   pip install --upgrade "SpeechRecognition>=3.14"
   ```
   (Yeh `standard-aifc` + `audioop-lts` backports khud install kar deta hai.)
1. **PyAudio install karo** (mic ke liye yahi chahiye):
   ```bat
   pip install pyaudio
   ```
   Agar fail ho:
   ```bat
   pip install pipwin
   pipwin install pyaudio
   ```
2. **Mic permission ON karo:** Windows **Settings → Privacy & security →
   Microphone** → "Microphone access" ON + "Let desktop apps access your
   microphone" ON.
3. **Default mic set karo:** **Settings → System → Sound → Input** me apna mic
   select karo.
4. **Konsa mic use ho raha hai dekho / chuno:**
   ```bat
   python main.py --list-mics      REM saare mics index ke saath
   python main.py --mic 1          REM index 1 wala mic use karo
   ```

- **Awaaz nahi aa rahi (TTS)?** Bhidu fir bhi screen par jawab print karta hai.
  `--voice` se doosri voice try karo.
- **Mic bilkul nahi hai?** `python main.py --text` se text mode me sab try karo.
- **Internet:** Speech recognition aur Wikipedia ke liye internet chahiye.
  Baaki cheezein (apps, volume, screenshot, time) offline chalti hain.

---

## 🧪 Developers ke liye

```bash
pip install pytest
python -m pytest        # 55+ tests, bina mic ke chalte hain
```

Structure:
```
bhidu/
  config.py     # saari settings
  speech.py     # sunna (STT) + bolna (TTS) + text-mode fallback
  commands.py   # intent matching + command handlers ("dimaag")
  system.py     # Windows OS actions (apps, volume, power, ...)
  assistant.py  # main loop + wake-word handling
main.py         # entry point (CLI args)
tests/          # intent routing ke tests
```

Bana hai ❤️ se — *Bhidu, tera apna assistant.*
