import os
import re
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_community.chat_models import ChatOpenAI
from langchain_core.tools import Tool
from langchain_community.utilities.wikipedia import WikipediaAPIWrapper
from langchain_community.utilities import GoogleSerperAPIWrapper

# ================= Load environment variables =================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

# ================= LLM Setup =================
llm = ChatOpenAI(
    model_name="gpt-4",
    temperature=0.0,
    openai_api_key=OPENAI_API_KEY,
)

# ================= Tools Setup =================
wiki = Tool(
    name="Wikipedia",
    func=WikipediaAPIWrapper().run,
    description="Search Wikipedia for general knowledge"
)

serper = GoogleSerperAPIWrapper(api_key=SERPER_API_KEY)
google_search = Tool(
    name="Google Search",
    func=serper.run,
    description="Search Google using Serper API"
)

tools = [wiki, google_search]

# ================= FastAPI Setup =================
app = FastAPI(title="LangChain OpenAI Multi-Search Agent")

class QueryRequest(BaseModel):
    question: str

def extract_stock_price(text: str):
    match = re.search(r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(INR|Rs|₹)?', text)
    if match:
        return match.group(1)
    return None

def extract_weather(text: str):
    match = re.search(r'Current Weather.*?(\d{1,3}°[CF])', text, re.I | re.S)
    if match:
        return match.group(1)
    return None

@app.post("/query")
async def query_agent(req: QueryRequest):
    tool_context = []
    tool_sources = []

    print(f"\n=== New Query ===\nQuestion: {req.question}")

    # Step 1: Run all tools and collect context
    for tool in tools:
        try:
            print(f"Running tool: {tool.name}")
            answer = tool.func(req.question)
            if answer:
                snippet = answer[:2000]
                tool_context.append(f"{tool.name}:\n{snippet}")
                tool_sources.append(tool.name)
                print(f"Tool {tool.name} returned results.")
            else:
                print(f"Tool {tool.name} returned no results.")
        except Exception as e:
            print(f"Tool {tool.name} failed with error: {e}")
            continue

    # Step 2: Stock price handling
    if re.search(r'\b(stock price|current price|share price|ticker)\b', req.question, re.I):
        google_text = next((a for a in tool_context if "Google Search:" in a), "")
        price = extract_stock_price(google_text)
        if price:
            return {
                "question": req.question,
                "answer": f"Current stock price: {price} INR",
                "source": ["Google Search"],
                "type": "stock_price"
            }

    # Step 3: Weather handling
    if re.search(r'\b(weather|temperature|forecast)\b', req.question, re.I):
        google_text = next((a for a in tool_context if "Google Search:" in a), "")
        weather = extract_weather(google_text)
        if weather:
            return {
                "question": req.question,
                "answer": f"Current weather: {weather}",
                "source": ["Google Search"],
                "type": "weather"
            }

    # Step 4: Summarize with OpenAI LLM
    if tool_context:
        context_text = "\n\n".join(tool_context)
        prompt = f"Question: {req.question}\n\nContext:\n{context_text}\n\nSummarize concisely."
        try:
            print("Sending combined context to OpenAI LLM for summarization...")
            result = llm.predict(prompt)
            if result.strip():
                return {
                    "question": req.question,
                    "answer": result.strip(),
                    "source": tool_sources,
                    "type": "summary"
                }
        except Exception as e:
            print(f"OpenAI summarization failed: {e}")
            return {
                "question": req.question,
                "answer": "\n\n".join(tool_context),
                "source": tool_sources,
                "type": "raw_context"
            }

    # Step 5: Fallback direct query
    try:
        print("Fallback: sending direct query to OpenAI LLM...")
        result = llm.predict(req.question)
        return {"question": req.question, "answer": result.strip(), "source": [], "type": "direct"}
    except Exception as e:
        print(f"Direct LLM query failed: {e}")
        return {"error": "An unexpected error occurred.", "details": str(e)}

@app.get("/")
async def root():
    return {"message": "LangChain OpenAI Multi-Search Agent API is running!"}
