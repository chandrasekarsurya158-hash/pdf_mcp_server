from pathlib import Path
from typing import Optional
import pymupdf
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("pdf-mcp-server")


def _open_pdf(file_path: str) -> pymupdf.Document:
    """Validate and open a PDF document using PyMuPDF."""
    pdf_path = Path(file_path).expanduser().resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {pdf_path}")
    return pymupdf.open(str(pdf_path))


@mcp.tool()
def greet_user(name: str) -> str:
    """Greet a user by name."""
    return f"Hello, {name}! Your MCP server is running."


@mcp.tool()
def extract_pdf_text(file_path: str, max_pages: Optional[int] = None) -> str:
    """Extract text from a PDF file using PyMuPDF across all pages or up to max_pages."""
    doc = _open_pdf(file_path)
    try:
        total_pages = len(doc)
        if total_pages == 0:
            return "The PDF contains 0 pages."

        limit = total_pages if max_pages is None else max(1, min(max_pages, total_pages))
        extracted_pages: list[str] = []

        for page_index in range(limit):
            page = doc[page_index]
            text = page.get_text("text").strip()
            page_content = text if text else "[No selectable text on this page]"
            extracted_pages.append(f"--- Page {page_index + 1} of {total_pages} ---\n{page_content}")

        return "\n\n".join(extracted_pages)
    finally:
        doc.close()


@mcp.tool()
def get_pdf_page_text(file_path: str, page_number: int) -> str:
    """Get extracted text from a single 1-based page number of a PDF using PyMuPDF."""
    doc = _open_pdf(file_path)
    try:
        total_pages = len(doc)
        if page_number < 1 or page_number > total_pages:
            return f"Invalid page_number {page_number}. This PDF has {total_pages} page(s) (1 to {total_pages})."

        page = doc[page_number - 1]
        text = page.get_text("text").strip()
        if not text:
            return f"Page {page_number} of {total_pages} has no selectable text."

        return f"--- Page {page_number} of {total_pages} ---\n{text}"
    finally:
        doc.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")