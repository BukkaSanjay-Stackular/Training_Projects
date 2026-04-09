from __future__ import annotations

import hashlib
import os
import socket
from dataclasses import dataclass
from typing import Iterable, List, Optional

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

_ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=_ENV_PATH, override=True)


DEFAULT_URLS: List[str] = [
    "https://www.stackular.com/",
    "https://www.stackular.com/services/",
    "https://www.stackular.com/about",
    "https://www.stackular.com/industries",
    "https://www.stackular.com/portfolio",
    "https://www.stackular.com/joinus",
    "https://www.stackular.com/contact-us",
    "https://www.stackular.com/privacy-policy",
    # Social pages often add noise / scraping issues; keep optional later.
    # "https://x.com/stackular",
    # "https://www.facebook.com/people/Stackular/100088815441246/",
    # "https://www.linkedin.com/company/stackular/",
    # "https://github.com/Stackular",
    # "https://www.instagram.com/stackular/",
    "https://www.stackular.com/portfolio/ap-automation-for-global-hospitality-organization",
    "https://www.stackular.com/portfolio/case-management-system-for-healthcare-services-company",
    "https://www.stackular.com/portfolio/ux-redesign-for-international-rideshare-company",
    "https://www.stackular.com/portfolio/extranet-modernization-for-global-hospitality-organization",
    "https://www.stackular.com/portfolio/modern-data-platform-for-healthcare-services-company",
    # Fixed: previously had a stray encoded quote at end (%22).
    "https://www.stackular.com/portfolio/procure-to-pay-app-modernization-for-global-hospitality-organization",
]


def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name="BAAI/bge-base-en-v1.5")


def embedding_dimension() -> int:
    emb = get_embeddings()
    return len(emb.embed_query("dimension-check"))


@dataclass(frozen=True)
class PineconeConfig:
    api_key: str
    index_name: str
    cloud: Optional[str] = None
    region: Optional[str] = None
    namespace: str = "default"

    @staticmethod
    def from_env() -> "PineconeConfig":
        api_key = os.getenv("PINECONE_API_KEY", "").strip()
        index_name = os.getenv("PINECONE_INDEX_NAME", "").strip()
        cloud = os.getenv("PINECONE_CLOUD", "").strip() or None
        region = os.getenv("PINECONE_REGION", "").strip() or None
        namespace = os.getenv("PINECONE_NAMESPACE", "default").strip() or "default"
        if not api_key or not index_name:
            raise ValueError(
                "Missing Pinecone env vars. Required: PINECONE_API_KEY, "
                "PINECONE_INDEX_NAME (optional: PINECONE_CLOUD, PINECONE_REGION, "
                "PINECONE_NAMESPACE)."
            )
        return PineconeConfig(
            api_key=api_key,
            index_name=index_name,
            cloud=cloud,
            region=region,
            namespace=namespace,
        )


def _stable_id(text: str, *, source: str) -> str:
    h = hashlib.sha256()
    h.update(source.encode("utf-8"))
    h.update(b"\n")
    h.update(text.encode("utf-8"))
    return h.hexdigest()[:32]


def load_company_website(urls: Optional[List[str]] = None, *, render_js: bool = True) -> List[Document]:
    urls = urls or DEFAULT_URLS

    if render_js:
        try:
            from langchain_community.document_loaders import PlaywrightURLLoader

            loader = PlaywrightURLLoader(urls=urls, remove_selectors=["script", "style", "noscript"])
            return loader.load()
        except Exception:
            # Fall back to static HTML loader if Playwright isn't installed/configured yet.
            pass

    from langchain_community.document_loaders import WebBaseLoader

    docs: List[Document] = []
    for url in urls:
        try:
            loader = WebBaseLoader(
                url,
                requests_kwargs={
                    "timeout": 30,
                    "headers": {
                        # Avoid some basic bot blocks and satisfy loader warning.
                        "User-Agent": os.getenv(
                            "USER_AGENT",
                            "CorrectiveRAGBot/0.1 (+https://www.stackular.com/)",
                        )
                    },
                },
            )
            docs.extend(loader.load())
        except (socket.gaierror, Exception) as e:
            # Network/DNS failures shouldn't crash ingestion; allow PDFs/internal docs to proceed.
            print(f"[warn] Failed to load {url}: {e}")
    return docs


def load_pdfs(pdf_paths: Iterable[str]) -> List[Document]:
    from langchain_community.document_loaders import PyPDFLoader

    docs: List[Document] = []
    for p in pdf_paths:
        docs.extend(PyPDFLoader(p).load())
    return docs


def load_local_text_files(paths: Iterable[str]) -> List[Document]:
    from langchain_community.document_loaders import TextLoader

    docs: List[Document] = []
    for p in paths:
        docs.extend(TextLoader(p, encoding="utf-8").load())
    return docs


def split_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=500,
        chunk_overlap=100,
    )
    return splitter.split_documents(docs)


def ensure_pinecone_index(cfg: PineconeConfig, *, dimension: int, metric: str = "cosine") -> None:
    from pinecone import ServerlessSpec
    from pinecone import Pinecone

    pc = Pinecone(api_key=cfg.api_key)
    existing = {i["name"] for i in pc.list_indexes()}
    if cfg.index_name in existing:
        return

    if not cfg.cloud or not cfg.region:
        raise ValueError(
            "Pinecone index does not exist yet and PINECONE_CLOUD/PINECONE_REGION "
            "are not set. Either create the index in Pinecone UI, or set "
            "PINECONE_CLOUD and PINECONE_REGION to allow auto-create."
        )

    pc.create_index(
        name=cfg.index_name,
        dimension=dimension,
        metric=metric,
        spec=ServerlessSpec(cloud=cfg.cloud, region=cfg.region),
    )


def get_pinecone_vectorstore(cfg: PineconeConfig):
    from langchain_pinecone import PineconeVectorStore
    from pinecone import Pinecone

    pc = Pinecone(api_key=cfg.api_key)
    index = pc.Index(cfg.index_name)
    return PineconeVectorStore(index=index, embedding=get_embeddings(), namespace=cfg.namespace)


def upsert_documents(
    docs: List[Document],
    *,
    cfg: Optional[PineconeConfig] = None,
    namespace: Optional[str] = None,
) -> int:
    cfg = cfg or PineconeConfig.from_env()
    if namespace is not None:
        cfg = PineconeConfig(
            api_key=cfg.api_key,
            index_name=cfg.index_name,
            cloud=cfg.cloud,
            region=cfg.region,
            namespace=namespace,
        )

    dim = embedding_dimension()
    ensure_pinecone_index(cfg, dimension=dim, metric="cosine")
    vs = get_pinecone_vectorstore(cfg)

    ids: List[str] = []
    metadatas: List[dict] = []
    texts: List[str] = []

    for d in docs:
        source = str(d.metadata.get("source") or d.metadata.get("url") or "unknown")
        text = d.page_content or ""
        if not text.strip():
            continue
        ids.append(_stable_id(text, source=source))
        md = dict(d.metadata or {})
        md.setdefault("source", source)
        metadatas.append(md)
        texts.append(text)

    if not texts:
        return 0

    vs.add_texts(texts=texts, metadatas=metadatas, ids=ids)
    return len(texts)


def get_retriever(*, cfg: Optional[PineconeConfig] = None, k: int = 6):
    cfg = cfg or PineconeConfig.from_env()
    vs = get_pinecone_vectorstore(cfg)
    return vs.as_retriever(search_kwargs={"k": k})


if __name__ == "__main__":
    # Minimal manual ingestion entry point:
    # 1) ensure Playwright is installed: `playwright install`
    # 2) run: `python ingestion.py`
    docs = load_company_website(render_js=True)
    docs = split_documents(docs)
    n = upsert_documents(docs)
    print(f"Upserted {n} chunks to Pinecone index.")


