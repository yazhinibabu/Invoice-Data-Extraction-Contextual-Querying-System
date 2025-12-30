import chromadb
from chromadb.config import Settings
import google.generativeai as genai
import re

#CONFIG
GEMINI_API_KEY = "AIzaSyBrMjzpXZFB6huu6U2W4DtVvFghd3DkOTU" 
genai.configure(api_key=GEMINI_API_KEY)

# Chroma Setup
chroma_client = chromadb.PersistentClient(path="chroma_db")
collection = chroma_client.get_or_create_collection(name="invoices")

# Extract All Invoice IDs from Question
def extract_doc_ids_from_question(question):
    return re.findall(r'\b\d+\b', question)

# CLI Loop
while True:
    query = input("\nAsk a question (or 'exit' to quit): ")
    if query.lower() == "exit":
        break

    doc_ids = extract_doc_ids_from_question(query)
    if not doc_ids:
        print("Could not extract any document numbers from query.")
        continue

    print(f" Searching for documents: {doc_ids}")

    all_docs_text = []
    for doc_id in doc_ids:
        try:
            result = collection.get(ids=[doc_id])
            doc_text = result['documents'][0] if result['documents'] else None
            if doc_text:
                all_docs_text.append(f"--- INVOICE {doc_id} ---\n{doc_text}")
            else:
                print(f"No document text found for invoice {doc_id}")
        except Exception as e:
            print(f"Could not retrieve document {doc_id}: {e}")

    if not all_docs_text:
        print("No documents found in the vector DB.")
        continue

    combined_text = "\n\n".join(all_docs_text)

    # Ask Gemini
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
You are an intelligent assistant reviewing one or more invoices.

Below are the invoice contents:

{combined_text}

Now answer the following question clearly and concisely:
{query}
"""
    try:
        response = model.generate_content(prompt)
        print(f"\nAnswer:\n{response.text}")
    except Exception as e:
        print(f" API call failed: {e}")