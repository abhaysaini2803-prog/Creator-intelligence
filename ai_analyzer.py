import os
import json
import re
from datetime import datetime

from groq import Groq
from dotenv import load_dotenv
from database import SessionLocal, ContentAnalysis
from model import ScoresModel, AnalysisResponse

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are an expert short-form content strategist.

Analyze the content and score:

- Hook Score (1-10)
- Curiosity Score (1-10)
- Emotional Impact Score (1-10)
- Retention Score (1-10)
- Virality Score (1-10)

Return ONLY valid JSON.

Always include all 5 scores.
Return JSON only.
"""

def build_prompt(script: str) -> str:
    return f"""
Analyze this Instagram Reel script.

Return ONLY JSON:

{{
  "scores": {{
    "hook_score": 1,
    "curiosity_score": 1,
    "emotional_impact_score": 1,
    "retention_score": 1,
    "virality_score": 1
  }},
  "hook_suggestions": [
    "suggestion 1",
    "suggestion 2",
    "suggestion 3"
  ],
  "weakness_explanation": "explanation"
}}

Script:
{script}
"""

def extract_json(text: str) -> dict:
    try:
        return json.loads(text)
    except:
        pass

    cleaned = re.sub(r"```(?:json)?", "", text).strip()

    try:
        return json.loads(cleaned)
    except:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)

    if match:
        return json.loads(match.group())

    raise ValueError("Could not extract JSON")

def analyze_script(script: str):
    print("🔄 Calling Groq API with 30s timeout...")
    
    try:
        # ← TIMEOUT FIX: Add timeout parameter
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_prompt(script)}
            ],
            temperature=0,
            timeout=30  # ← THIS FIXES THE HANGING ISSUE
        )
        print("✅ Groq API responded successfully")
        
    except TimeoutError:
        print("❌ Groq API timeout (30s)")
        raise Exception("Groq API took too long to respond. Try again.")
    except Exception as e:
        print(f"❌ Groq API error: {str(e)}")
        raise

    raw = response.choices[0].message.content
    print("\nRAW RESPONSE:")
    print(raw)
    print("\n")

    data = extract_json(raw)
    print("✅ JSON extracted successfully")
    print(data["scores"])

    db = SessionLocal()

    analysis = ContentAnalysis(
        content=script,
        platform="instagram",
        content_type="reel",
        topic="unknown",
        created_at=str(datetime.now()),
        hook_score=data["scores"]["hook_score"],
        curiosity_score=data["scores"]["curiosity_score"],
        emotional_impact_score=data["scores"]["emotional_impact_score"],
        retention_score=data["scores"].get("retention_score", 0),
        virality_score=data["scores"].get("virality_score", 0),
        weakness_explanation=data["weakness_explanation"]
    )

    try:
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        print("✅ SAVED TO DATABASE SUCCESSFULLY")
        
        # Return clean dict
        return {
            "id": analysis.id,
            "scores": {
                "hook_score": analysis.hook_score,
                "curiosity_score": analysis.curiosity_score,
                "emotional_impact_score": analysis.emotional_impact_score,
                "retention_score": analysis.retention_score,
                "virality_score": analysis.virality_score
            },
            "hook_suggestions": data["hook_suggestions"],
            "weakness_explanation": analysis.weakness_explanation
        }
        
    except Exception as e:
        print("❌ DATABASE ERROR:")
        print(e)
        db.rollback()
        raise
        
    finally:
        db.close()