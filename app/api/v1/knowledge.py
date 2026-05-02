import zipfile

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.knowledge_novel_repo import KnowledgeNovelRepository
from app.schemas.knowledge_novel import KnowledgeImportResult, KnowledgeNovelRead, KnowledgePathRequest, KnowledgeScanItem
from app.services.knowledge.library_service import KnowledgeLibraryService

router = APIRouter(prefix="/knowledge/novels", tags=["knowledge"])


@router.get("", response_model=list[KnowledgeNovelRead])
def list_knowledge_novels(
    limit: int = Query(20, ge=1, le=100),
    query: str | None = Query(None),
    file_type: str | None = Query(None),
    db: Session = Depends(get_db_session),
):
    return KnowledgeNovelRepository(db).list(limit=limit, query=query, file_type=file_type)


@router.post("/scan", response_model=list[KnowledgeScanItem])
def scan_knowledge_path(payload: KnowledgePathRequest, db: Session = Depends(get_db_session)):
    service = KnowledgeLibraryService(KnowledgeNovelRepository(db))
    try:
        return service.scan_path(payload.path)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/import-file", response_model=KnowledgeNovelRead)
def import_knowledge_file(payload: KnowledgePathRequest, db: Session = Depends(get_db_session)):
    service = KnowledgeLibraryService(KnowledgeNovelRepository(db))
    try:
        return service.import_file(payload.path)
    except (FileNotFoundError, ValueError, OSError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/import-folder", response_model=KnowledgeImportResult)
def import_knowledge_folder(payload: KnowledgePathRequest, db: Session = Depends(get_db_session)):
    service = KnowledgeLibraryService(KnowledgeNovelRepository(db))
    try:
        return service.import_folder(payload.path)
    except (FileNotFoundError, ValueError, OSError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/upload-files", response_model=KnowledgeImportResult)
async def upload_knowledge_files(files: list[UploadFile] = File(...), db: Session = Depends(get_db_session)):
    service = KnowledgeLibraryService(KnowledgeNovelRepository(db))
    try:
        payloads = [(file.filename or "unknown", await file.read()) for file in files]
        return service.import_uploaded_files(payloads)
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/upload-folder", response_model=KnowledgeImportResult)
async def upload_knowledge_folder(files: list[UploadFile] = File(...), db: Session = Depends(get_db_session)):
    service = KnowledgeLibraryService(KnowledgeNovelRepository(db))
    try:
        payloads = [(file.filename or "unknown", await file.read()) for file in files]
        return service.import_uploaded_files(payloads)
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{novel_id}", response_model=KnowledgeNovelRead)
def get_knowledge_novel(novel_id: int, db: Session = Depends(get_db_session)):
    record = KnowledgeNovelRepository(db).get(novel_id)
    if not record:
        raise HTTPException(status_code=404, detail="Knowledge novel not found")
    return record


@router.delete("/{novel_id}")
def delete_knowledge_novel(novel_id: int, db: Session = Depends(get_db_session)):
    deleted = KnowledgeNovelRepository(db).delete(novel_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Knowledge novel not found")
    return {"deleted": True, "novel_id": novel_id}


@router.post("/cleanup-legacy")
def cleanup_legacy_knowledge(db: Session = Depends(get_db_session)):
    deleted_count = KnowledgeNovelRepository(db).cleanup_legacy()
    return {"deleted_count": deleted_count}
