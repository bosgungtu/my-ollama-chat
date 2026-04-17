import streamlit as st
import ollama
from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

st.set_page_config(page_title="Ollama Hub", page_icon="🤖", layout="wide")

# --- SIDEBAR NAVIGASI ---
with st.sidebar:
    st.title("⚙️ Menu Utama")
    menu = st.radio("Pilih Menu:", ["💬 Chatbot Umum", "📄 Upload & Tanya PDF"])
    st.divider()
    st.info("Pastikan Ollama sudah berjalan di background.")


# --- FUNGSI PROSES PDF ---
def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text


# --- HALAMAN 1: CHATBOT UMUM ---
if menu == "💬 Chatbot Umum":
    st.title("💬 Chatbot Umum")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Tanya sesuatu..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""
            response = ollama.chat(model="llama3", messages=st.session_state.messages, stream=True)
            for chunk in response:
                full_response += chunk['message']['content']
                response_placeholder.markdown(full_response + "▌")
            response_placeholder.markdown(full_response)
        st.session_state.messages.append({"role": "assistant", "content": full_response})

# --- HALAMAN 2: UPLOAD & TANYA PDF ---
elif menu == "📄 Upload & Tanya PDF":
    st.title("📄 Analisis Dokumen PDF")

    # Form Upload
    with st.expander("⬆️ Upload Dokumen Anda", expanded=True):
        uploaded_files = st.file_uploader("Pilih file PDF", type="pdf", accept_multiple_files=True)
        if st.button("Proses Dokumen"):
            if uploaded_files:
                with st.spinner("Sedang membaca PDF..."):
                    raw_text = get_pdf_text(uploaded_files)
                    st.session_state.pdf_context = raw_text
                    st.success("Teks PDF berhasil disimpan ke memori!")
            else:
                st.warning("Silakan pilih file terlebih dahulu.")

    # Chat Berdasarkan PDF
    st.divider()
    if "pdf_context" in st.session_state:
        st.subheader("Tanyakan isi dokumen:")
        user_q = st.text_input("Contoh: Buatkan ringkasan dari PDF ini")

        if st.button("Kirim Pertanyaan"):
            if user_q:
                with st.chat_message("assistant"):
                    response_placeholder = st.empty()
                    full_response = ""

                    # Mengirim konteks PDF + Pertanyaan ke Ollama
                    prompt_lengkap = f"Konteks: {st.session_state.pdf_context}\n\nPertanyaan: {user_q}"

                    response = ollama.generate(model="llama3", prompt=prompt_lengkap, stream=True)

                    for chunk in response:
                        full_response += chunk['response']
                        response_placeholder.markdown(full_response + "▌")
                    response_placeholder.markdown(full_response)
            else:
                st.error("Masukkan pertanyaan Anda.")
    else:
        st.info("Belum ada dokumen yang diproses. Silakan upload PDF di atas.")