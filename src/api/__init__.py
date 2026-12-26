"""Package for FastAPI.

Contains the entry point for FastAPI.
"""

import fastapi
from fastapi.middleware.cors import CORSMiddleware

from . import main

TITLE = "FastAPI for hello world"
DESCRIPTION = "Multiply two numbers in FastAPI"
DEBUG = "WARNING"

# Initialize FastAPI
app = fastapi.FastAPI(
    title=TITLE,
    description=DESCRIPTION,
    debug=DEBUG,
)

app.include_router(main.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", name="redirect", include_in_schema=False)
async def redirect_root() -> fastapi.responses.Response:
    """Redirect when the root path is contacted."""
    return fastapi.responses.Response("Hello, world!", media_type="text/plain")


@app.get("/two-numbers", name="two-numbers")
async def one_input() -> fastapi.responses.Response:
    """Response content is two numbers."""
    return fastapi.responses.JSONResponse(content={"x": 5.3, "y": 7.9})


@app.get("/identity", name="identity")
async def identity(value: float) -> fastapi.responses.Response:
    """Response content is one number: same as the input."""
    return fastapi.responses.JSONResponse(content={"value": value})


@app.get("/multiply", name="multiply")
async def multiply(x: float, y: float, factor: float) -> fastapi.responses.Response:
    """Route to multiply two numbers by a factor."""
    return fastapi.responses.JSONResponse(
        content={"x_multiplied": x * factor, "y_multiplied": y * factor}
    )
