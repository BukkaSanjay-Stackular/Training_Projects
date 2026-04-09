import os
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

load_dotenv()
# print(os.environ['PINECONE_API_KEY'])
if __name__=='__main__':
    print("Ingesting...")
    loader=TextLoader("C:/Users/Lenovo/Documents/RAG/knowledge.txt",encoding='UTF-8')
    document=loader.load()
    print("splitting...")
    text_splitter=CharacterTextSplitter(chunk_size=1000,chunk_overlap=100)
    texts=text_splitter.split_documents(document)
    print(f"created {len(texts)} chunks")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    print("ingesting...")
    PineconeVectorStore.from_documents(texts, embeddings,index_name=os.environ['INDEX_NAME'])
    print("finish")








 
