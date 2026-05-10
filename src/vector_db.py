import hashlib, json, os
from typing import List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

class ChromaDBManager:
    def __init__(self, persist_directory: str, collection_name: str):
        # 强制：local_files_only 必须放在 model_kwargs 字典内
        self.embedding = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            cache_folder="./hf_model_cache",
            model_kwargs={"local_files_only": False}
        )
        self.db = Chroma(
            persist_directory=persist_directory,
            embedding_function=self.embedding,
            collection_name=collection_name
        )

    def _generate_ids(self, chunks: List[Document]) -> List[str]:
        ids = []
        for chunk in chunks:
            m_str = json.dumps(chunk.metadata, sort_keys=True)
            ids.append(hashlib.sha256((chunk.page_content + m_str).encode()).hexdigest())
        return ids

    def upsert_documents(self, chunks: List[Document]) -> None:
        if chunks:
            self.db.add_documents(documents=chunks, ids=self._generate_ids(chunks))