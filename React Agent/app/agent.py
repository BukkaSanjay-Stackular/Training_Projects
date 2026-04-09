from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from app.tools import search_jobs


def create_job_agent():

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.2
    )

    tools = [search_jobs]

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
You are a job search assistant.

Search for AI/ML internships and fresher roles.
Return only:

Company Name
Role
Location

Keep the response concise.
"""
    )

    return agent  

def run_agent(query: str):

    agent = create_job_agent()

    result = agent.invoke({
        "messages": [HumanMessage(content=query)]
    })

    return result