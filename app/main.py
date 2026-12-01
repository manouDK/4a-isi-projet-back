from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import menus, system, products, closure, auth, users, orders

app = FastAPI(
    title="Pol-eat-heck API",
    version="0.1.0",
    description="API de Pol-eat-heck : menus et réservations",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(menus.router, prefix="/api")
app.include_router(closure.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(orders.router, prefix="/api")