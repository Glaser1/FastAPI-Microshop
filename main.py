from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI, APIRouter

from items_views import router as items_router
from users.views import router as users_router
from api_v1.products.views import router as products_router
from api_v1.demo_auth.views import router as demo_auth_router
from api_v1.demo_auth.demo_jwt_auth import router as demo_jwt_auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


root_router = APIRouter(prefix="/api/v1")
demo_auth_router.include_router(demo_jwt_auth_router)
app = FastAPI(lifespan=lifespan)

root_router.include_router(items_router)
root_router.include_router(users_router)
root_router.include_router(products_router)
root_router.include_router(demo_auth_router)
app.include_router(root_router)


@app.get("/")
def hello_index():
    return {"message": "Hello, index!"}


@app.get("/hello/")
def hello(name: str = "World!"):
    name = name.strip().title()
    return {"message": f"Hello, {name}"}


@app.post("/calc/add/")
def add(a: int, b: int):
    return {"a": a, "b": b, "result": a + b}


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
