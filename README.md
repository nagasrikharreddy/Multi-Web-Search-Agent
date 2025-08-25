# 🌐 Multi-Web Search Agent (FastAPI + LangChain + OpenAI)

An AI-powered search agent that combines:
- 🔎 **Wikipedia Search**
- 🌍 **Google Search (via Serper API)**
- 🦆 **DuckDuckGo Search** (optional)

Then uses **OpenAI GPT-4** to summarize results into a concise answer.

---

## 🚀 Features
- Query across multiple sources (Wikipedia, Google, DuckDuckGo).
- Smart summarization with OpenAI GPT-4.
- Handles special cases:
  - 📈 Stock Prices
  - ☀️ Weather
- Built with **FastAPI** for REST API.

---

## 📦 Setup

### 1. Clone Repo
```bash
git clone https://github.com/<your-username>/Multi-Search-Agent.git
cd Multi-Search-Agent
2. Create Virtual Environment
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows

3. Install Dependencies
pip install -r requirements.txt

4. Setup Environment

Copy .env.example → .env and add your keys:

OPENAI_API_KEY=sk-xxxxx
SERPER_API_KEY=xxxxxx

5. Run Server
uvicorn main:app --reload


App runs at:
👉 http://127.0.0.1:8000

👉 Docs: http://127.0.0.1:8000/docs

📡 API Usage
Endpoint

POST /query

Example Request
{
  "question": "What is the current weather in Hyderabad, India?"
}

Example Response
{
  "question": "What is the current weather in Hyderabad, India?",
  "answer": "Current weather: 30°C",
  "source": ["Google Search"],
  "type": "weather"
}

🛠 Roadmap

Add RAG (vector DB + context retrieval).

More tools: OpenWeather API, Yahoo Finance, PDF/CSV reader.

Frontend (Gradio/Streamlit).

Docker deployment.

🤝 Contributing

Pull requests welcome. For major changes, open an issue first.

📜 License

MIT License


---

# ✅ Step 6: Push to GitHub

```bash
# Initialize repo
git init
git add .
git commit -m "Initial commit: Multi-Search Agent"

# Create new GitHub repo (via website first)
git remote add origin https://github.com/<your-username>/Multi-Search-Agent.git

# Push
git branch -M main
git push -u origin main
