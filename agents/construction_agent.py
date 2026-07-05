"""Construction Progress Verification Agent — validates site progress via images."""
import json
from models.schemas import ConstructionProgress


CONSTRUCTION_STAGES = [
    ("excavation", 5),
    ("foundation", 15),
    ("plinth", 25),
    ("superstructure", 50),
    ("roof_slab", 65),
    ("brickwork", 75),
    ("plastering", 85),
    ("finishing", 95),
    ("completed", 100),
]


def analyze_site_image(image_path: str) -> dict:
    """Analyze construction site image to determine progress stage."""
    from utils.llm import ask_llm_with_image
    prompt = """Analyze this construction site image and determine:
1. Current construction stage (excavation/foundation/plinth/superstructure/roof_slab/brickwork/plastering/finishing/completed)
2. Estimated completion percentage (0-100)
3. Are construction materials visible on site?
4. Does the image appear genuine (not stock photo)?
5. Any signs of inactivity or abandoned construction?

Return JSON: {"stage": str, "percentage": int, "materials_visible": bool, "genuine_image": bool, "active_site": bool, "observations": str}"""
    
    result = ask_llm_with_image(prompt, image_path)
    try:
        return json.loads(result)
    except Exception:
        return {"stage": "unknown", "percentage": 0, "genuine_image": False}


def verify_construction_progress(claimed_stage: str, images: list[str]) -> dict:
    """Compare claimed construction progress with image evidence."""
    if not images:
        return {
            "verified": False,
            "flags": ["No site images provided"],
            "risk_score": 70,
            "progress": None,
        }

    analyses = [analyze_site_image(img) for img in images]
    avg_percentage = sum(a.get("percentage", 0) for a in analyses) // max(len(analyses), 1)

    # Find claimed percentage
    claimed_pct = 0
    for stage, pct in CONSTRUCTION_STAGES:
        if stage == claimed_stage.lower().replace(" ", "_"):
            claimed_pct = pct
            break

    # Check mismatch
    mismatch = abs(claimed_pct - avg_percentage)
    flags = []
    risk_score = 0

    if mismatch > 30:
        flags.append(f"Major mismatch: claimed {claimed_stage} ({claimed_pct}%) but images show ~{avg_percentage}%")
        risk_score += 50
    elif mismatch > 15:
        flags.append(f"Minor mismatch: claimed {claimed_pct}%, images suggest {avg_percentage}%")
        risk_score += 20

    # Check image authenticity
    fake_images = [a for a in analyses if not a.get("genuine_image", True)]
    if fake_images:
        flags.append(f"{len(fake_images)} image(s) may not be genuine site photos")
        risk_score += 30

    return {
        "claimed_stage": claimed_stage,
        "claimed_percentage": claimed_pct,
        "verified_percentage": avg_percentage,
        "match": mismatch <= 15,
        "risk_score": min(risk_score, 100),
        "flags": flags,
        "image_analyses": analyses,
    }
