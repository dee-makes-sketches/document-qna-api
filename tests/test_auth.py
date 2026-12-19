import pytest
import asyncio

#register
@pytest.mark.asyncio
async def test_register_user(client):
    payload = {
        "email": "test@gmail.com",
        "password": "password123"
    }

    response = await client.post(
        "/auth/register",
        json=payload
    )

    assert response.status_code == 201

#duplicate registration with same email
@pytest.mark.asyncio
async def test_duplicate_registration(client):
    payload = {
        "email": "test@gmail.com",
        "password": "password123"
    }

    await client.post("/auth/register", json=payload)

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 409

#login check
@pytest.mark.asyncio
async def test_login_user(client):
    payload = {
        "email": "login@gmail.com",
        "password": "password123"
    }

    await client.post("/auth/register", json=payload)

    response = await client.post("/auth/login", json=payload)

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

#invalid credentials
@pytest.mark.asyncio
async def test_invalid_login(client):
    payload = {
        "email": "login@gmail.com",
        "password": "wrongpassword"
    }

    response = await client.post("/auth/login", json=payload)

    assert response.status_code == 401

#checking race condition 
import asyncio
import pytest

@pytest.mark.asyncio
async def test_concurrent_registration(client):
    payload = {
        "email": "race@example.com",
        "password": "password123"
    }

    responses = await asyncio.gather(
        client.post("/auth/register", json=payload),
        client.post("/auth/register", json=payload)
    )

    status_codes = sorted(
        response.status_code for response in responses
    )

    assert status_codes == [201, 409]