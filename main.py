from fastapi import FastAPI
from model import AnalyzeRequest
from ai_analyzer import analyze_script
from database import SessionLocal, ContentAnalysis
from fastapi.middleware.cors import CORSMiddleware
import traceback

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    print("Request received")
    try:
        result = analyze_script(request.script)
        print("Got result successfully")
        
        # Clean, simple return - all basic Python types
        response = {
            "success": True,
            "id": result["id"],
            "hook_score": result["scores"]["hook_score"],
            "curiosity_score": result["scores"]["curiosity_score"],
            "emotional_impact_score": result["scores"]["emotional_impact_score"],
            "retention_score": result["scores"]["retention_score"],
            "virality_score": result["scores"]["virality_score"],
            "hook_suggestions": result["hook_suggestions"],
            "weakness_explanation": result["weakness_explanation"]
        }
        print("Returning response:", response)
        return response
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e), "success": False}

@app.get("/history")
def get_history():
    db = SessionLocal()
    data = db.query(ContentAnalysis).all()
    
    result = [
        {
            "id": item.id,
            "content": item.content,
            "hook_score": item.hook_score,
            "curiosity_score": item.curiosity_score,
            "emotional_impact_score": item.emotional_impact_score,
            "retention_score": item.retention_score,
            "virality_score": item.virality_score
        }
        for item in data
    ]
    
    db.close()
    return result

@app.get("/dashboard")
def dashboard():
    db = SessionLocal()
    analyses = db.query(ContentAnalysis).all()
    db.close()

    if not analyses:
        return {"message": "No data"}

    total = len(analyses)
    
    return {
        "total_reels": total,
        "avg_hook_score": sum(x.hook_score for x in analyses) / total,
        "avg_curiosity_score": sum(x.curiosity_score for x in analyses) / total,
        "avg_emotional_score": sum(x.emotional_impact_score for x in analyses) / total,
        "avg_retention_score": sum(x.retention_score for x in analyses) / total,
        "avg_virality_score": sum(x.virality_score for x in analyses) / total,
    }

@app.get("/top-reels")
def top_reels():
    db = SessionLocal()
    reels = (
        db.query(ContentAnalysis)
        .order_by(ContentAnalysis.virality_score.desc())
        .limit(5)
        .all()
    )
    
    result = [
        {
            "id": reel.id,
            "content": reel.content,
            "virality_score": reel.virality_score
        }
        for reel in reels
    ]
    
    db.close()
    return result