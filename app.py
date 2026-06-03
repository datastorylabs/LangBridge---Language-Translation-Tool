import streamlit as st
import requests
import json
import time
from datetime import datetime

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="LangBridge — Translation Tool",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# LANGUAGE MAP
# ─────────────────────────────────────────────
LANGUAGES = {
    "Auto Detect":      "auto",
    "English":          "en",
    "Urdu":             "ur",
    "Arabic":           "ar",
    "French":           "fr",
    "Spanish":          "es",
    "German":           "de",
    "Chinese (Simplified)": "zh",
    "Chinese (Traditional)": "zh-TW",
    "Japanese":         "ja",
    "Korean":           "ko",
    "Hindi":            "hi",
    "Portuguese":       "pt",
    "Russian":          "ru",
    "Italian":          "it",
    "Dutch":            "nl",
    "Turkish":          "tr",
    "Polish":           "pl",
    "Bengali":          "bn",
    "Punjabi":          "pa",
    "Persian (Farsi)":  "fa",
    "Indonesian":       "id",
    "Malay":            "ms",
    "Swahili":          "sw",
    "Greek":            "el",
    "Swedish":          "sv",
    "Norwegian":        "no",
    "Danish":           "da",
    "Finnish":          "fi",
    "Czech":            "cs",
    "Romanian":         "ro",
    "Hungarian":        "hu",
    "Ukrainian":        "uk",
    "Hebrew":           "he",
    "Thai":             "th",
    "Vietnamese":       "vi",
}

# ─────────────────────────────────────────────
# TRANSLATION FUNCTION (MyMemory API — free)
# ─────────────────────────────────────────────
def translate_text(text: str, source_lang: str, target_lang: str) -> dict:
    """
    Uses MyMemory API — free, no key needed, 5000 chars/day per IP.
    Falls back gracefully on error.
    """
    if not text.strip():
        return {"success": False, "error": "No text provided."}

    if source_lang == "auto":
        lang_pair = f"en|{target_lang}"  # Let API infer source
        url = f"https://api.mymemory.translated.net/get"
        params = {
            "q": text,
            "langpair": f"autodetect|{target_lang}",
        }
    else:
        lang_pair = f"{source_lang}|{target_lang}"
        url = "https://api.mymemory.translated.net/get"
        params = {
            "q": text,
            "langpair": lang_pair,
        }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("responseStatus") == 200:
            translated = data["responseData"]["translatedText"]
            match_quality = data["responseData"].get("match", 0)

            # MyMemory sometimes returns error strings as translation
            if "MYMEMORY WARNING" in translated or "PLEASE SELECT" in translated:
                return {
                    "success": False,
                    "error": "Daily free limit reached or unsupported language pair. Try again tomorrow or use a different pair."
                }

            return {
                "success": True,
                "translation": translated,
                "quality": round(match_quality * 100, 1) if isinstance(match_quality, float) else None,
                "char_count": len(text)
            }
        else:
            return {
                "success": False,
                "error": data.get("responseDetails", "Translation failed.")
            }

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out. Check your connection."}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "No internet connection."}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}


# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #0a0a0f;
    color: #e8e4d9;
}

/* ── Header ── */
.app-header {
    text-align: center;
    padding: 3rem 0 2rem;
    border-bottom: 1px solid #1e1e2e;
    margin-bottom: 2.5rem;
}

.app-title {
    font-family: 'DM Serif Display', serif;
    font-size: 3.2rem;
    color: #e8e4d9;
    letter-spacing: -1px;
    margin: 0;
    line-height: 1;
}

.app-title span {
    color: #c8a97e;
    font-style: italic;
}

.app-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    color: #5a5a6e;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 0.6rem;
}

/* ── Card Panels ── */
.panel {
    background: #111118;
    border: 1px solid #1e1e2e;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

/* ── Select boxes ── */
.stSelectbox label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #5a5a6e !important;
}

.stSelectbox > div > div {
    background: #0d0d15 !important;
    border: 1px solid #2a2a3e !important;
    border-radius: 8px !important;
    color: #e8e4d9 !important;
}

/* ── Text areas ── */
.stTextArea label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #5a5a6e !important;
}

.stTextArea textarea {
    background: #0d0d15 !important;
    border: 1px solid #2a2a3e !important;
    border-radius: 8px !important;
    color: #e8e4d9 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    line-height: 1.7 !important;
    resize: vertical;
}

.stTextArea textarea:focus {
    border-color: #c8a97e !important;
    box-shadow: 0 0 0 2px rgba(200, 169, 126, 0.1) !important;
}

/* ── Button ── */
.stButton > button {
    background: #c8a97e !important;
    color: #0a0a0f !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    padding: 0.7rem 2rem !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    background: #e0bf90 !important;
    transform: translateY(-1px);
}

/* ── Result box ── */
.result-box {
    background: #0d0d15;
    border: 1px solid #2a2a3e;
    border-left: 3px solid #c8a97e;
    border-radius: 8px;
    padding: 1.5rem;
    margin-top: 1rem;
    font-family: 'DM Sans', sans-serif;
    font-size: 1.05rem;
    line-height: 1.75;
    color: #e8e4d9;
    min-height: 80px;
}

/* ── Meta badges ── */
.meta-row {
    display: flex;
    gap: 0.75rem;
    margin-top: 0.75rem;
    flex-wrap: wrap;
}

.badge {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 1px;
    color: #5a5a6e;
    background: #1a1a28;
    border: 1px solid #2a2a3e;
    border-radius: 4px;
    padding: 0.2rem 0.6rem;
}

/* ── Error ── */
.error-box {
    background: #1a0f0f;
    border: 1px solid #4a1a1a;
    border-left: 3px solid #e05050;
    border-radius: 8px;
    padding: 1rem 1.5rem;
    margin-top: 1rem;
    color: #e08080;
    font-family: 'DM Mono', monospace;
    font-size: 0.85rem;
}

/* ── History table ── */
.history-item {
    background: #0d0d15;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
    font-size: 0.9rem;
}

.history-item .langs {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #c8a97e;
    letter-spacing: 1px;
    margin-bottom: 0.3rem;
}

.history-item .original { color: #5a5a6e; }
.history-item .arrow { color: #2a2a3e; margin: 0 0.3rem; }
.history-item .translated { color: #e8e4d9; }

/* ── Divider ── */
hr { border-color: #1e1e2e !important; }

/* ── Sidebar ── */
.css-1d391kg { background: #0d0d15; }

/* ── Char counter ── */
.char-count {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #3a3a50;
    text-align: right;
    margin-top: 0.3rem;
}
.char-count.warn { color: #c8a97e; }
.char-count.danger { color: #e05050; }

</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

if "result" not in st.session_state:
    st.session_state.result = None

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1 class="app-title">Lang<span>Bridge</span></h1>
    <p class="app-subtitle">Neural Translation Interface · Powered by MyMemory API</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN LAYOUT
# ─────────────────────────────────────────────
left_col, right_col = st.columns([1, 1], gap="large")

lang_list = list(LANGUAGES.keys())

with left_col:
    st.markdown("**Source**", help="The language of your input text")

    source_lang_name = st.selectbox(
        "Source Language",
        options=lang_list,
        index=0,  # Auto Detect
        key="source_lang",
        label_visibility="collapsed"
    )

    input_text = st.text_area(
        "Input Text",
        placeholder="Enter text to translate...",
        height=220,
        max_chars=5000,
        key="input_text",
        label_visibility="collapsed"
    )

    char_count = len(input_text)
    char_class = "danger" if char_count > 4500 else "warn" if char_count > 3000 else ""
    st.markdown(f'<p class="char-count {char_class}">{char_count} / 5000</p>', unsafe_allow_html=True)

with right_col:
    st.markdown("**Target**", help="The language to translate into")

    target_lang_name = st.selectbox(
        "Target Language",
        options=[l for l in lang_list if l != "Auto Detect"],
        index=0,  # English
        key="target_lang",
        label_visibility="collapsed"
    )

    # Translation output area
    if st.session_state.result:
        r = st.session_state.result
        if r["success"]:
            st.markdown(f'<div class="result-box">{r["translation"]}</div>', unsafe_allow_html=True)

            # Meta
            badges = []
            if r.get("quality") is not None:
                badges.append(f'<span class="badge">Match: {r["quality"]}%</span>')
            badges.append(f'<span class="badge">{r["char_count"]} chars</span>')
            badges.append(f'<span class="badge">{LANGUAGES[source_lang_name]} → {LANGUAGES[target_lang_name]}</span>')

            st.markdown(f'<div class="meta-row">{"".join(badges)}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="error-box">Error: {r["error"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="result-box" style="color: #2a2a3e; font-style: italic;">
            Translation will appear here...
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TRANSLATE BUTTON
# ─────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])

with btn_col2:
    if st.button("TRANSLATE", key="translate_btn"):
        if not input_text.strip():
            st.warning("Enter some text first.")
        elif source_lang_name != "Auto Detect" and source_lang_name == target_lang_name:
            st.warning("Source and target languages are the same.")
        else:
            with st.spinner("Translating..."):
                src_code = LANGUAGES[source_lang_name]
                tgt_code = LANGUAGES[target_lang_name]
                result = translate_text(input_text, src_code, tgt_code)
                st.session_state.result = result

                if result["success"]:
                    # Add to history
                    st.session_state.history.insert(0, {
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "source_lang": source_lang_name,
                        "target_lang": target_lang_name,
                        "original": input_text[:80] + ("..." if len(input_text) > 80 else ""),
                        "translated": result["translation"][:80] + ("..." if len(result["translation"]) > 80 else ""),
                    })
                    # Keep last 10
                    st.session_state.history = st.session_state.history[:10]

            st.rerun()


# ─────────────────────────────────────────────
# COPY BUTTON (if translation exists)
# ─────────────────────────────────────────────
if st.session_state.result and st.session_state.result.get("success"):
    translated_text = st.session_state.result["translation"]
    copy_col1, copy_col2, copy_col3 = st.columns([1, 2, 1])
    with copy_col2:
        st.code(translated_text, language=None)
    st.caption("Copy the translation above using the copy icon.")


# ─────────────────────────────────────────────
# TRANSLATION HISTORY
# ─────────────────────────────────────────────
if st.session_state.history:
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("**Recent Translations**")

    clear_col, _ = st.columns([1, 5])
    with clear_col:
        if st.button("Clear History", key="clear_btn"):
            st.session_state.history = []
            st.rerun()

    for item in st.session_state.history:
        st.markdown(f"""
        <div class="history-item">
            <div class="langs">{item['source_lang']} → {item['target_lang']} &nbsp;·&nbsp; {item['timestamp']}</div>
            <span class="original">{item['original']}</span>
            <span class="arrow">→</span>
            <span class="translated">{item['translated']}</span>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<p style="text-align:center; font-family:'DM Mono', monospace; font-size:0.65rem; color:#2a2a3e; letter-spacing:2px;">
    LANGBRIDGE · MYMEMORY API · FREE TIER: 5000 CHARS/DAY PER IP
</p>
""", unsafe_allow_html=True)
