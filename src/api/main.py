"""Module for FastAPI."""

import fastapi

router = fastapi.APIRouter()


@router.get("/multiply-router", name="multiply with router with get")
async def multiply_router(
    x: float, y: float, factor: float
) -> fastapi.responses.Response:
    """Route to multiply two numbers by a factor."""
    return fastapi.responses.JSONResponse(
        content={"x_multiplied": x * factor, "y_multiplied": y * factor}
    )


@router.post("/multiply-router-post", name="multiply with router with post")
async def multiply_router_post(
    x: float, y: float, factor: float
) -> fastapi.responses.Response:
    """Route to multiply two numbers by a factor."""
    return fastapi.responses.JSONResponse(
        content={"x_multiplied": x * factor, "y_multiplied": y * factor}
    )
