import streamlit as st
import re
import faiss
import pickle
import numpy as np
import requests
import pytesseract
from pdf2image import convert_from_path
import google.generativeai as genai
from pathlib import Path
import pandas as pd
import plotly.express as px


# === CONFIG ===
GEMINI_API_KEY = "AIzaSyBrMjzpXZFB6huu6U2W4DtVvFghd3DkOTU"
RAPID_API_KEY = "bad2f6b99amsh91c2a78b0d346efp147367jsne20b085ccd03"
RAPID_API_HOST = "gst-return-status.p.rapidapi.com"
FAISS_INDEX_PATH = "invoice_index.faiss"
DOC_MAP_PATH = "doc_map.pkl"

# === Gemini Setup ===
genai.configure(api_key=GEMINI_API_KEY)

# === Load FAISS & Doc Map ===
index = faiss.read_index(FAISS_INDEX_PATH)
with open(DOC_MAP_PATH, "rb") as f:
    doc_map = pickle.load(f)
all_ids = list(doc_map.keys())

# === Helpers ===
def extract_text_from_pdf(pdf_path):
    images = convert_from_path(pdf_path, first_page=1, last_page=1)
    return pytesseract.image_to_string(images[0])

def extract_gstin_with_gemini(text):
    model = genai.GenerativeModel("gemini-1.5-flash")
    res = model.generate_content(
        f"Extract only the 15-character GSTIN from this text. No explanation:\n{text}"
    )
    match = re.search(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b", res.text)
    return match.group(0) if match else None

def verify_gstin(gstin):
    url = f"https://gst-return-status.p.rapidapi.com/free/gstin/{gstin}"
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": RAPID_API_HOST,
        "x-rapidapi-key": RAPID_API_KEY
    }
    try:
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        return response.json() if response.status_code == 200 else {"error": response.text}
    except Exception as e:
        return {"error": str(e)}

def get_query_embedding(text):
    res = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return np.array(res["embedding"], dtype="float32").reshape(1, -1)

def ask_gemini(context, user_input):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"Use the following invoice content to answer:\n{context}\n\nQ: {user_input}"
    response = model.generate_content(prompt)
    return response.text


def show_tax_return_chart(returns):
    if not returns:
        st.info("No tax return data available to visualize.")
        return

    df = pd.DataFrame(returns)
    df["dof"] = pd.to_datetime(df["dof"], format="%d/%m/%Y", errors='coerce')
    df = df.sort_values(by="dof")
 
    fig = px.scatter(
        df,
        x="dof",
        y="rtntype",
        color="rtntype",
        hover_data=["taxp", "fy"],
        title="📅 GST Return Filing Timeline",
        labels={"dof": "Date of Filing", "rtntype": "Return Type"},
        height=400,
        color_discrete_map={
            "GSTR1": "#FF69B4",   # hot pink
            "GSTR3B": "#FF1493",  # deep pink
            "GSTR10": "#FF69B4"
        }
    )

    fig.update_layout(
    plot_bgcolor="#FFEBF3",
    paper_bgcolor="#FFEBF3",
    font=dict(
        color="#FF1493",  # deep pink for general text
        size=14
    ),
    legend=dict(
        title_font=dict(color="#FF1493"),
        font=dict(color="#FF1493")
    ),
    title_font=dict(
        color="#FF1493",
        size=20
    ),
    xaxis=dict(
        title="Date of Filing",
        titlefont=dict(color="#FF1493"),
        tickfont=dict(color="#FF1493")
    ),
    yaxis=dict(
        title="Return Type",
        titlefont=dict(color="#FF1493"),
        tickfont=dict(color="#FF1493")
    )
)

    fig.update_xaxes(showgrid=False, color="#FF1493")
    fig.update_yaxes(showgrid=True, gridcolor="#FFC1E3", color="#FF1493")

    st.plotly_chart(fig, use_container_width=True)



# === Streamlit UI Setup ===
st.set_page_config(page_title="💬 Soft Invoice Assistant", layout="wide")

# === CSS Styling ===
st.markdown("""
    <style>
        /* GLOBAL APP BACKGROUND */
        .stApp {
            background-color: #FFFDE7 !important;
        }
            
        /* FORCE black inside user bubble */
        .stChatMessage.user div div {
            color: #000000 !important;
        }
            
            
        /* CHAT BUBBLES */
        /* USER CHAT BUBBLE */
        .stChatMessage.user {
            background-color: #FFB2F4 !important;  /* your light pink background */
            color: #000000 !important;             /* pure black text */
        }
            
            
        .stChatMessage.assistant {
            background-color: #FFB6C1 !important;
            color: #FF1493 !important;  /* deeper pink for Gemini */
        }
        .stChatMessage div div {
            color: #FF1493 !important;
        }

        /* CHAT INPUT */
        .stTextInput input {
            background-color: #FFF0F5 !important;
            color: #FF69B4 !important;
        }

        /* TEXT IN HEADERS, LABELS, FILE NAMES, EVERYTHING ELSE */
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p, .stMarkdown span,
        .stMarkdown strong, .stMarkdown div, .stText, .stSubheader, .stHeading,
        label, .uploadedFileName, .stFileUploader, .stMarkdown code,
        .stTabs [role="tab"], .stAlert, .stSuccess, .stInfo, .stWarning, .stError,
        .css-10trblm, ul, li {
            color: #FF1493 !important;
        }

        /* UPLOADER BUTTON */
        .stFileUploader div {
            color: #FF1493 !important;
        }

        /* BULLET TEXT & INFO TEXT */
        .element-container ul li, .element-container {
            color: #FF1493 !important;
        }

    </style>
""", unsafe_allow_html=True)


# === Session Setup ===
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# === Tabs ===
tabs = st.tabs(["📬 GSTIN Verification", "💬 Invoice Chat Assistant"])

# === TAB 1: GSTIN Verification ===
with tabs[0]:
    st.header("📬 GSTIN Verification")
    uploaded_pdf = st.file_uploader("Upload an Invoice PDF", type="pdf")

    if uploaded_pdf:
        with open("temp.pdf", "wb") as f:
            f.write(uploaded_pdf.read())

        with st.spinner("Extracting GSTIN..."):
            text = extract_text_from_pdf("temp.pdf")
            gstin = extract_gstin_with_gemini(text)

            if gstin:
                st.success(f"✅ Extracted GSTIN: `{gstin}`")

                result = verify_gstin(gstin)
                if "error" not in result:
                    st.subheader("📊 GST Filing Info:")
                    data = result.get("data", {})
                    if data:
                        html = "<ul>"
                        for year, status in data.items():
                            if isinstance(status, dict):
                                filed = status.get("filed", "N/A")
                                month = status.get("month", "N/A")
                                return_type = status.get("return_type", "N/A")
                                html += f"<li><b>{year}</b>: Filed: {filed}, Month: {month}, Return Type: {return_type}</li>"
                            else:
                                html += f"<li><b>{year}</b>: {status}</li>"
                        html += "</ul>"
                        st.markdown(html, unsafe_allow_html=True)    

                        returns = result.get("data", {}).get("returns", [])

                        if returns:
                             st.subheader("📊 GST Return Filing Timeline")
                             show_tax_return_chart(returns)
                        else:
                            st.info("No return data available for visualization.")

                    else:
                        st.info("No GST filing data available.")
                else:
                    st.error("❌ GSTIN verification failed.")
            else:
                st.warning("⚠️ Could not extract a valid GSTIN from the document.")

# === TAB 2: Chat Assistant ===
with tabs[1]:
    st.header("💬 Smart Invoice Chat Assistant")

    # === Clear Chat Button ===
    col1, col2 = st.columns([9, 1])
    with col2:
        if st.button("🧼", help="Clear chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    user_input = st.chat_input("Ask me about your invoices...")

    if user_input:
        st.session_state.chat_history.append(("user", user_input))

        invoice_ids = re.findall(r"\b\d+\b", user_input)
        matched_ids = [id for id in invoice_ids if id in doc_map]

        if not matched_ids:
            query_vec = get_query_embedding(user_input)
            D, I = index.search(query_vec, k=2)
            matched_ids = [all_ids[i] for i in I[0]]

        context = "\n\n".join([f"--- INVOICE {id} ---\n{doc_map[id]}" for id in matched_ids])

        try:
            bot_response = ask_gemini(context, user_input)
        except Exception as e:
            bot_response = f"❌ Error from Gemini: {e}"

        st.session_state.chat_history.append(("assistant", bot_response))

    for sender, msg in st.session_state.chat_history:
        with st.chat_message(sender):
            st.markdown(msg)