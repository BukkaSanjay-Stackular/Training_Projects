from langchain.tools import tool
from tavily import TavilyClient
import os
from dotenv import load_dotenv
load_dotenv()

tavily=TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def search_jobs(query: str)->str:
    "Search internet for job openings where their is an active hiring"

    results=tavily.search(query=query, search_depth="advanced")
    return str(results)

