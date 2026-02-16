"""
Model Evaluation Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx

from app.dependencies import get_db
from app.auth import get_current_user

router = APIRouter()

@router.get("/metrics")
async def get_model_metrics(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get latest model evaluation metrics"""
    result = db.execute("""
        SELECT model_name, model_version, evaluation_date,
               precision_score, recall_score, f1_score, roc_auc_score
        FROM model_evaluations
        ORDER BY evaluation_date DESC
        LIMIT 10
    """).fetchall()
    
    return {"evaluations": result}

@router.post("/compare")
async def compare_models(
    current_user = Depends(get_current_user)
):
    """Compare different model architectures"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://evaluation:8000/compare",
            timeout=10.0
        )
        return response.json()
