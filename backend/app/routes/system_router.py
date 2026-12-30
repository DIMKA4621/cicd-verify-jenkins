from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy.exc import SQLAlchemyError

system_router = APIRouter(tags=["system"])


@system_router.get("/health")
async def health(request: Request) -> dict[str, str]:
    try:
        await request.app.state.database.ping()
    except (SQLAlchemyError, OSError) as error:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Database is unavailable"
        ) from error
    return {"status": "ok"}


@system_router.get("/version")
async def version(request: Request) -> dict[str, str]:
    return {"version": request.app.state.settings.app_version}
