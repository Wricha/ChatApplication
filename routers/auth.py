from fastapi import APIRouter
from endpoints.auth.auth import auth_module

router = APIRouter()
router.include_router(auth_module)
