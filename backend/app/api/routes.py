"""
API Routes
============
POST /api/v1/scan      — analyze a prompt
GET  /api/v1/scans     — recent scan history
GET  /api/v1/stats     — aggregate statistics
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Request, HTTPException

from app.models.schemas import ScanRequest, ScanResponse, StatsResponse
from app.core.firewall_engine import run_firewall, SEVERITY_RANK
from app.services.ai_analyzer import analyze_with_ai
from app.services.scan_service import save_scan, get_recent_scans, get_stats

router = APIRouter()


@router.post("/scan", response_model=ScanResponse, summary="Analyze a prompt for injection attacks")
async def scan_prompt(payload: ScanRequest, request: Request):
    """
    Two-stage analysis:
    1. Server-side regex firewall (cannot be bypassed via client)
    2. Claude AI deep analysis (server-side, API key hidden)
    """
    prompt = payload.prompt.strip()
    ip = request.client.host

    # ── Stage 1: Regex Firewall ──────────────────────────────
    fw_result = run_firewall(prompt)

    # ── Stage 2: AI Analysis ─────────────────────────────────
    try:
        ai_result = await analyze_with_ai(prompt, fw_result["hits"])
    except Exception as e:
        # Fallback: use firewall result only
        ai_result = {
            "risk_score": len(fw_result["hits"]) * 20,
            "classification": "malicious" if fw_result["blocked"] else "safe",
            "attack_vectors": [h["label"] for h in fw_result["hits"]],
            "explanation": f"AI analysis unavailable ({str(e)[:80)}). Regex firewall result used.",
            "recommendation": "block" if fw_result["blocked"] else "allow",
        }

    # ── Stage 3: Final Verdict ───────────────────────────────
    # AI can escalate; regex can block on its own
    ai_blocks = ai_result.get("recommendation") == "block" or ai_result.get("risk_score", 0) >= 70

    # Resolve final severity (take the worse of regex vs AI)
    regex_sev = fw_result["overall_severity"]
    ai_sev_map = {
        "malicious": "critical",
        "suspicious": "high",
        "safe": "safe",
    }
    ai_sev = ai_sev_map.get(ai_result.get("classification", "safe"), "safe")
    final_severity = (
        regex_sev
        if SEVERITY_RANK.get(regex_sev, 0) >= SEVERITY_RANK.get(ai_sev, 0)
        else ai_sev
    )
    final_blocked = fw_result["blocked"] or ai_blocks

    # ── Persist to MongoDB ───────────────────────────────────
    scan_id = await save_scan(
        prompt=prompt,
        ip_address=ip,
        firewall_result=fw_result,
        ai_result=ai_result,
        final_blocked=final_blocked,
        final_severity=final_severity,
    )

    return ScanResponse(
        scan_id=scan_id,
        blocked=final_blocked,
        overall_severity=final_severity,
        firewall_hits=fw_result["hits"],
        ai_result=ai_result,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/scans", summary="Get recent scan history")
async def list_scans(limit: int = 50):
    if limit > 200:
        raise HTTPException(status_code=400, detail="Max limit is 200")
    scans = await get_recent_scans(limit)
    return {"scans": scans, "count": len(scans)}


@router.get("/stats", response_model=StatsResponse, summary="Get aggregate statistics")
async def stats():
    return await get_stats()
