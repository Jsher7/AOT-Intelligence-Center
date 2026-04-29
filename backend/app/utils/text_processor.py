"""Text processing utilities for chunking and cleaning."""
from typing import List
import re
from dataclasses import dataclass


@dataclass
class TextChunk:
    content: str
    chunk_id: int
    start_char: int
    end_char: int
    overlap: int = 0


class TextProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200,
                 min_chunk_size: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

    def clean_text(self, text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        text = re.sub(r'&[a-z]+;', '', text)
        return text.strip()

    def chunk_text(self, text: str, respect_sentences: bool = True) -> List[TextChunk]:
        text = self.clean_text(text)
        if len(text) <= self.chunk_size:
            return [TextChunk(content=text, chunk_id=0, start_char=0, end_char=len(text))]

        chunks = []
        start = 0
        chunk_id = 0

        while start < len(text):
            end = start + self.chunk_size
            if end >= len(text):
                end = len(text)
            elif respect_sentences:
                boundary = max(
                    text.rfind('.', start, end),
                    text.rfind('?', start, end),
                    text.rfind('!', start, end),
                    text.rfind('\n', start, end)
                )
                if boundary > start + self.min_chunk_size:
                    end = boundary + 1

            chunk_content = text[start:end].strip()
            if len(chunk_content) >= self.min_chunk_size:
                chunks.append(TextChunk(
                    content=chunk_content, chunk_id=chunk_id,
                    start_char=start, end_char=end,
                    overlap=self.chunk_overlap if start > 0 else 0
                ))
                chunk_id += 1
            start = end - self.chunk_overlap
            if chunks and start <= chunks[-1].start_char:
                start = end
        return chunks


def get_text_processor() -> TextProcessor:
    return TextProcessor()
