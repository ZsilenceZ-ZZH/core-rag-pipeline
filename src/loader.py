from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter  # 修正导入路径
from langchain_core.documents import Document


class DocumentProcessor:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    def load_and_split(self, file_path: str) -> list[Document]:
        loader = PyPDFLoader(file_path)
        docs_iter = loader.lazy_load()
        return self.splitter.split_documents(list(docs_iter))