import os
import pytesseract
import csv
import google.generativeai as genai
import re
from pdf2image import convert_from_path

# CONFIGURATION
GEMINI_API_KEY = "AIzaSyBrMjzpXZFB6huu6U2W4DtVvFghd3DkOTU"  
PDF_FOLDER = "invoices"  
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe" 

# SETUP
# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

# Configure Gemini with API key
genai.configure(api_key=GEMINI_API_KEY)

# Load Gemini 1.5 Flash model
model = genai.GenerativeModel("models/gemini-1.5-flash")

# GSTIN Regex Pattern
GSTIN_REGEX = r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}Z[A-Z\d]{1}\b"

# FUNCTION TO OCR PDF TO TEXT
def pdf_to_text(path):
    images = convert_from_path(path)
    text = ""
    for img in images:
        text += pytesseract.image_to_string(img)
    return text

# FUNCTION TO EXTRACT GSTIN USING GEMINI FLASH
def extract_gstin_from_text(text):
    prompt = f"""Extract all valid Indian GSTIN numbers from the invoice text below.
Return only a Python list of GSTINs, without any explanation or extra text.

{text}
"""
    response = model.generate_content(prompt)
    return response.text.strip()

# FUNCTION TO VALIDATE GSTINs
def validate_gstins(gstin_string):
    # Extract possible GSTINs from Gemini output using regex
    gstins = re.findall(GSTIN_REGEX, gstin_string)
    return gstins

# MAIN PROCESSING LOOP
def main():
    if not os.path.exists(PDF_FOLDER):
        print(f"Folder '{PDF_FOLDER}' does not exist. Please create it and add PDF files.")
        return

    gstin_results = {}
    for file in os.listdir(PDF_FOLDER):
        if file.endswith(".pdf"):
            filepath = os.path.join(PDF_FOLDER, file)
            print(f"Processing: {file}")
            try:
                text = pdf_to_text(filepath)
                gstin_raw = extract_gstin_from_text(text)
                valid_gstins = list(set(validate_gstins(gstin_raw)))    
                gstin_results[file] = valid_gstins if valid_gstins else "No valid GSTINs found"

            except Exception as e:
                gstin_results[file] = f"Error: {e}"
    # Flatten all GSTINs into one list
    all_gstins = []
    for gstins in gstin_results.values():
        if isinstance(gstins, list):
            all_gstins.extend(gstins)

    # Deduplicate across all invoices
    unique_gstins = sorted(set(all_gstins))

    # Save to a separate file
    with open("unique_gstins.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["GSTIN"])
        for gstin in unique_gstins:
            writer.writerow([gstin])

    print("unique_gstins.csv created with deduplicated GSTINs.")


    # Save results to CSV
    with open("gstin_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Invoice", "GSTINs"])
        for file, gstins in gstin_results.items():
            writer.writerow([file, ", ".join(gstins) if isinstance(gstins, list) else gstins])

    print(" Extraction complete. Results saved to gstin_results.csv.")

if __name__ == "__main__":
    main()
