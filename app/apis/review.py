"""FastAPI router for document review endpoints."""
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.core.langgraph.review_graph import run_review
from app.core.logging import get_logger
from app.models.review import ReviewRequest, ReviewResponse
from app.schemas.review import DocumentType

logger = get_logger(__name__)
router = APIRouter(prefix="/review", tags=["review"])


@router.post("/upload", response_model=ReviewResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_and_review(
    file: UploadFile = File(..., description="Document file to review (PDF, PPT, PPTX, DOCX)"),
    review_type: str = Form(default="general", description="Review type: general | compliance | risk"),
) -> ReviewResponse:
    """Upload a document file and trigger the review workflow."""
    settings = get_settings()

    # Validate file type
    filename = file.filename or "unknown"
    ext = f".{filename.rsplit('.', 1)[-1].lower()}" if "." in filename else ""
    if ext not in settings.allowed_file_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{ext}'. Allowed: {settings.allowed_file_types}",
        )

    # Validate file size
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.max_file_size_mb:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size {size_mb:.1f}MB exceeds limit of {settings.max_file_size_mb}MB",
        )

    logger.info("review_requested", filename=filename, size_mb=round(size_mb, 2), review_type=review_type)

    # TODO: Implement real content extraction from binary
    document_content = f"[Binary content of {filename}, {len(contents)} bytes]"
    doc_type = ext.lstrip(".")

    result = await run_review(
        document_name=filename,
        document_type=doc_type,
        document_content=document_content,
        review_type=review_type,
    )

    return ReviewResponse(success=True, data=result)


@router.post("/text", response_model=ReviewResponse, status_code=status.HTTP_202_ACCEPTED)
async def review_text(request: ReviewRequest) -> ReviewResponse:
    """Submit a document review request with pre-extracted text content."""
    logger.info("text_review_requested", document=request.document_name, review_type=request.review_type)

    result = await run_review(
        document_name=request.document_name,
        document_type=request.document_type.value,
        document_content="",
        review_type=request.review_type,
    )

    return ReviewResponse(success=True, data=result)


@router.get("/health", tags=["health"])
async def health() -> dict:
    """Review service health check."""
    return {"status": "ok", "service": "review"}
