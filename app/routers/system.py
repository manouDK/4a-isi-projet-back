from fastapi import APIRouter

router = APIRouter(tags=["Système"])


@router.get("/health", summary="Vérification")
def health():
    
    return {"status": "ok", "version": "0.1.0"}