from hashlib import sha256
from importlib import import_module
from io import BytesIO
import os
from pathlib import Path

st = import_module("streamlit")
chromadb = import_module("chromadb")
genai = import_module("google.generativeai")
PdfReader = import_module("pypdf").PdfReader

CHROMA_PATH = Path("chroma_db")
COLLECTION_NAME = "corpus_forge"
EMBEDDING_MODEL = "models/gemini-embedding-001"

st.set_page_config(page_title="Corpus Forge", page_icon="📚", layout="wide")

# --- INITIALIZE SESSION STATE VARIABLES AT THE VERY TOP ---
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "request_count" not in st.session_state:
    st.session_state.request_count = 0
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0
# ----------------------------------------------------------

def get_gemini_api_key() -> str:
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("GEMINI_API_KEY", "")


def configure_gemini(api_key: str) -> bool:
    if not api_key:
        return False
    genai.configure(api_key=api_key)
    return True


def get_chroma_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    return client, client.get_or_create_collection(name=COLLECTION_NAME)


def read_uploaded_file_text(uploaded_file) -> str:
    if uploaded_file is None:
        return ""

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):
        reader = PdfReader(BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    return file_bytes.decode("utf-8", errors="ignore")


def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 150) -> list[str]:
    clean_text = text.strip()
    if not clean_text:
        return []

    chunks: list[str] = []
    start = 0
    text_length = len(clean_text)
    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= text_length:
            break
        start = max(end - overlap, start + 1)
    return chunks


def embed_text(content: str, task_type: str) -> list[float]:
    result = genai.embed_content(model=EMBEDDING_MODEL, content=content, task_type=task_type)
    if isinstance(result, dict):
        return result["embedding"]
    return result.embedding


def index_uploaded_files(uploaded_files, api_key: str) -> tuple[int, int]:
    configure_gemini(api_key)
    client, _ = get_chroma_collection()
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    _, collection = get_chroma_collection()

    ids: list[str] = []
    documents: list[str] = []
    embeddings: list[list[float]] = []
    metadatas: list[dict[str, str | int]] = []

    file_count = 0
    chunk_count = 0

    # Convert each upload into searchable chunks and embed them for retrieval.
    for uploaded_file in uploaded_files:
        text = read_uploaded_file_text(uploaded_file)
        chunks = chunk_text(text)
        if not chunks:
            continue

        file_count += 1
        for chunk_index, chunk in enumerate(chunks):
            chunk_id = sha256(f"{uploaded_file.name}:{chunk_index}:{chunk}".encode("utf-8")).hexdigest()
            ids.append(chunk_id)
            documents.append(chunk)
            embeddings.append(embed_text(chunk, "retrieval_document"))
            metadatas.append(
                {
                    "source": uploaded_file.name,
                    "chunk_index": chunk_index,
                }
            )
            chunk_count += 1

    if documents:
        collection.add(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

    return file_count, chunk_count


def retrieve_relevant_chunks(question: str, api_key: str, top_k: int = 4) -> list[dict[str, str]]:
    configure_gemini(api_key)
    _, collection = get_chroma_collection()
    if collection.count() == 0:
        return []

    query_embedding = embed_text(question, "retrieval_query")
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    matched_chunks: list[dict[str, str]] = []
    for document, metadata in zip(documents, metadatas):
        matched_chunks.append(
            {
                "text": document,
                "source": metadata.get("source", "Unknown"),
                "chunk_index": str(metadata.get("chunk_index", "")),
            }
        )
    return matched_chunks


def answer_with_gemini(question: str, context_chunks: list[dict[str, str]], api_key: str, output_format: str, creativity: float) -> tuple[str, int]:
    configure_gemini(api_key)

    valid_models = []
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            valid_models.append(m.name)

    if not valid_models:
        return "Error: Your API key does not have access to any text generation models.", 0

    actual_chat_model = valid_models[0]

    context_lines = []
    for chunk in context_chunks:
        context_lines.append(
            f"Source: {chunk['source']} (chunk {chunk['chunk_index']})\n{chunk['text']}"
        )

    context = "\n\n---\n\n".join(context_lines)

    rules = (
        "You are an expert document assistant. You must strictly follow these rules:\n"
        "1. Use ONLY the provided context to answer the user.\n"
        "2. If the answer cannot be found in the context, reply EXACTLY with: 'I cannot answer this based on the provided documents.' Do not guess.\n"
        f"3. The user requested this output format: {output_format}.\n"
    )

    if output_format == "Quiz":
        rules += "Format your response as a multiple-choice quiz. Provide 3 questions based on the text, followed by an answer key at the very bottom.\n"
    elif output_format == "Flashcards":
        rules += "Format your response as 3 study flashcards. Use 'Q:' for the concept and 'A:' for the definition.\n"

    prompt = (
        f"{rules}\n\n"
        "Respond to the user's request using ONLY the following context.\n\n"
        f"Context:\n{context}\n\nUser Request: {question}"
    )

    model = genai.GenerativeModel(actual_chat_model)
    response = model.generate_content(prompt, generation_config={"temperature": creativity})
    
    text_response = getattr(response, "text", "") or "I could not generate a response."
    
    # Extract token usage
    tokens_used = 0
    if hasattr(response, "usage_metadata"):
        tokens_used = response.usage_metadata.total_token_count
        
    return text_response, tokens_used


with st.sidebar:
    st.header("Upload Files")
    api_key = st.text_input("Gemini API key", value=get_gemini_api_key(), type="password")
    output_format = st.selectbox("Output Format", ["Chat", "Flashcards", "Quiz"])
    creativity = st.slider("Creativity", min_value=0.0, max_value=1.0, value=0.4, step=0.05)
    uploaded_files = st.file_uploader(
        "Choose one or more files",
        type=["txt", "md", "pdf", "py", "js"],
        accept_multiple_files=True,
    )
    store_clicked = st.button("Store uploaded files in ChromaDB", use_container_width=True)
    st.divider()
    st.subheader("Cost Observability")
    st.metric("Total Requests", st.session_state.request_count)
    st.metric("Total Tokens", st.session_state.total_tokens)


st.title("Welcome to Corpus Forge")
st.write("Upload documents, store them in ChromaDB, and ask questions in the chat below.")

# Index documents when the user explicitly requests it.
if store_clicked:
    if not api_key:
        st.sidebar.error("Add your Gemini API key first.")
    elif not uploaded_files:
        st.sidebar.error("Upload at least one file before storing them.")
    else:
        try:
            file_count, chunk_count = index_uploaded_files(uploaded_files, api_key)
            st.sidebar.success(f"Stored {chunk_count} chunk(s) from {file_count} file(s) in ChromaDB.")
        except Exception as error:
            st.sidebar.error(f"Failed to store documents: {error}")


if uploaded_files:
    st.info(f"{len(uploaded_files)} file(s) selected.")


for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


question = st.chat_input("Ask a question about the uploaded documents")
if question:
    st.session_state.chat_messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    if not api_key:
        assistant_text = "Please add your Gemini API key in the sidebar first."
    else:
        try:
            context_chunks = retrieve_relevant_chunks(question, api_key)
            if not context_chunks:
                assistant_text = "I could not find any indexed document text yet. Store some uploaded files in ChromaDB first."
            else:
                # Catch both the text and the tokens
                assistant_text, tokens = answer_with_gemini(question, context_chunks, api_key, output_format, creativity)
                
                # Add to session state
                st.session_state.request_count += 1
                st.session_state.total_tokens += tokens
                
        except Exception as error:
            assistant_text = f"I could not answer that request: {error}"

    st.session_state.chat_messages.append({"role": "assistant", "content": assistant_text})
    with st.chat_message("assistant"):
        st.markdown(assistant_text)