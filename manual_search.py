
import streamlit as st
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from groq import Groq


@st.cache_resource
def load_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def show():

    st.header("📚 AI Equipment Manual Search")

    uploaded_files = st.file_uploader(
        "Upload manufacturer PDF manuals",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        chunks = []

        for file in uploaded_files:
            reader = PdfReader(file)

            for page_num, page in enumerate(reader.pages, start=1):

                text = page.extract_text() or ""

                if not text.strip():
                    continue

                chunk_size = 1800
                overlap = 250
                step = chunk_size - overlap

                for start in range(0, len(text), step):

                    part = text[start:start + chunk_size]

                    if part.strip():
                        chunks.append({
                            "text": part,
                            "source": file.name,
                            "page": page_num
                        })

        if not chunks:
            st.warning("No readable text found in these PDFs.")
            return

        st.success(f"Extracted {len(chunks)} text sections.")

        with st.spinner("Preparing searchable manuals..."):

            model = load_embedding_model()

            embeddings = model.encode(
                [c["text"] for c in chunks],
                normalize_embeddings=True
            ).astype("float32")

            index = faiss.IndexFlatIP(
                embeddings.shape[1]
            )

            index.add(embeddings)

        st.success("Manuals indexed successfully!")

        question = st.text_input(
            "Ask an equipment maintenance question"
        )

        if st.button("Search Manual") and question:

            query_embedding = model.encode(
                [question],
                normalize_embeddings=True
            ).astype("float32")

            scores, indices = index.search(
                query_embedding,
                min(4, len(chunks))
            )

            retrieved = [
                chunks[i]
                for i in indices[0]
                if i >= 0
            ]

            context = "\n\n".join(
                f"Source: {c['source']}, Page: {c['page']}\n"
                f"{c['text']}"
                for c in retrieved
            )

            try:

                client = Groq(
                    api_key=st.secrets["GROQ_API_KEY"]
                )

                response = client.chat.completions.create(
                    model=st.secrets["GROQ_MODEL"],
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a careful biomedical "
                                "engineering documentation assistant. "
                                "Answer using only the provided "
                                "manufacturer manual excerpts. "
                                "Do not invent specifications or "
                                "maintenance procedures. State clearly "
                                "when information is unavailable."
                            )
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Question: {question}\n\n"
                                f"Manual excerpts:\n{context}"
                            )
                        }
                    ],
                    temperature=0.1
                )

                st.subheader("AI Answer")

                st.write(
                    response.choices[0].message.content
                )

                st.subheader("Source References")

                for c in retrieved:
                    st.write(
                        f"📄 {c['source']} — Page {c['page']}"
                    )

            except Exception as e:
                st.error(f"AI response error: {e}")

    else:
        st.info("Upload a PDF equipment manual to begin.")
