
import streamlit as st
import manual_search
from groq import Groq
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from groq import Groq

st.header("📚 AI Equipment Manual Search")

@st.cache_resource
def load_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

@st.cache_resource
def get_groq_client():
    return Groq(api_key=st.secrets["GROQ_API_KEY"])

uploaded_files = st.file_uploader(
    "Upload manufacturer PDF manuals",
    type=["pdf"],
    accept_multiple_files=True
)

def extract_pages(files):
    chunks = []

    for file in files:
        reader = PdfReader(file)

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                chunks.append({
                    "text": text,
                    "source": file.name,
                    "page": page_num
                })

    return chunks

def split_chunks(pages, chunk_size=1800, overlap=250):
    chunks = []

    for page in pages:
        text = page["text"]

        for start in range(0, len(text), chunk_size - overlap):
            part = text[start:start + chunk_size]

            if part.strip():
                chunks.append({
                    "text": part,
                    "source": page["source"],
                    "page": page["page"]
                })

    return chunks

if uploaded_files:
    pages = extract_pages(uploaded_files)
    chunks = split_chunks(pages)

    st.success(f"Extracted {len(pages)} pages.")

    if chunks:
        with st.spinner("Preparing searchable manuals..."):
            model = load_embedding_model()

            embeddings = model.encode(
                [c["text"] for c in chunks],
                normalize_embeddings=True
            ).astype("float32")

            index = faiss.IndexFlatIP(embeddings.shape[1])
            index.add(embeddings)

        st.success(f"Indexed {len(chunks)} text sections.")

        question = st.text_input(
            "Ask a question about your equipment manual"
        )

        if st.button("Search Manual") and question:

            query_embedding = model.encode(
                [question],
                normalize_embeddings=True
            ).astype("float32")

            scores, indices = index.search(
                query_embedding, min(4, len(chunks))
            )

            retrieved = [
                chunks[i] for i in indices[0] if i >= 0
            ]

            context = "\n\n".join(
                f"Source: {c['source']}, Page: {c['page']}\n"
                f"{c['text']}"
                for c in retrieved
            )

            prompt = f"""
Answer the engineer's question using ONLY the
provided manufacturer manual excerpts.

If the answer is not available, say so clearly.
Do not invent technical specifications or procedures.

QUESTION:
{question}

MANUAL EXCERPTS:
{context}
"""

            client = get_groq_client()

            with st.spinner("Analysing manual..."):
                response = client.chat.completions.create(
                    model=st.secrets["GROQ_MODEL"],
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a careful biomedical engineering documentation assistant."
                        },
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1
                )

            st.subheader("AI Answer")
            st.write(response.choices[0].message.content)

            st.subheader("Retrieved References")

            for c in retrieved:
                st.write(
                    f"📄 {c['source']} — Page {c['page']}"
                )
                st.caption(c["text"][:350] + "...")

else:
    st.info("Upload one or more PDF equipment manuals to begin.")
