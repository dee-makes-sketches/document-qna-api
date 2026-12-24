from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User

from app.utils.exceptions import InvalidFileFormatError, DocumentDoesntExistsError
from pathlib import Path
import uuid

from app.models.document import Document, DocumentStatus
from app.services import pdf_extraction
from app.models.document_page import DocumentPage


async def upload_document_service(file:UploadFile, current_user:User, db:AsyncSession):
    if not file.filename.lower().endswith(".pdf"):
        raise InvalidFileFormatError()

    upload_dir = Path("uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    unique_filename = f"{uuid.uuid4()}_{file.filename}"

    file_path = upload_dir / unique_filename

    with file_path.open("wb") as buffer:
        while chunk :=  await file.read(1024 * 1024): #reads 1MB data from the file at a time
            buffer.write(chunk)

    new_document = Document(
        user_id = current_user.id,
        filename = file.filename,
        filepath = str(file_path),
        status = DocumentStatus.PROCESSING    
    )

    db.add(new_document)

    await db.commit()
    await db.refresh(new_document)
  
    try:
        # Extract pdf text
        extracted_pages = pdf_extraction.extract_pdf_text(str(file_path))

        # Save extracted_pages
        await save_document_pages_service(
            new_document.id,
            extracted_pages,
            db
        )
    
        new_document.status = DocumentStatus.READY
        await db.commit()

    except Exception:

        await db.rollback()

        await db.refresh(new_document)
        new_document.status = DocumentStatus.FAILED
        await db.commit()
        raise

    return new_document


async def get_documents_service(current_user:User, db:AsyncSession):
    result = await db.execute(
        select(Document).where(Document.user_id == current_user.id).order_by(Document.created_at.desc())
    )
    documents = result.scalars().all()

    return documents



async def delete_document_service(document_id:int, current_user:User, db:AsyncSession):
    #check if doc by id even exist and if it belongs to the auth user
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.user_id == current_user.id)    
    )
    existing_document = result.scalars().first()

    if not existing_document:
        raise DocumentDoesntExistsError()

    #get filepath to delete it from folder
    file_path = Path(existing_document.filepath)
   
    await db.delete(existing_document) 
    await db.commit()

    file_path.unlink(missing_ok=True)
     
    
async def save_document_pages_service(document_id:int, extracted_pages:list[dict], db: AsyncSession):
    pages = [] # collects all the object before inserting them together

    for page in extracted_pages:
        document_page = DocumentPage(
            document_id = document_id,
            page_number = page["page_number"],
            content = page["text"]
        )

        pages.append(document_page)

    db.add_all(pages)
    await db.commit()