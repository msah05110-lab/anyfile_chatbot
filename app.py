from flask import Flask, render_template, request, jsonify
import os
import requests
import pandas as pd
from pypdf import PdfReader
from docx import Document

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

document_text = ""

def extract_text(filepath):
    if filepath.endswith(".pdf"):
        reader = PdfReader(filepath)
        return "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
    elif filepath.endswith(".docx"):
        doc = Document(filepath)
        return "\n".join(p.text for p in doc.paragraphs)
    elif filepath.endswith(".xlsx"):
        df = pd.read_excel(filepath)
        return df.to_string()
    elif filepath.endswith(".csv"):
        df = pd.read_csv(filepath)
        return df.to_string()
    return ""

def ask_ollama(prompt, model):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    res = requests.post(url, json=payload)
    return res.json()["response"]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    global document_text
    file = request.files["file"]
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    document_text = extract_text(path)
    return jsonify({"message": "File uploaded successfully!"})

@app.route("/chat", methods=["POST"])
def chat():
    global document_text
    data = request.json
    query = data["query"]
    model = data["model"]

    context = document_text[:3000]  # 🚀 FAST MODE

    prompt = f"""
Answer using this document:

{context}

Question: {query}
Answer briefly.
"""
    response = ask_ollama(prompt, model)
    return jsonify({"response": response})

if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    app.run(debug=True)
