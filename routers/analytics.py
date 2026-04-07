from fastapi import APIRouter
from endpoints.analytics.analytics import analytics_module

router = APIRouter()
router.include_router(analytics_module)
