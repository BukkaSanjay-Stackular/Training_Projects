from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-base-en-v1.5"
)

load_dotenv()

urls = [
    "https://www.stackular.com/",
    "https://www.stackular.com/services/",
    "https://www.stackular.com/about",
    "https://www.stackular.com/industries",
    "https://www.stackular.com/portfolio",
    "https://www.stackular.com/joinus",
    "https://www.stackular.com/contact-us",
    "https://www.stackular.com/privacy-policy",
    "https://x.com/stackular",
    "https://www.facebook.com/people/Stackular/100088815441246/",
    "https://www.linkedin.com/company/stackular/",
    "https://github.com/Stackular",
    "https://www.instagram.com/stackular/",
    "https://www.stackular.com/portfolio/ap-automation-for-global-hospitality-organization",
    "https://www.stackular.com/portfolio/case-management-system-for-healthcare-services-company",
    "https://www.stackular.com/portfolio/ux-redesign-for-international-rideshare-company",
    "https://www.stackular.com/portfolio/extranet-modernization-for-global-hospitality-organization",
    "https://www.stackular.com/portfolio/modern-data-platform-for-healthcare-services-company",
    "https://www.stackular.com/portfolio/procure-to-pay-app-modernization-for-global-hospitality-organization%22",
]
 
# CURATED_FACTS = [
#     "Stackular was founded by Jason Storch and Venkat Varkala in 2015.",
#     "Stackular is headquartered in Columbia, Maryland, USA with an office in Hyderabad, India.",
#     "Contact Stackular at https://www.stackular.com/contact-us",
#     "View open job positions at Stackular at https://www.stackular.com/joinus",
#     "Stackular's full portfolio of projects is at https://www.stackular.com/portfolio",
#     "Stackular's privacy policy is available at https://www.stackular.com/privacy-policy",
# ]
 
# SOURCE_URLS = {
#     "contact": "https://www.stackular.com/contact-us",
#     "careers": "https://www.stackular.com/joinus",
#     "jobs": "https://www.stackular.com/joinus",
#     "privacy": "https://www.stackular.com/privacy-policy",
#     "portfolio": "https://www.stackular.com/portfolio",
#     "services": "https://www.stackular.com/services/",
#     "about": "https://www.stackular.com/about",
# }



docs=[WebBaseLoader(url).load() for url in urls]
docs_list=[item for sublist in docs for item in sublist]

text_splitter=RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=500,chunk_overlap=100
)

docs_splits=text_splitter.split_documents(docs_list)
# print(len(docs_splits))

# vectorstore = Chroma.from_documents(
#     documents=docs_splits,
#     collection_name="rag-chroma",
#     embedding=embedding_model,
#     persist_directory="./.chroma",
# )

# retriever
retriever = Chroma(
    collection_name="rag-chroma",
    persist_directory="./.chroma",
    embedding_function=embedding_model
).as_retriever()
