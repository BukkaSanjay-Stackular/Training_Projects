import asyncio
import os
import ssl
from typing import Any, Dict,List
import requests
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAI
from langchain_pinecone import PineconeVectorStore
from langchain_tavily import TavilyCrawl,TavilyExtract,TavilyMap
import certifi
from langsmith import traceable
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

ssl_context=ssl.create_default_context(cafile=certifi.where())
os.environ["SSL_CERT_FILE"]=certifi.where()
os.environ["REQUESTS_CA_BUNDLE"]=certifi.where()

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

vectorstore=PineconeVectorStore(index_name="document-reader",embedding=embeddings)
tavily_extract=TavilyExtract()
tavily_map=TavilyMap(index_depth=5,max_breadth=20, max_pages=1000)
tavily_crawl=TavilyCrawl()


async def main():
    """Main async function to orchestrate the entire process."""

    res=tavily_crawl.invoke({
        "url":"https://www.stackular.com",
        "max_deapth":10,
        "extract_deapth":"advanced"
    })
    all_docs = []

    for result in res["results"]:
        content = result.get("raw_content")

        if content:
            all_docs.append(
                Document(page_content=content, metadata={"source": result["url"]})
            )
        else:
            print("Skipped empty content:", result.get("url"))
    # print(all_docs)
    print("chucking....")
    text_splitter=RecursiveCharacterTextSplitter(chunk_size=4000,chunk_overlap=200)
    splitted_docs=text_splitter.split_documents(all_docs)
    await index_documents_async(splitted_docs,batch_size=500)

async def index_documents_async(documents: List[Document], batch_size: int=50):
    """Process documents in batches asynchronously."""
    batches=[
        documents[i : i+ batch_size] for i in range(0,len(documents),batch_size)
    ]

    async def add_batch(batch: List[Document],batch_num:int):
        try:
            await vectorstore.add_documents(batch)
        except:
            return False
        return True

    tasks=[add_batch(batch,i+1) for i,batch in enumerate(batches)]
    results=await asyncio.gather(*tasks, return_exceptions=True)

    successful=sum(1 for result in results if result is True)

    if successful==len(batches):
        print("all batches indexing is done")
    else:
        print("processed")
        
    
if __name__=="__main__":
    asyncio.run(main())

