from fastapi import FastAPI
from app.routers.auth import router as auth_router
from app.routers.user import router as user_router
from app.routers.documents import router as document_router
app = FastAPI()

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(document_router)

@app.get("/health")
async def index():
    return {"message":"app is up and running!"}

