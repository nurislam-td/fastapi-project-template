from fastapi import APIRouter

from .v1 import router as v1

router = APIRouter(prefix="/incidents", tags=["Incidents"])
router.include_router(v1)
