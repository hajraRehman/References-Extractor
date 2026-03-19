import os
import PyPDF2
from agents import Agent

class ExtractorAgent(Agent):
    def __init__(self):
        super().__init__(
            name="Extractor",
            role="""You are a document analyst.
            When given a chunk of text from a research paper,
            clean it up and return it in readable form.
            Remove any weird characters or formatting artifacts.
            Keep all the original meaning and content intact."""
        )

    def extract_text(self, pdf_path):
        print(f"\n📄 Reading: {os.path.basename(pdf_path)}")
        text = ""

        with open(pdf_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        return text

    def chunk_text(self, text, chunk_size=800):
        words = text.split()
        chunks = []
        current_chunk = ""

        for word in words:
            if len(current_chunk) + len(word) < chunk_size:
                current_chunk += " " + word
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = word

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks

    def extract(self, papers_folder):
        all_papers = {}

        for filename in os.listdir(papers_folder):
            if filename.endswith(".pdf"):
                pdf_path = os.path.join(papers_folder, filename)
                raw_text = self.extract_text(pdf_path)
                chunks = self.chunk_text(raw_text)

                all_papers[filename] = {
                    "chunks": chunks
                }

                print(f"✅ {filename} → {len(chunks)} chunks extracted")

        return all_papers