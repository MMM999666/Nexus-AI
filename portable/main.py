import os
import json
import shutil
import datetime
import gradio as gr
import ollama
from pypdf import PdfReader
from docx import Document
import openpyxl
from fpdf import FPDF
from model_selector import choose_optimal_model

MODEL = choose_optimal_model()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "documente")
OUT_DIR = os.path.join(BASE_DIR, "rezultate")
os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in (".txt", ".md", ".py"):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        if ext == ".pdf":
            reader = PdfReader(path)
            return "\n".join([p.extract_text() or "" for p in reader.pages[:10]])
        if ext == ".docx":
            doc = Document(path)
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        if ext == ".xlsx":
            wb = openpyxl.load_workbook(path, data_only=True)
            lines = []
            for sheet in list(wb.sheetnames)[:2]:
                for row in list(wb[sheet].iter_rows(values_only=True))[:40]:
                    vals = [str(c) for c in row if c is not None]
                    if vals:
                        lines.append(" | ".join(vals))
            return "\n".join(lines)
    except Exception as e:
        return f"[Error reading: {e}]"
    return ""

def search_docs(query):
    words = [w.lower() for w in query.split() if len(w) > 3]
    contexts = []
    for name in os.listdir(DOCS_DIR):
        path = os.path.join(DOCS_DIR, name)
        if os.path.isdir(path):
            continue
        text = extract_text(path)
        if text and any(w in text.lower() for w in words):
            contexts.append(f"=== {name} ===\n{text[:3000]}")
    return "\n\n".join(contexts[:2]) if contexts else ""

def run_assistant(question):
    context = search_docs(question)
    system = "You are a portable local AI assistant. Answer based on the documents on the stick. Do not access files outside the document folder."
    user_msg = f"Documents:\n{context}\n\nQuestion: {question}" if context else question
    resp = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_msg}
        ]
    )
    return resp["message"]["content"]

def save_word(text):
    if not text:
        return None
    name = f"report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    path = os.path.join(OUT_DIR, name)
    doc = Document()
    doc.add_heading("Portable AI Report", 1)
    for line in text.split("\n"):
        doc.add_paragraph(line)
    doc.save(path)
    return path

def save_pdf(text):
    if not text:
        return None
    name = f"report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = os.path.join(OUT_DIR, name)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, text)
    pdf.output(path)
    return path

def upload_files(files):
    if not files:
        return "No files"
    saved = []
    for f in files:
        dest = os.path.join(DOCS_DIR, os.path.basename(f.name))
        shutil.copy(f.name, dest)
        saved.append(os.path.basename(f.name))
    return f"Saved: {', '.join(saved)}"

def chat(message, history):
    answer = run_assistant(message)
    history.append((message, answer))
    return "", history, answer

with gr.Blocks(title="Nexus Portable") as demo:
    gr.Markdown(f"## Nexus-AI Portable | Model: `{MODEL}`")
    with gr.Row():
        with gr.Column(scale=1):
            upload = gr.File(file_count="multiple", label="Upload documents")
            status = gr.Textbox(label="Upload status")
            upload.upload(upload_files, upload, status)
            last = gr.State("")
            gr.Button("Save as Word").click(save_word, last, gr.File())
            gr.Button("Save as PDF").click(save_pdf, last, gr.File())
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(height=500)
            msg = gr.Textbox(label="Message")
            msg.submit(chat, [msg, chatbot], [msg, chatbot, last])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", inbrowser=True)
