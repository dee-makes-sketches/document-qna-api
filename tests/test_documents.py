import pytest
import pymupdf
from app.models.user import User
from app.models.document import Document
from app.models.document_page import DocumentPage

from sqlalchemy import select


"""@pytest.mark.asyncio
async def test_upload_pdf(client, tmp_path, monkeypatch):
    #keep test file seperate from our actual uploads folder
    monkeypatch.chdir(tmp_path)

    #register
    payload = {
        "email": "deepak@gmail.com",
        "password": "deepak123"
    }

    await client.post("/auth/register", json=payload)

    #login
    login_response = await client.post("/auth/login", json=payload)
    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    files = {
        "file": ("research.pdf", b"%PDF-1.4 test content", "application/pdf")
    }

    response = await client.post("/documents/upload", files=files, headers=headers)

    assert response.status_code == 201
    assert response.json()["filename"] == "research.pdf"
    assert response.json()["status"] == "processing"
    assert "id" in response.json()
    assert "created_at" in response.json()"""

#test for uploads 
@pytest.mark.asyncio
async def test_upload_pdf(client, test_db, tmp_path, monkeypatch):

    # Keep uploaded files separate from actual uploads folder
    monkeypatch.chdir(tmp_path)

    # 1. Register user
    payload = {
        "email": "deepak@gmail.com",
        "password": "deepak123"
    }

    await client.post("/auth/register", json=payload)

    # 2. Login
    login_response = await client.post("/auth/login", json=payload)
    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create a genuine two-page PDF
    pdf_path = tmp_path / "research.pdf"

    with pymupdf.open() as doc:
        page1 = doc.new_page()
        page1.insert_text((50, 50), "Hello from page one")

        page2 = doc.new_page()
        page2.insert_text((50, 50), "Hello from page two")

        doc.save(pdf_path)

    # 4. Upload PDF
    with open(pdf_path, "rb") as file:
        response = await client.post(
            "/documents/upload",
            headers=headers,
            files={"file": ("research.pdf", file, "application/pdf")}
        )

    # 5. Check HTTP response
    assert response.status_code == 201
    assert response.json()["filename"] == "research.pdf"
    assert response.json()["status"] == "ready"
    assert "id" in response.json()
    assert "created_at" in response.json()

    document_id = response.json()["id"]

    # 6. Verify document metadata in database
    result = await test_db.execute(
        select(Document).where(Document.id == document_id)
    )
    saved_document = result.scalar_one()

    assert saved_document.status.value == "ready"

    # 7. Verify extracted pages in database
    result = await test_db.execute(
        select(DocumentPage)
        .where(DocumentPage.document_id == document_id)
        .order_by(DocumentPage.page_number)
    )

    saved_pages = result.scalars().all()

    assert len(saved_pages) == 2
    assert saved_pages[0].page_number == 1
    assert "Hello from page one" in saved_pages[0].content

    assert saved_pages[1].page_number == 2
    assert "Hello from page two" in saved_pages[1].content


#Non-pdf files
@pytest.mark.asyncio
async def test_upload_non_pdf(client):

    payload = {
        "email": "invalid@example.com",
        "password": "password123"
    }

    await client.post("/auth/register", json=payload)
    login_response = await client.post("/auth/login", json=payload)

    token = login_response.json()["access_token"]

    files = {
        "file": ("notes.txt", b"Hello world", "text/plain")
    }

    response = await client.post(
        "/documents/upload",
        files=files,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400

#Reject unauthenticated uploads
@pytest.mark.asyncio
async def test_upload_without_authentication(client):

    files = {
        "file": ("research.pdf", b"%PDF-1.4 test", "application/pdf")
    }

    response = await client.post(
        "/documents/upload",
        files=files
    )

    assert response.status_code == 401


#Test 1 - Unauthenticated access for getting document
@pytest.mark.asyncio
async def test_unauthenticated_acess(client):

    response = await client.get("/documents")

    assert response.status_code == 401

#Test 2 - Empty document collection
@pytest.mark.asyncio
async def test_empty_document_collection(client):
    #register---> login---> token-->assert
    payload = {
        "email":"deepak@gmail.com",
        "password":"deepak123"
    }
    await client.post("/auth/register", json=payload)
    login_response = await client.post("/auth/login", json=payload)
    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    response = await client.get("/documents", headers=headers)

    assert response.status_code == 200 
    assert response.json() == []


#Test 3 — User-level data isolation
@pytest.mark.asyncio
async def test_user_document_isolation(client, test_db):
    #create 2 users--->create two docs--> log in as first user-->assert

    payload1 = {
        "email":"a@gmail.com",
        "password":"deepak123"
    }
    payload2 = {
        "email":"b@gmail.com",
        "password":"deepak123"
    }

    await client.post("/auth/register", json=payload1)
    await client.post("/auth/register", json=payload2)

    #fetch both user's id for document creation
    result = await test_db.execute(
        select(User).where(User.email == "a@gmail.com")
    )
    user_a = result.scalar_one()

    result = await test_db.execute(
        select(User).where(User.email == "b@gmail.com")
    )
    user_b = result.scalar_one()

    #create document directly throught orm
    document_a = Document(
        user_id = user_a.id,
        filename ="a.pdf",
        filepath ="uploads/a.pdf"
    )
    document_b = Document(
        user_id = user_b.id,
        filename ="b.pdf",
        filepath ="uploads/b.pdf"
    )
    test_db.add_all([document_a, document_b])
    await test_db.commit()

    #logs in as user_a
    login_response = await client.post("/auth/login", json=payload1)
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = await client.get("/documents", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["filename"] == "a.pdf"


# Delete endpoints tests->Unauthenticated user
@pytest.mark.asyncio
async def test_unauthenticated_user_deletes_docs(client):

    response = await client.delete("/documents/1")

    assert response.status_code == 401

# User deletes their document
@pytest.mark.asyncio
async def test_own_delete_document(client, test_db, tmp_path):
    #resgister user--->login--->auth-->create doc---> delete it
    payload = {
        "email":"a@gmail.com",
        "password":"deepak123"
    }
    await client.post("/auth/register", json=payload)
    login_response = await client.post("/auth/login", json=payload)
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get user
    result = await test_db.execute(
        select(User).where(User.email == payload["email"])
    )
    user = result.scalar_one()

    # Create an actual temporary PDF file
    file_path = tmp_path / "test.pdf"
    file_path.write_bytes(b"%PDF-1.4 fake test content")

    # Create document record
    document = Document(
        user_id=user.id,
        filename="test.pdf",
        filepath=str(file_path)
    )

    test_db.add(document)
    await test_db.commit()
    await test_db.refresh(document)

    # Delete document through API
    response = await client.delete(
        f"/documents/{document.id}",
        headers=headers
    )

    assert response.status_code == 204

    # Check physical file is deleted
    assert not file_path.exists()

    # Check database record is deleted
    result = await test_db.execute(
        select(Document).where(Document.id == document.id)
    )
    assert result.scalar_one_or_none() is None

# user isolation
@pytest.mark.asyncio
async def test_user_isolation(client, test_db, tmp_path):
    payload1 = {
        "email":"a@gmail.com",
        "password":"deepak123"
    }
    payload2 = {
        "email":"b@gmail.com",
        "password":"deepak123"
    }
    await client.post("/auth/register", json=payload1)
    await client.post("/auth/register", json=payload2)

    login_response_a = await client.post("/auth/login", json=payload1)
        
    token_a = login_response_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    #fetch user_b's id 
    result = await test_db.execute(
        select(User).where(User.email == "b@gmail.com")
    ) 
    user_b = result.scalars().first()

    # Create an actual temporary PDF file
    file_path = tmp_path / "test.pdf"
    file_path.write_bytes(b"%PDF-1.4 fake test content")

    #create doc for user b
    document_b = Document(
        user_id = user_b.id,
        filename = "test.pdf",
        filepath=str(file_path)
    )
    test_db.add(document_b)
    await test_db.commit()
    await test_db.refresh(document_b) 

    response = await client.delete(f"/documents/{document_b.id}", headers=headers_a)

    assert response.status_code == 404
    assert file_path.exists()

    result = await test_db.execute(
        select(Document).where(Document.id == document_b.id)
    )

    assert result.scalar_one_or_none() is not None




