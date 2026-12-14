from fastapi import FastAPI

from backend.routers import subscribers, accounts, requests

app = FastAPI(
    title="Langate API",
    description="Тестова система обліку абонентів ТОВ Langate",
    version="1.0.0"
)

app.include_router(subscribers.router)
app.include_router(accounts.router)
app.include_router(requests.router)


@app.get("/")
def root():
    return {
        "message": "Langate API працює",
        "status": "online"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
