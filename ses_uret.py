#!/usr/bin/env python3
"""Vento Nota Treni seslerini ElevenLabs ile üretir.

Kullanım:  ELEVENLABS_API_KEY=... python3 ses_uret.py [--hepsi]
Varsayılan olarak sadece eksik dosyaları üretir; --hepsi hepsini yeniden üretir.
DİKKAT: ses/ klasöründeki sesler artık ailenin kendi kaydı (2026-12). --hepsi onları ElevenLabs sesiyle değiştirir.
Sesi değiştirmek için VOICE_ID'yi değiştirin.
"""
import base64, json, os, re, subprocess, sys, urllib.request

VOICE_ID = "oPC5I9GKjMReiaM29gjY"  # Gökçe Deniz (genç, sevimli Türkçe kadın sesi)
MODEL = "eleven_multilingual_v2"
OUT = os.environ.get("NOTA_SES_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "ses")
# Konuşma hızı (ElevenLabs: 0.7–1.2). Çocuk için yavaş ve net olsun.
SPEED_NAMES = 0.72
SPEED_TALK = 0.8
# Nota adları ayrıca ses perdesi korunarak biraz uzatılır (1 = uzatma yok).
STRETCH = 0.82

NAMES = {"do": "Do", "re": "Re", "mi": "Mi", "fa": "Fa", "sol": "Sol", "la": "La", "si": "Si"}

PHRASES = {}
for k, v in NAMES.items():
    PHRASES[f"q_{k}"] = f"{v} hangisi?"
# Not: tek heceli nota adları (n_do, n_re...) tek başına okununca bozuk çıkıyor;
# bu yüzden "Do... Re... Mi..." dizisi tek seferde okutulup ffmpeg ile kesiliyor.
PHRASES.update({
    "ok1": "Harika!",
    "ok2": "Süpersin!",
    "ok3": "Bravo!",
    "ok4": "Aferin sana!",
    "ok5": "Çok güzel!",
    "near": "Çok yaklaştın! Bir daha dene.",
    "far": "Olmadı, tekrar dene!",
    "dogrusu": "Doğrusu bu:",
    "fixed": "Düzelttin, aferin!",
    "whatnote": "Bu hangi nota?",
    "findnote": "Dinle ve notayı bul!",
    "station": "Yaşasın! İstasyona vardık!",
    "allfixed": "Tüm zor notaları düzelttin! Harikasın!",
    "welcome": "Vento Nota Treni'ne hoş geldin! Hadi yola çıkalım!",
    "hint": "İşte sana bir ipucu!",
    "streak": "Müthiş bir seri yapıyorsun!",
    "levelup": "Tebrikler! Yeni seviye açıldı!",
    "timeup": "Süre doldu!",
})


def solfej(redo):
    keys = [f"n_{k}" for k in NAMES]
    if not redo and all(os.path.exists(os.path.join(OUT, k + ".mp3")) for k in keys):
        return
    text = "... ".join(NAMES.values()) + "..."
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": MODEL, "language_code": "tr",
                         "voice_settings": {"stability": 0.6, "similarity_boost": 0.8, "style": 0.3, "speed": SPEED_NAMES}}).encode(),
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"},
    )
    d = json.load(urllib.request.urlopen(req, timeout=60))
    tmp = os.path.join(OUT, "_solfej.mp3")
    open(tmp, "wb").write(base64.b64decode(d["audio_base64"]))
    a = d["alignment"]; txt = "".join(a["characters"])
    for (k, _), m in zip(NAMES.items(), re.finditer(r"[A-Za-z]+", txt)):
        s0 = max(0, a["character_start_times_seconds"][m.start()] - 0.04)
        e0 = a["character_end_times_seconds"][m.end() - 1] + 0.4
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-t", str(e0 - s0), "-i", tmp,
                        "-af", f"afade=t=in:d=0.02,afade=t=out:st={e0 - s0 - 0.18}:d=0.18,rubberband=tempo={STRETCH}:pitchq=quality", "-b:a", "64k",
                        os.path.join(OUT, f"n_{k}.mp3")], check=True)
        print("✓", f"n_{k}")
    os.remove(tmp)


def tts(text, path):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_64",
        data=json.dumps({
            "text": text,
            "model_id": MODEL,
            "language_code": "tr",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": SPEED_TALK},
        }).encode(),
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        f.write(r.read())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    redo = "--hepsi" in sys.argv
    solfej(redo)
    for key, text in PHRASES.items():
        p = os.path.join(OUT, key + ".mp3")
        if os.path.exists(p) and not redo:
            continue
        tts(text, p)
        print("✓", key, "→", text)
    with open(os.path.join(OUT, "liste.json"), "w", encoding="utf-8") as f:
        json.dump(sorted(list(PHRASES) + [f"n_{k}" for k in NAMES]), f)
