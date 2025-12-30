📄 Invoice Data Extraction & Contextual Querying System

A production-oriented AI system that extracts structured data from invoice PDFs and enables intelligent, natural-language querying across multiple invoices using Large Language Models and vector search.

🔍 Overview

This project automates invoice understanding by combining OCR, Generative AI, and vector databases. It extracts key invoice information (including GSTINs), verifies tax details via APIs, and allows users to ask contextual questions across all invoices through an AI-powered chat interface.

🚀 Key Features

Automated Invoice Data Extraction
Extracts text from scanned and digital invoice PDFs using OCR pipelines.

GSTIN Detection & Verification
Identifies GSTINs from invoices and validates 3-year tax filing status via GST APIs.

LLM-Powered Contextual Querying
Enables users to ask natural-language questions across all invoices (e.g., “Which vendor has the highest tax amount?”).

Vector-Based Semantic Search
Stores invoice embeddings in a vector database for efficient and accurate retrieval.

End-to-End AI Pipeline
From document ingestion → embedding → retrieval → LLM-based answer generation.

🛠 Tech Stack

Programming: Python

OCR: EasyOCR / Tesseract

LLM: Gemini 1.5 Flash

Vector Database: ChromaDB

APIs: GST Verification API

Frameworks & Tools: Pandas, NumPy, Streamlit (UI), REST APIs

🧠 System Architecture

Invoice PDFs are processed using OCR to extract raw text

GSTINs are detected and verified via external APIs

Extracted text is embedded and stored in ChromaDB

User queries are semantically matched against invoice data

LLM generates accurate, context-aware responses

🎯 Use Cases

Invoice auditing and financial analysis

Vendor-wise tax and transaction insights

AI-assisted document querying for enterprises

Automated compliance verification

✨ Highlights

Handles multiple invoices simultaneously

No manual document searching

Scalable GenAI-based document intelligence system
