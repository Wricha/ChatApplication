from fastapi import APIRouter
from endpoints.chat.chat import chat_module

router = APIRouter()
router.include_router(chat_module)
