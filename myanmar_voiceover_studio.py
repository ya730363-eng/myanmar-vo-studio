import streamlit as st
import edge_tts
import asyncio
import tempfile
import os
import base64
from pathlib import Path

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="မြန်မာ Voiceover Studio",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap');

  html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0a0a0f;
    color: #e8e4d9;
  }

  .stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0f0f1a 50%, #0a0f0a 100%);
  }

  /* Header */
  .hero {
    text-align: center;
    padding: 3rem 0 2rem 0;
  }
  .hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 900;
    background: linear-gradient(135deg, #a8e6a3 0%, #7dd87d 40%, #4fc84f 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -1px;
  }
  .hero p {
    color: #7a7a8a;
    font-size: 1rem;
    margin-top: 0.5rem;
    font-weight: 300;
  }

  /* Voice cards */
  .voice-card {
    background: linear-gradient(135deg, #141420 0%, #1a1a28 100%);
    border: 1px solid #2a2a3a;
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
    cursor: pointer;
  }
  .voice-card:hover {
    border-color: #4fc84f;
    box-shadow: 0 0 20px rgba(79, 200, 79, 0.1);
  }
  .voice-card.selected {
    border-color: #4fc84f;
    background: linear-gradient(135deg, #0f1f0f 0%, #152015 100%);
    box-shadow: 0 0 30px rgba(79, 200, 79, 0.15);
  }
  .voice-name {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    color: #a8e6a3;
    margin: 0 0 0.3rem 0;
  }
  .voice-meta {
    font-size: 0.8rem;
    color: #5a5a6a;
    font-weight: 300;
  }

  /* Textarea */
  .stTextArea textarea {
    background: #141420 !important;
    border: 1px solid #2a2a3a !important;
    border-radius: 12px !important;
    color: #e8e4d9 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    line-height: 1.7 !important;
    padding: 1rem !important;
    resize: vertical !important;
  }
  .stTextArea textarea:focus {
    border-color: #4fc84f !important;
    box-shadow: 0 0 15px rgba(79, 200, 79, 0.1) !important;
  }

  /* Sliders */
  .stSlider > div > div > div > div {
    background: #4fc84f !important;
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, #4fc84f 0%, #3da83d 100%) !important;
    color: #0a0a0f !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 1rem !important;
    padding: 0.75rem 2rem !important;
    width: 100% !important;
    transition: all 0.3s ease !important;
    letter-spacing: 0.3px !important;
  }
  .stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(79, 200, 79, 0.3) !important;
  }

  /* Stats bar */
  .stats-bar {
    display: flex;
    gap: 2rem;
    padding: 1rem 1.5rem;
    background: #141420;
    border: 1px solid #2a2a3a;
    border-radius: 12px;
    margin: 1rem 0;
  }
  .stat-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .stat-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.5rem;
    color: #4fc84f;
    font-weight: 700;
  }
  .stat-label {
    font-size: 0.72rem;
    color: #5a5a6a;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  /* Audio player */
  audio {
    width: 100%;
    border-radius: 12px;
    margin-top: 1rem;
  }

  /* Section labels */
  .section-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #5a5a6a;
    margin-bottom: 0.75rem;
    font-weight: 500;
  }

  /* Divider */
  hr {
    border-color: #2a2a3a !important;
    margin: 1.5rem 0 !important;
  }

  /* Success / error */
  .stSuccess {
    background: #0f1f0f !important;
    border: 1px solid #4fc84f !important;
    border-radius: 12px !important;
  }
  .stError {
    background: #1f0f0f !important;
    border: 1px solid #c84f4f !important;
    border-radius: 12px !important;
  }

  /* Hide streamlit branding */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 0 !important; max-width: 1100px; }
</style>
""", unsafe_allow_html=True)


# ─── Voice Definitions ─────────────────────────────────────────────────────────
VOICES = {
    "Thiha (သီဟ) — ကျား": {
        "voice_id": "my-MM-ThihaNeural",
        "gender": "Male",
        "emoji": "🎙️",
        "desc": "သဘာဝကျသော ကျားသံ — Narration, Recap အတွက် အသင့်တော်ဆုံး"
    },
    "Nilar (နီလာ) — မ": {
        "voice_id": "my-MM-NilarNeural",
        "gender": "Female",
        "emoji": "🎤",
        "desc": "ချိုသာသော မသံ — Documentary, Story အတွက် အသင့်တော်ဆုံး"
    },
}


# ─── TTS Engine ────────────────────────────────────────────────────────────────
async def generate_audio(text: str, voice_id: str, rate: str, pitch: str) -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp_path = tmp.name

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice_id,
        rate=rate,
        pitch=pitch,
    )
    await communicate.save(tmp_path)

    with open(tmp_path, "rb") as f:
        audio_bytes = f.read()

    os.unlink(tmp_path)
    return audio_bytes


def run_tts(text: str, voice_id: str, rate: str, pitch: str) -> bytes:
    return asyncio.run(generate_audio(text, voice_id, rate, pitch))


def count_words(text: str) -> int:
    # Myanmar words separated by spaces + basic split
    return len([w for w in text.split() if w.strip()])


def count_chars(text: str) -> int:
    return len(text)


def get_audio_download_link(audio_bytes: bytes, filename: str) -> str:
    b64 = base64.b64encode(audio_bytes).decode()
    return f'<a href="data:audio/mp3;base64,{b64}" download="{filename}" style="color:#4fc84f;text-decoration:none;font-size:0.9rem;">⬇ MP3 Download</a>'


# ─── UI ────────────────────────────────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero">
  <h1>🎙️ မြန်မာ Voiceover Studio</h1>
  <p>Powered by Microsoft Edge TTS · Thiha & Nilar Neural Voices · Unlimited Words</p>
</div>
""", unsafe_allow_html=True)

# Layout
col_left, col_right = st.columns([3, 2], gap="large")

with col_left:
    # Text area
    st.markdown('<div class="section-label">📝 Script / စာသား</div>', unsafe_allow_html=True)
    text_input = st.text_area(
        label="",
        placeholder="ဒီနေရာမှာ မြန်မာစာ ရိုက်ထည့်ပါ...\n\nစာလုံးရေ အကန့်အသတ် မရှိပါ။ ကြိုက်သလောက် ရေးနိုင်ပါတယ်။",
        height=280,
        label_visibility="collapsed",
    )

    # Stats bar
    word_count = count_words(text_input) if text_input else 0
    char_count = count_chars(text_input) if text_input else 0
    line_count = len(text_input.splitlines()) if text_input else 0

    st.markdown(f"""
    <div class="stats-bar">
      <div class="stat-item">
        <span class="stat-value">∞</span>
        <span class="stat-label">Word Limit</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{word_count:,}</span>
        <span class="stat-label">Words</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{char_count:,}</span>
        <span class="stat-label">Characters</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{line_count:,}</span>
        <span class="stat-label">Lines</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

with col_right:
    # Voice selection
    st.markdown('<div class="section-label">🎭 Voice ရွေးချယ်ရန်</div>', unsafe_allow_html=True)

    selected_voice_name = st.radio(
        label="",
        options=list(VOICES.keys()),
        label_visibility="collapsed",
    )
    voice_info = VOICES[selected_voice_name]

    st.markdown(f"""
    <div class="voice-card selected">
      <div class="voice-name">{voice_info['emoji']} {selected_voice_name}</div>
      <div class="voice-meta">{voice_info['desc']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Speed control
    st.markdown('<div class="section-label">⚡ အမြန်နှုန်း (Rate)</div>', unsafe_allow_html=True)
    rate_val = st.slider("Rate", min_value=-50, max_value=50, value=0, step=5, label_visibility="collapsed")
    rate_str = f"+{rate_val}%" if rate_val >= 0 else f"{rate_val}%"

    # Pitch control
    st.markdown('<div class="section-label">🎵 အသံမြင့်နိမ့် (Pitch)</div>', unsafe_allow_html=True)
    pitch_val = st.slider("Pitch", min_value=-20, max_value=20, value=0, step=2, label_visibility="collapsed")
    pitch_str = f"+{pitch_val}Hz" if pitch_val >= 0 else f"{pitch_val}Hz"

    st.markdown("---")

    # Generate button
    generate_btn = st.button("🎙️ Generate Voiceover", use_container_width=True)


# ─── Generation Logic ──────────────────────────────────────────────────────────
if generate_btn:
    if not text_input or not text_input.strip():
        st.error("⚠️ စာသား ထည့်သွင်းပါ။")
    else:
        with st.spinner("🎙️ Audio ထုတ်လုပ်နေသည်..."):
            try:
                audio_bytes = run_tts(
                    text=text_input.strip(),
                    voice_id=voice_info["voice_id"],
                    rate=rate_str,
                    pitch=pitch_str,
                )

                st.success(f"✅ Audio ထုတ်လုပ်ပြီး! ({word_count:,} words · {char_count:,} chars)")

                # Audio player
                st.audio(audio_bytes, format="audio/mp3")

                # Download
                voice_short = "thiha" if "Thiha" in selected_voice_name else "nilar"
                filename = f"myanmar_vo_{voice_short}.mp3"
                st.markdown(
                    get_audio_download_link(audio_bytes, filename),
                    unsafe_allow_html=True
                )

                # Session history
                if "history" not in st.session_state:
                    st.session_state.history = []
                st.session_state.history.append({
                    "voice": selected_voice_name,
                    "words": word_count,
                    "chars": char_count,
                    "preview": text_input[:60] + "..." if len(text_input) > 60 else text_input,
                })

            except Exception as e:
                st.error(f"❌ Error: {str(e)}\n\n`pip install edge-tts` ကို run ကြည့်ပါ။")


# ─── History ───────────────────────────────────────────────────────────────────
if "history" in st.session_state and st.session_state.history:
    st.markdown("---")
    st.markdown('<div class="section-label">📋 Generation History (this session)</div>', unsafe_allow_html=True)
    for i, item in enumerate(reversed(st.session_state.history[-5:]), 1):
        st.markdown(f"""
        <div style="background:#141420;border:1px solid #2a2a3a;border-radius:10px;padding:0.75rem 1rem;margin-bottom:0.5rem;font-size:0.85rem;">
          <span style="color:#4fc84f;font-weight:500;">#{len(st.session_state.history)-i+1}</span>
          &nbsp;·&nbsp; {item['voice']}
          &nbsp;·&nbsp; <span style="color:#7a7a8a;">{item['words']} words</span>
          &nbsp;·&nbsp; <span style="color:#5a5a6a;font-style:italic;">"{item['preview']}"</span>
        </div>
        """, unsafe_allow_html=True)


# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2rem 0 1rem;color:#3a3a4a;font-size:0.78rem;">
  Myanmar Voiceover Studio · Edge TTS · my-MM-ThihaNeural & my-MM-NilarNeural · Unlimited Words
</div>
""", unsafe_allow_html=True)
