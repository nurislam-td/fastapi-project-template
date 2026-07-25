from fastapi import APIRouter

from features.incidents.api import router as incidents_router
from shared.features.auth.api import router as auth_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(incidents_router)
