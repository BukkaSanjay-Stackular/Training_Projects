from typing import List
from pydantic import BaseModel, Field

from dotenv import load_dotenv
load_dotenv()

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage,AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from tavily import TavilyClient


tavily=TavilyClient()

@tool
def search(query: str)->str:
    """
    Tool that searches over internet
    Args:
        query:The query to search for 
    Returns:
        the search result
    """
    print(f"Searching for {query}")
    return tavily.search(query=query)

llm=ChatGoogleGenerativeAI(model='gemini-2.5-flash')
tools=[search]
agent=create_agent(model=llm,tools=tools)

def format_agent_output(result):
    """Extract only readable text from the agent's run"""
    texts = []
    for msg in result['messages']:
        if isinstance(msg, AIMessage):
            # Handle structured content (list of dicts) or string
            if isinstance(msg.content, list):
                for c in msg.content:
                    if isinstance(c, dict) and 'text' in c:
                        texts.append(c['text'])
            else:
                texts.append(msg.content)
        elif isinstance(msg, ToolMessage):
            texts.append(f"[Tool {msg.name}]: {msg.content}")
    return "\n".join(texts)

def main():
    result=agent.invoke({"messages": HumanMessage(content="Search for job openings for AIML internships/fresher in Hyderabad , Bangalore and chennai on linkedin and the results shoul be genuine with their company names give me results by searching on linkedin give me company names and role thats it  ")})
    print(format_agent_output(result))

if __name__=="__main__":
    main()


