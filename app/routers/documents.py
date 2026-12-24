from fastapi import APIRouter, UploadFile, Depends, HTTPException, status
from app.dependencies.auth import CurrentUser
from app.db.database import get_db
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.exceptions import InvalidFileFormatError, DocumentDoesntExistsError

from app.services.documents import upload_document_service, get_documents_service, delete_document_service
from app.schemas.documents import DocumentResponse


router = APIRouter(prefix="/documents", tags=["Documents"])

db_session = Annotated[AsyncSession, Depends(get_db)]


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file:UploadFile, current_user:CurrentUser, db:db_session):
    try:
        result = await upload_document_service(file, current_user, db)
    except InvalidFileFormatError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format."
        )
    return result

#get documents uploaded by authenticated user
@router.get("", response_model=list[DocumentResponse])
async def get_documents(current_user:CurrentUser, db:db_session):
    result = await get_documents_service(current_user, db)
    return result 

#delete document by ID
@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id:int, current_user:CurrentUser, db:db_session):
    try:
        await delete_document_service(document_id, current_user, db)
    except DocumentDoesntExistsError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found!"
        )

