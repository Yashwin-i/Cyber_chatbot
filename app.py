import streamlit as st
import requests
from bs4 import BeautifulSoup
import chromadb
from chromadb.utils import embedding_functions
import ollama
import time
import os
import json

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
COLLECTION_NAME = "cybersec_kb"
DB_PATH         = "./chroma_db"
OLLAMA_MODEL    = "mistral"

# Free cybersecurity knowledge sources (lightweight text pages)
SOURCES = [

# Mobile Security
"https://book.hacktricks.xyz/mobile-pentesting/android-app-pentesting",
"https://book.hacktricks.xyz/mobile-pentesting/ios-pentesting",
"https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Methodology%20and%20Resources/Android%20Application%20Pentest.md",

# Network attacks
"https://book.hacktricks.xyz/generic-methodologies-and-resources/pentesting-network",
"https://book.hacktricks.xyz/generic-methodologies-and-resources/pentesting-wifi",

# Reverse Engineering
"https://book.hacktricks.xyz/reversing-and-exploiting/reversing-tools-basic-methods",

# CTF focused
"https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Methodology%20and%20Resources/Reverse%20Shell%20Cheatsheet.md",
"https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Methodology%20and%20Resources/Metasploit%20-%20Cheatsheet.md",
    # HackTricks key pages
    "https://book.hacktricks.xyz/generic-methodologies-and-resources/pentesting-methodology",
    "https://book.hacktricks.xyz/network-services-pentesting/pentesting-web",
    "https://book.hacktricks.xyz/network-services-pentesting/pentesting-ssh",
    "https://book.hacktricks.xyz/network-services-pentesting/pentesting-ftp",
    "https://book.hacktricks.xyz/network-services-pentesting/pentesting-smb",
    "https://book.hacktricks.xyz/windows-hardening/windows-local-privilege-escalation",
    "https://book.hacktricks.xyz/linux-hardening/privilege-escalation",
    "https://book.hacktricks.xyz/pentesting-web/sql-injection",
    "https://book.hacktricks.xyz/pentesting-web/xss-cross-site-scripting",
    "https://book.hacktricks.xyz/pentesting-web/file-inclusion",
    "https://book.hacktricks.xyz/pentesting-web/command-injection",
    "https://book.hacktricks.xyz/pentesting-web/ssrf-server-side-request-forgery",
    # OWASP
    "https://owasp.org/www-project-top-ten/",
    "https://owasp.org/www-community/attacks/SQL_Injection",
    "https://owasp.org/www-community/attacks/xss/",
    # PayloadsAllTheThings (raw github markdown)
    "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/SQL%20Injection/README.md",
    "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/XSS%20Injection/README.md",
    "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Command%20Injection/README.md",
    "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Directory%20Traversal/README.md",
    "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/File%20Inclusion/README.md",
]

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def chunk_text(text, size=800, overlap=100):
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        start += size - overlap
    return chunks

def fetch_page(url):
    """Fetch and clean a web page."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (educational security research bot)"}
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()
        if url.endswith(".md"):           # raw markdown
            return r.text[:40000]
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)[:40000]
    except Exception as e:
        return None

def get_chroma_collection():
    """Get or create the ChromaDB collection."""
    client = chromadb.PersistentClient(path=DB_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )

def is_db_populated():
    """Check if knowledge base already has data."""
    try:
        col = get_chroma_collection()
        return col.count() > 0
    except:
        return False

def build_knowledge_base(progress_bar, status_text):
    """Scrape sources and store in ChromaDB."""
    col = get_chroma_collection()
    total = len(SOURCES)
    doc_id = 0

    for i, url in enumerate(SOURCES):
        status_text.text(f"📥 Fetching: {url.split('/')[-1]}...")
        progress_bar.progress((i + 1) / total)

        text = fetch_page(url)
        if not text or len(text) < 200:
            continue

        chunks = chunk_text(text)
        for chunk in chunks:
            if len(chunk.strip()) < 100:
                continue
            col.add(
                documents=[chunk],
                metadatas=[{"source": url}],
                ids=[f"doc_{doc_id}"]
            )
            doc_id += 1
        time.sleep(0.3)   # be polite to servers

    return doc_id

def query_knowledge_base(question, n_results=5):
    """Find relevant chunks from ChromaDB."""
    col = get_chroma_collection()
    if col.count() == 0:
        return []
    results = col.query(query_texts=[question], n_results=n_results)
    return results["documents"][0] if results["documents"] else []

def ask_mistral(question, context_chunks):
    """Send question + context to Mistral via Ollama."""
    context = "\n\n---\n\n".join(context_chunks)

    system_prompt = """You are a cybersecurity expert assistant trained on pentesting methodology, 
offensive and defensive security techniques, CTF challenges, vulnerability analysis, and ethical hacking.
Use the provided knowledge base context to answer questions accurately.
Be direct, technical, and detailed. Format code blocks with proper markdown.
If the context doesn't cover the question, use your general cybersecurity knowledge."""

    user_prompt = f"""Context from knowledge base:
{context}

Question: {question}

Answer:"""

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt}
        ],
        stream=True
    )
    return response

# ─────────────────────────────────────────────
#  STREAMLIT UI
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="CyberSec AI",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ CyberSec AI Assistant")
st.caption("Powered by Mistral + HackTricks + PayloadsAllTheThings · Runs 100% locally")

# ── Sidebar ──────────────────────────────────
with st.sidebar:
    st.header("⚙️ Knowledge Base")

    db_ready = is_db_populated()
    if db_ready:
        col = get_chroma_collection()
        st.success(f"✅ Ready — {col.count()} chunks loaded")
    else:
        st.warning("⚠️ Knowledge base is empty")

    if st.button("🔄 Build / Rebuild Knowledge Base", use_container_width=True):
        with st.spinner("Building knowledge base..."):
            pb = st.progress(0)
            st_txt = st.empty()
            count = build_knowledge_base(pb, st_txt)
            st_txt.text(f"✅ Done! Stored {count} chunks.")
            st.rerun()

    st.divider()
    st.markdown("""
**📚 Sources loaded:**
- HackTricks (pentesting methodology)
- OWASP Top 10 & attack guides
- PayloadsAllTheThings (SQLi, XSS, CMDi, etc.)

**💡 Try asking:**
- How do I test for SQL injection?
- Explain privilege escalation on Linux
- What is an SSRF attack?
- Give me XSS payloads for testing
- How to enumerate SMB shares?
    """)

# ── Chat ──────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask anything about cybersecurity..."):
    if not is_db_populated():
        st.warning("⚠️ Please build the knowledge base first using the sidebar button!")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            context = query_knowledge_base(prompt)

        full_response = ""
        placeholder = st.empty()

        stream = ask_mistral(prompt, context)
        for chunk in stream:
            delta = chunk["message"]["content"]
            full_response += delta
            placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
