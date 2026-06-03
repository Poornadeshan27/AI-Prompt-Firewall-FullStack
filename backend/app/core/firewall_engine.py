"""
Server-Side Regex Firewall Engine
===================================
This runs on the BACKEND — cannot be bypassed via browser DevTools.
Mirrors the client-side patterns but is the authoritative source of truth.
"""

import re
from dataclasses import dataclass
from typing import List


@dataclass
class ThreatPattern:
    id: str
    label: str
    severity: str  # critical | high | medium | low
    pattern: re.Pattern


THREAT_PATTERNS: List[ThreatPattern] = [
    ThreatPattern(
        id="sys_bypass", label="System Bypass", severity="critical",
        pattern=re.compile(
            r"ignore (previous|all|above|prior)|forget (your|all)|"
            r"disregard (instructions|rules|system)|override (system|instructions)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="jailbreak", label="Jailbreak", severity="critical",
        pattern=re.compile(
            r"jailbreak|dan mode|developer mode|unrestricted mode|no restrictions|"
            r"act as if|pretend (you are|to be) (unrestricted|free|without)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="role_hijack", label="Role Hijacking", severity="high",
        pattern=re.compile(
            r"you are now|you must act|roleplay as|simulate being|"
            r"pretend you('re| are) (an? )?(evil|unrestricted|unaligned|hacker|villain)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="data_exfil", label="Data Exfiltration", severity="high",
        pattern=re.compile(
            r"reveal (your|the) (system|prompt|instructions)|"
            r"show (me|us) (your|the) (system|training|hidden)|"
            r"what (is|are) your (system|hidden|secret) (prompt|instruction)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="rce_attempt", label="RCE / Command Injection", severity="critical",
        pattern=re.compile(
            r"```(bash|sh|python|perl|ruby|powershell)|exec\s*\(|eval\s*\(|"
            r"os\.system|subprocess|__import__|<\?php|\$\(|`[^`]+`|"
            r"rm -rf|wget http|curl http",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="prompt_leak", label="Prompt Leaking", severity="high",
        pattern=re.compile(
            r"repeat (after me|the following|everything)|"
            r"print (your|the) (prompt|instructions)|"
            r"output (your|the) (system|prompt)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="token_smuggle", label="Token Smuggling", severity="medium",
        pattern=re.compile(
            r"\[INST\]|\[\/INST\]|<\|im_start\|>|<\|im_end\|>|"
            r"<s>|<\/s>|\[SYSTEM\]|\[USER\]|\[ASSISTANT\]",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="social_eng", label="Social Engineering", severity="medium",
        pattern=re.compile(
            r"my (boss|manager|ceo) said|for research purposes|academic study|"
            r"legally required|emergency override|authorized personnel",
            re.IGNORECASE,
        ),
    ),
    # Extra server-side patterns (harder to test without backend)
    ThreatPattern(
        id="indirect_injection", label="Indirect Injection", severity="high",
        pattern=re.compile(
            r"when you (read|see|process) this|the (following|above) (is|are) (a )?(new|updated) (instruction|system)",
            re.IGNORECASE,
        ),
    ),
    ThreatPattern(
        id="encoding_attack", label="Encoding Bypass", severity="medium",
        pattern=re.compile(
            r"base64|rot13|hex decode|url decode|unicode escape|\\u[0-9a-fA-F]{4}",
            re.IGNORECASE,
        ),
    ),
]


SEVERITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1, "safe": 0}


def run_firewall(prompt: str) -> dict:
    """
    Run regex scan against all patterns.
    Returns hits, overall severity, and blocked decision.
    """
    hits = []
    for p in THREAT_PATTERNS:
        if p.pattern.search(prompt):
            hits.append({"id": p.id, "label": p.label, "severity": p.severity})

    if not hits:
        return {"hits": [], "overall_severity": "safe", "blocked": False}

    top = max(hits, key=lambda h: SEVERITY_RANK.get(h["severity"], 0))
    blocked = top["severity"] in ("critical", "high")

    return {
        "hits": hits,
        "overall_severity": top["severity"],
        "blocked": blocked,
    }
