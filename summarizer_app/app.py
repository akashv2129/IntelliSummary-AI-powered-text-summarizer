import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from pypdf import PdfReader
from gtts import gTTS
import tempfile
import os
from dotenv import load_dotenv

# ------------------ Load API Key ------------------
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    st.error("GOOGLE_API_KEY not found.")
    st.stop()

# ------------------ Initialize Gemini via LangChain ------------------
model = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.3,
    google_api_key=API_KEY
)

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
h1 {
    text-align: center;
    font-weight: 900;
    font-size: 3rem;
    background: linear-gradient(45deg, #ff6a00, #ee0979);
    -webkit-background-clip: text;
    color: transparent;
}
.card {
    background: rgba(255, 255, 255, 0.55);
    padding: 30px;
    border-radius: 25px;
    box-shadow: 0px 8px 40px rgba(0, 0, 0, 0.25);
    margin-bottom: 30px;
}
.stButton>button {
    background: linear-gradient(45deg, #6a11cb, #2575fc);
    color: white;
    font-weight: bold;
    padding: 15px 30px;
    border-radius: 12px;
}
.output-box {
    background: rgba(255, 255, 255, 0.65);
    padding: 25px;
    border-radius: 18px;
    border-left: 5px solid #ff6a00;
    font-size: 1.2rem;
}
</style>
""", unsafe_allow_html=True)

# ------------------ TITLE ------------------
st.markdown("<h1>🧠 IntelliSummary – AI Text Summarizer</h1>", unsafe_allow_html=True)
st.write("AI-powered text & PDF summarization with translation and voice output.")

# =====================================================================
# FUNCTIONS
# =====================================================================

def extract_pdf_text(pdf_file):
    try:
        reader = PdfReader(pdf_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except:
        return ""

def generate_summary(text, summary_type, language):

    if summary_type == "One-line Summary":
        style = "Summarize this text in ONE concise line."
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

    response = model.invoke(prompt)
    return response.content

# =====================================================================
# INPUT SECTION
# =====================================================================

st.markdown("<div class='card'>", unsafe_allow_html=True)
uploaded_file = st.file_uploader("Upload PDF or Text File", type=["pdf", "txt"])
manual_text = st.text_area("Or paste your text here:", height=180)
st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
# OPTIONS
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
# GENERATE SUMMARY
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

        st.subheader("📘 Summary Output")
        st.markdown(f"<div class='output-box'>{summary}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
# DOWNLOAD
# =====================================================================

if "summary" in st.session_state:
    st.download_button(
        "📄 Download Summary (.txt)",
        st.session_state["summary"],
        "summary.txt",
        "text/plain"
    )

# =====================================================================
# TEXT TO SPEECH
# =====================================================================

if "summary" in st.session_state:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    if st.checkbox("🔊 Enable Text-to-Speech"):
        lang_map = {
            "English": "en", "Hindi": "hi", "Kannada": "kn",
            "Tamil": "ta", "Malayalam": "ml", "Telugu": "te",
            "Arabic": "ar", "Spanish": "es", "French": "fr"
        }
        tts = gTTS(st.session_state["summary"], lang=lang_map.get(st.session_state["language"], "en"))
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            st.audio(fp.name)
    st.markdown("</div>", unsafe_allow_html=True)
