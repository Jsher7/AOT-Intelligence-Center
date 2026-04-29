"""File upload router."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
import os
import uuid
from pathlib import Path
from app.models.schemas import UploadResponse
from app.services.vision_service import get_vision_service
from app.utils.pdf_extractor import get_pdf_extractor
from app.utils.docx_extractor import get_docx_extractor
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    settings = get_settings()
    contents = await file.read()
    max_size = settings.max_upload_size_mb * 1024 * 1024

    if len(contents) > max_size:
        raise HTTPException(status_code=413,
                            detail=f"File too large. Max: {settings.max_upload_size_mb}MB")

    filename = file.filename or "uploaded_file"
    file_ext = Path(filename).suffix.lower()
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.pdf', '.docx', '.doc']

    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"File type not allowed.")

    file_id = str(uuid.uuid4())
    saved_filename = f"{file_id}{file_ext}"
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    filepath = Path(settings.upload_dir) / saved_filename

    with open(filepath, "wb") as f:
        f.write(contents)

    extracted_text = None
    file_type = "unknown"

    try:
        if file_ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            file_type = "image"
        elif file_ext == '.pdf':
            file_type = "pdf"
            result = get_pdf_extractor().extract_text(str(filepath))
            extracted_text = result["text"][:5000]
        elif file_ext in ['.docx', '.doc']:
            file_type = "docx"
            result = get_docx_extractor().extract_text(str(filepath))
            extracted_text = result["text"][:5000]
    except Exception as e:
        logger.error(f"Error extracting text: {e}")

    return UploadResponse(file_id=file_id, filename=filename, file_type=file_type,
                          file_size=len(contents), file_path=str(filepath),
                          message="File uploaded successfully", extracted_text=extracted_text)


@router.post("/analyze")
async def analyze_file(file_id: str = Form(...), query: str = Form(...)):
    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    matching_files = list(upload_dir.glob(f"{file_id}.*"))

    if not matching_files:
        raise HTTPException(status_code=404, detail="File not found")

    filepath = matching_files[0]
    file_ext = filepath.suffix.lower()

    try:
        if file_ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            analysis = get_vision_service().analyze_image(str(filepath), query)
            return {"analysis": analysis, "file_type": "image", "file_id": file_id}

        elif file_ext == '.pdf':
            result = get_pdf_extractor().extract_text(str(filepath))
            from app.services.rag_service import get_rag_service
            context = f"Document: {filepath.name}\n\n{result['text'][:8000]}"
            response = get_rag_service().llm.generate(query, context)
            return {"analysis": response, "file_type": "pdf", "file_id": file_id}

        elif file_ext in ['.docx', '.doc']:
            result = get_docx_extractor().extract_text(str(filepath))
            from app.services.rag_service import get_rag_service
            context = f"Document: {filepath.name}\n\n{result['text'][:8000]}"
            response = get_rag_service().llm.generate(query, context)
            return {"analysis": response, "file_type": "docx", "file_id": file_id}

        raise HTTPException(status_code=400, detail="Unsupported file type")
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    settings = get_settings()
    matching_files = list(Path(settings.upload_dir).glob(f"{file_id}.*"))
    if not matching_files:
        raise HTTPException(status_code=404, detail="File not found")
    for filepath in matching_files:
        os.remove(filepath)
    return {"message": "File deleted", "file_id": file_id}
