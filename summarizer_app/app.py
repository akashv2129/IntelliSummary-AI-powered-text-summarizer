import streamlit as st
import google.generativeai as genai
from pypdf import PdfReader
from gtts import gTTS
import tempfile
import os
from dotenv import load_dotenv

# ------------------ Load API Key ------------------

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    st.error("GOOGLE_API_KEY not found. Please add it to Streamlit Secrets.")
    st.stop()

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel('gemini-2.5-flash')

# ------------------ PAGE SETTINGS ------------------
st.set_page_config(
    page_title="IntelliSummary – AI Text Summarizer",
    layout="wide",
    page_icon="🧠"
)

# ------------------ CUSTOM CSS ------------------
st.markdown("""
<style>

body {
    background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 55%, #fad0c4 100%);
    background-attachment: fixed;
}

.stApp {
    background: linear-gradient(
        135deg,
        rgba(255,255,255,0.55),
        rgba(255,255,255,0.25)
    );
    backdrop-filter: blur(15px);
    font-family: 'Segoe UI', sans-serif;
    padding: 1rem;
}

/* Title Styling */
h1 {
    text-align: center;
    font-weight: 900;
    font-size: 3rem;
    background: linear-gradient(45deg, #ff6a00, #ee0979);
    -webkit-background-clip: text;
    color: transparent;
    letter-spacing: 1px;
}

/* Card styling – gorgeous glass effect */
.card {
    background: rgba(255, 255, 255, 0.55);
    padding: 30px;
    border-radius: 25px;
    box-shadow: 0px 8px 40px rgba(0, 0, 0, 0.25);
    border: 1px solid rgba(255,255,255,0.4);
    backdrop-filter: blur(10px);
    margin-bottom: 30px;
}

/* Buttons */
.stButton>button {
    background: linear-gradient(45deg, #6a11cb, #2575fc);
    color: white !important;
    font-weight: bold;
    padding: 15px 30px;
    border-radius: 12px;
    border: none;
    transition: 0.3s ease-in-out;
    font-size: 1.1rem;
    box-shadow: 0px 6px 20px rgba(0,0,0,0.2);
}

.stButton>button:hover {
    transform: scale(1.08);
    background: linear-gradient(45deg, #2575fc, #6a11cb);
}

/* Summary Output Box */
.output-box {
    background: rgba(255, 255, 255, 0.65);
    padding: 25px;
    border-radius: 18px;
    box-shadow: 0px 6px 25px rgba(0,0,0,0.1);
    border-left: 5px solid #ff6a00;
    font-size: 1.2rem;
}

/* File uploader styling */
.css-1b6q61n, .stFileUploader {
    background: rgba(255, 255, 255, 0.45);
    border-radius: 15px;
    padding: 15px;
    border: 1px solid rgba(255,255,255,0.3);
    backdrop-filter: blur(6px);
}

/* Selectbox design */
.stSelectbox, .stTextArea {
    background: rgba(255, 255, 255, 0.6) !important;
    border-radius: 12px !important;
}

/* Audio player drop shadow */
audio {
    filter: drop-shadow(0px 0px 10px #ff6a00);
}

</style>
""", unsafe_allow_html=True)

# ------------------ TITLE ------------------
st.markdown("<h1>🧠 IntelliSummary – AI Text Summarizer</h1>", unsafe_allow_html=True)
st.write("A beautifully designed AI-powered summarization tool with text, PDF, translation & voice output.")

# =====================================================================
#                          FUNCTIONS
# =====================================================================

def extract_pdf_text(pdf_file):
    """Extract text from PDF"""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except:
        return ""


def generate_summary(text, summary_type, language):

    if summary_type == "One-line Summary":
        style = "Summarize this text in ONE single line."
    elif summary_type == "Bullet Points Summary":
        style = "Summarize the text into 5–10 clear bullet points."
    elif summary_type == "200–500 Words Summary":
        style = "Summarize the text in 200–500 words."
    else:
        style = "Summarize the text clearly."

    prompt = f"""
    {style}
    Output language: {language}

    Text:
    {text}
    """

    response = model.generate_content(prompt)
    return response.text


# =====================================================================
#                         INPUT SECTION
# =====================================================================

st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📥 Upload Your Content")

uploaded_file = st.file_uploader("Upload PDF or Text File", type=["pdf", "txt"])
manual_text = st.text_area("Or paste your text here:", height=180)
st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
#                       SUMMARY OPTIONS
# =====================================================================

st.markdown("<div class='card'>", unsafe_allow_html=True)

summary_type = st.selectbox(
    "Choose Summary Style",
    ["One-line Summary", "Bullet Points Summary", "200–500 Words Summary"]
)

language = st.selectbox(
    "Choose Output Language",
    ["English", "Hindi", "Kannada", "Tamil", "Malayalam", "Telugu", "Arabic", "Spanish", "French"]
)

st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
#                      GENERATE SUMMARY
# =====================================================================

st.markdown("<div class='card'>", unsafe_allow_html=True)

if st.button("✨ Generate Summary"):
    final_text = ""

    if uploaded_file:
        if uploaded_file.name.endswith(".pdf"):
            final_text = extract_pdf_text(uploaded_file)
        else:
            final_text = uploaded_file.read().decode("utf-8")

    if not final_text.strip():
        final_text = manual_text

    if not final_text.strip():
        st.error("Please enter or upload text.")
    else:
        summary = generate_summary(final_text, summary_type, language)
        st.session_state["summary"] = summary
        st.session_state["language"] = language

        st.subheader("📘 Summary Output:")
        st.markdown(f"<div class='output-box'>{summary}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
#                     DOWNLOAD SUMMARY AS TEXT FILE
# =====================================================================

if "summary" in st.session_state:

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("⬇️ Download Summary")

    summary_text = st.session_state["summary"]

    st.download_button(
        label="📄 Download Summary (.txt)",
        data=summary_text,
        file_name="summary.txt",
        mime="text/plain"
    )

    st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
#                    TEXT TO SPEECH SECTION
# =====================================================================

if "summary" in st.session_state:

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🔊 Listen to Summary (TTS)")

    if st.checkbox("Enable Text-to-Speech"):

        summary = st.session_state["summary"]
        language = st.session_state["language"]

        lang_map = {
            "English": "en",
            "Hindi": "hi",
            "Kannada": "kn",
            "Tamil": "ta",
            "Malayalam": "ml",
            "Telugu": "te",
            "Arabic": "ar",
            "Spanish": "es",
            "French": "fr"
        }

        tts_lang = lang_map.get(language, "en")

        try:
            tts = gTTS(summary, lang=tts_lang)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                tts.save(fp.name)
                st.audio(fp.name, format="audio/mp3")
        except Exception as e:
            st.error(f"TTS Error: {e}")

    st.markdown("</div>", unsafe_allow_html=True)