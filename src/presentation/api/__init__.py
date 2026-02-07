"""API routers"""

from fastapi import APIRouter
from .admin import router as admin_router
from .auth import router as auth_router
from .users import router as users_router
from .tables import router as tables_router
from .tables_available import router as tables_available_router
from .bookings import router as bookings_router


api_router = APIRouter()

# Include all routers
api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(tables_router, prefix="/tables", tags=["tables"])
api_router.include_router(tables_available_router, prefix="/tables", tags=["available tables"])
api_router.include_router(bookings_router, prefix="/bookings", tags=["bookings"])

# Include admin router
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])
