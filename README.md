# 🛡️ CyberSec AI Assistant

A fully local cybersecurity chatbot powered by Mistral + RAG.
No API keys. No internet needed to chat. Runs on your machine.

## Requirements
- Python 3.10+
- [Ollama](https://ollama.com) installed with mistral pulled

## Setup (First Time Only)

### 1. Install Ollama + Mistral
Download Ollama from https://ollama.com
Then run:
ollama pull mistral

### 2. Clone this repo
git clone https://github.com/Yashwin-i/Cyber-chatbot.git
cd cyber-chatbot

### 3. Run it

**Windows:**
Double-click `start.bat`

**Linux / Mac:**
chmod +x start.sh
./start.sh

### 4. Build the knowledge base
- Click "🔄 Build / Rebuild Knowledge Base" in the sidebar
- Wait 3-5 minutes (one time only)
- Start chatting!

## What's inside
- Mistral 7B running locally via Ollama
- RAG pipeline with ChromaDB vector database
- Auto-scraped knowledge from HackTricks, OWASP, PayloadsAllTheThings
- Works on Windows, Linux, Mac