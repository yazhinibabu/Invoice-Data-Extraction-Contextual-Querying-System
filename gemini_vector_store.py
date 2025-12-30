import os
import pickle
from pathlib import Path
import numpy as np
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import faiss
import google.generativeai as genai

# === CONFIGURATION ===
GEMINI_API_KEY = "AIzaSyBrMjzpXZFB6huu6U2W4DtVvFghd3DkOTU"
PDF_FOLDER = "invoices"
FAISS_INDEX_PATH = "invoice_index.faiss"
DOC_MAP_PATH = "doc_map.pkl"
EMBEDDING_DIM = 768

# === Gemini Setup ===
genai.configure(api_key=GEMINI_API_KEY)

# === FAISS Setup ===
index = faiss.IndexFlatL2(EMBEDDING_DIM)
doc_map = {}

# === OCR Function ===
def extract_text_from_pdf(pdf_path):
    images = convert_from_path(str(pdf_path), first_page=1, last_page=1)
    text = pytesseract.image_to_string(images[0])
    return text.strip()

# === Gemini Embedding ===
def get_gemini_embedding(text):
    response = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_document"
    )
    return np.array(response["embedding"], dtype="float32")

# === Process PDFs ===
pdf_dir = Path(PDF_FOLDER)
if not pdf_dir.exists():
    print(f"❌ Folder '{PDF_FOLDER}' does not exist.")
    exit()

invoice_files = list(pdf_dir.glob("*.pdf"))
if not invoice_files:
    print("⚠️ No PDF files found.")
    exit()

for file in invoice_files:
    try:
        print(f"\n📄 Processing: {file.name}")
        invoice_id = file.stem

        # OCR
        text = extract_text_from_pdf(file)
        print(f"📝 OCR Sample:\n{text[:200]}...")

        # Embed
        embedding = get_gemini_embedding(text)
        print(f"✅ Got embedding of shape: {embedding.shape}")

        # Add to FAISS
        index.add(embedding.reshape(1, -1))
        doc_map[invoice_id] = text
        print(f"✨ Added '{invoice_id}' to FAISS.")

    except Exception as e:
        print(f"❌ Error with {file.name}: {e}")

# === Save index and map ===
faiss.write_index(index, FAISS_INDEX_PATH)
with open(DOC_MAP_PATH, "wb") as f:
    pickle.dump(doc_map, f)

print("\n✅ All invoices processed and stored in FAISS!")
