import streamlit as st
from transformers import pipeline
import docx
from deep_translator import GoogleTranslator

# Set page configuration
st.set_page_config(
    page_title="Text Summarizer & Translator",
    page_icon="📝",
    layout="wide"
)

# Function to read text from uploaded file
def read_file(uploaded_file):
    if uploaded_file.name.endswith('.docx'):
        doc = docx.Document(uploaded_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    else:
        text = uploaded_file.getvalue().decode("utf-8")
    return text

# Load summarization pipeline
@st.cache_resource
def load_summarizer():
    return pipeline("summarization", model="google/flan-t5-large")  # Or "t5-base" if needed

# Function to generate and format summary with headings and clean points
def generate_comprehensive_summary(text, max_length=200):
    summarizer = load_summarizer()
    prompt = f"Provide a comprehensive summary of the following text, covering all key points about the history, applications, challenges, and future of the topic: {text}"
    
    if len(text.split()) > 500:
        words = text.split()
        chunks = [" ".join(words[i:i+500]) for i in range(0, len(words), 500)]
        all_summaries = []
        for chunk in chunks:
            chunk_summary = summarizer(
                f"summarize: {chunk}", 
                max_length=100, 
                min_length=30, 
                do_sample=False
            )[0]["summary_text"]
            all_summaries.append(chunk_summary)
        combined = " ".join(all_summaries)
        final_summary = summarizer(
            f"summarize comprehensively: {combined}", 
            max_length=max_length, 
            min_length=100, 
            do_sample=False
        )[0]["summary_text"]
    else:
        final_summary = summarizer(
            prompt, 
            max_length=max_length, 
            min_length=100, 
            do_sample=False
        )[0]["summary_text"]
    
    final_summary = final_summary.replace(" .", ".").replace(" ,", ",").strip()
    sentences = [s.strip() for s in final_summary.split(".") if s.strip()]
    categorized_points = {
        "Overview": [],
        "Applications": [],
        "Challenges": [],
        "Ethical Concerns": [],
        "Future": []
    }
    
    for sentence in sentences:
        sentence = sentence[0].upper() + sentence[1:] + "."
        if "emerged" in sentence.lower() or "transformative" in sentence.lower():
            categorized_points["Overview"].append(f"- {sentence}")
        elif "application" in sentence.lower() or "used in" in sentence.lower():
            categorized_points["Applications"].append(f"- {sentence}")
        elif "challenge" in sentence.lower() or "black box" in sentence.lower() or "accountability" in sentence.lower():
            categorized_points["Challenges"].append(f"- {sentence}")
        elif "ethical" in sentence.lower() or "privacy" in sentence.lower():
            categorized_points["Ethical Concerns"].append(f"- {sentence}")
        elif "future" in sentence.lower() or "research" in sentence.lower():
            categorized_points["Future"].append(f"- {sentence}")
        else:
            categorized_points["Overview"].append(f"- {sentence}")
    
    formatted_summary = []
    for heading, points in categorized_points.items():
        if points:
            formatted_summary.append(f"**{heading}**")
            formatted_summary.extend(points)
            formatted_summary.append("")
    
    return "\n".join(formatted_summary).strip()

# Function to translate text while preserving structure
def translate_text(text, target_language):
    translator = GoogleTranslator(source='auto', target=target_language)
    lines = text.split("\n")
    translated_lines = []
    for line in lines:
        if line.startswith("**") and line.endswith("**"):
            translated_lines.append(line)
        elif line.startswith("- "):
            translated = translator.translate(line[2:])
            translated_lines.append(f"- {translated}")
        else:
            translated_lines.append(line)
    return "\n".join(translated_lines)

# Language options (Telugu added)
language_options = {
    'English': 'en',
    'Spanish': 'es',
    'French': 'fr',
    'German': 'de',
    'Italian': 'it',
    'Portuguese': 'pt',
    'Russian': 'ru',
    'Japanese': 'ja',
    'Chinese (Simplified)': 'zh-CN',
    'Arabic': 'ar',
    'Hindi': 'hi',
    'Korean': 'ko',
    'Telugu': 'te'  # Added Telugu with language code 'te'
}

# App title and description
st.title("📝 Comprehensive Text Summarizer & Translator")
st.markdown("""
Upload a file or paste text to get a comprehensive summary in bullet points with clear headings.  
Then translate the summary into your preferred language, including Telugu!
""")

# Initialize session state
if 'summary' not in st.session_state:
    st.session_state.summary = ""
if 'original_text' not in st.session_state:
    st.session_state.original_text = ""

# Main content area - Input section
st.header("📤 Input Text")
input_tab1, input_tab2 = st.tabs(["Paste Text", "Upload File"])

with input_tab1:
    input_text = st.text_area("Paste your text here:", height=250)
    if st.button("Use this text", key="use_pasted_text"):
        if input_text.strip():
            st.session_state.original_text = input_text
            st.success("Text loaded successfully!")
        else:
            st.error("Please enter some text first.")

with input_tab2:
    uploaded_file = st.file_uploader("Choose a text file or Word document", type=['txt', 'docx'])
    if uploaded_file is not None:
        if st.button("Use this file", key="use_uploaded_file"):
            try:
                st.session_state.original_text = read_file(uploaded_file)
                st.success(f"File '{uploaded_file.name}' loaded successfully!")
            except Exception as e:
                st.error(f"Error reading file: {e}")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Summary Settings")
    max_summary_length = st.slider("Max summary length", 
                                  min_value=150, max_value=350, value=200,
                                  help="Maximum length of the summary in words")

# Process and summarize button
if st.session_state.original_text:
    with st.expander("Show original text", expanded=False):
        st.text_area("", st.session_state.original_text, height=200, disabled=True)
    
    if st.button("Generate Comprehensive Summary", type="primary"):
        with st.spinner("Creating comprehensive summary..."):
            try:
                summary = generate_comprehensive_summary(st.session_state.original_text, max_length=max_summary_length)
                st.session_state.summary = summary
                st.success("Summary generated!")
            except Exception as e:
                st.error(f"Error during summarization: {e}")
                st.info("Try with a shorter text or adjust the maximum summary length.")

# Results section - Summary and Translation
if st.session_state.summary:
    st.header("Summary")
    st.markdown("**Summary Result:**")
    st.markdown(st.session_state.summary)
    
    st.header("Translation")
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_language = st.selectbox(
            "Select language for translation:",
            options=list(language_options.keys())
        )
    with col2:
        translate_button = st.button("Translate")
    
    if translate_button:
        with st.spinner(f"Translating to {selected_language}..."):
            try:
                translated_text = translate_text(
                    st.session_state.summary, 
                    language_options[selected_language]
                )
                st.markdown(f"**Translated Summary ({selected_language}):**")
                st.markdown(translated_text)
            except Exception as e:
                st.error(f"Translation error: {e}")

# Footer
st.markdown("---")
st.markdown("Built with Streamlit, Hugging Face Transformers, and Deep Translator")