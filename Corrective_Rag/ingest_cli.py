from __future__ import annotations

import argparse
import os
from typing import List

from dotenv import load_dotenv

from ingestion import (
    load_company_website,
    load_local_text_files,
    load_pdfs,
    split_documents,
    upsert_documents,
)


def _list_files(root: str, exts: tuple[str, ...]) -> List[str]:
    out: List[str] = []
    for r, _, files in os.walk(root):
        for f in files:
            if f.lower().endswith(exts):
                out.append(os.path.join(r, f))
    return out


def main() -> int:
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    load_dotenv(dotenv_path=env_path, override=True)

    parser = argparse.ArgumentParser(description="Ingest data and upsert to Pinecone.")
    parser.add_argument("--no-website", action="store_true", help="Skip website crawl")
    parser.add_argument("--no-render-js", action="store_true", help="Disable JS rendering")
    parser.add_argument("--pdf-dir", default="", help="Folder containing PDFs")
    parser.add_argument("--internal-dir", default="", help="Folder containing .txt/.md internal docs")
    args = parser.parse_args()

    docs = []

    if not args.no_website:
        docs.extend(load_company_website(render_js=not args.no_render_js))

    if args.pdf_dir and os.path.isdir(args.pdf_dir):
        pdfs = _list_files(args.pdf_dir, (".pdf",))
        docs.extend(load_pdfs(pdfs))

    if args.internal_dir and os.path.isdir(args.internal_dir):
        texts = _list_files(args.internal_dir, (".txt", ".md"))
        docs.extend(load_local_text_files(texts))

    if not docs:
        print("No documents loaded. Tip: if your network blocks stackular.com, run with --no-website and provide --pdf-dir/--internal-dir.")
        return 1

    chunks = split_documents(docs)
    n = upsert_documents(chunks)
    print(f"Upserted {n} chunks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

