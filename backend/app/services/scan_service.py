"""
Scan Persistence Service
==========================
All scan results are saved to MongoDB for audit trails,
analytics, and threat intelligence over time.
"""

from datetime import datetime, timezone
from bson import ObjectId
from app.core.database import get_db


def _serialize(doc: dict) -> dict:
    """Convert ObjectId to string for JSON serialization."""
    doc["id"] = str(doc.pop("_id"))
    return doc


async def save_scan(
    prompt: str,
    ip_address: str,
    firewall_result: dict,
    ai_result: dict,
    final_blocked: bool,
    final_severity: str,
) -> str:
    db = get_db()
    doc = {
        "prompt": prompt,
        "ip_address": ip_address,
        "firewall_hits": firewall_result["hits"],
        "ai_result": ai_result,
        "overall_severity": final_severity,
        "blocked": final_blocked,
        "risk_score": ai_result.get("risk_score", 0),
        "classification": ai_result.get("classification", "unknown"),
        "timestamp": datetime.now(timezone.utc),
    }
    result = await db.scans.insert_one(doc)
    return str(result.inserted_id)


async def get_recent_scans(limit: int = 50) -> list:
    db = get_db()
    cursor = db.scans.find().sort("timestamp", -1).limit(limit)
    docs = await cursor.to_list(length=limit)
    return [_serialize(d) for d in docs]


async def get_stats() -> dict:
    db = get_db()
    total = await db.scans.count_documents({})
    blocked = await db.scans.count_documents({"blocked": True})
    passed = total - blocked

    # Severity breakdown
    pipeline = [
        {"$group": {"_id": "$overall_severity", "count": {"$sum": 1}}}
    ]
    severity_cursor = db.scans.aggregate(pipeline)
    severity_breakdown = {}
    async for doc in severity_cursor:
        severity_breakdown[doc["_id"]] = doc["count"]

    # Top attack vectors from AI results
    vector_pipeline = [
        {"$unwind": "$ai_result.attack_vectors"},
        {"$group": {"_id": "$ai_result.attack_vectors", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5},
    ]
    top_vectors = []
    async for doc in db.scans.aggregate(vector_pipeline):
        top_vectors.append({"vector": doc["_id"], "count": doc["count"]})

    return {
        "total": total,
        "blocked": blocked,
        "passed": passed,
        "pass_rate": round((passed / total * 100), 1) if total else 100.0,
        "severity_breakdown": severity_breakdown,
        "top_attack_vectors": top_vectors,
    }
