# 🤖 Autonomous Technology Researcher

AI agent that researches any technology topic and generates a structured report.

---

## ⚡ Quick Start

### Step 1 — Install
```bash
pip install -r requirements.txt
```

### Step 2 — Add your free Groq API key
```bash
copy .env.example .env
```
Open `.env` in Notepad → replace `your_groq_api_key_here` with your key.
Get a free key at 👉 https://console.groq.com

### Step 3 — Run Web UI
```bash
streamlit run app.py
```
Opens at http://localhost:8501

### OR run from terminal
```bash
python researcher.py Quantum Computing
```

---

## 📁 Output
Reports saved to `knowledge_repo/` as `.md` files.

## 🔧 How it works
1. Takes your topic
2. Runs 5 DuckDuckGo searches (free)
3. Groq LLM writes a structured 7-section report
4. Saves to `knowledge_repo/`
