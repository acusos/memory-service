from fastapi import FastAPI
from app.api.conversation_recorder import router
from app.database.session import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router, prefix="/api", tags=["conversation"])
