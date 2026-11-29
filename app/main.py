from fastapi import FastAPI

from app.routers import system, products

app = FastAPI(
    title="Pol-eat-heck API",
    version="0.1.0",
    description="API de Pol-eat-heck : menus et réservations",
)


app.include_router(system.router, prefix="/api")
app.include_router(products.router, prefix="/api")