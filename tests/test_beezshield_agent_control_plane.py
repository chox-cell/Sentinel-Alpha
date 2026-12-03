"""BeezShield Agent Action Control Plane strategy doc — required primitives and claim boundaries."""

from pathlib import Path

DOC = Path("docs/internal/00_project/BEEZSHIELD_AGENT_CONTROL_PLANE.md")

_REQUIRED_TERMS = [
    "Agent Action Control Plane",
    "Sentinel Reason",
    "Trust Receipt",
    "Payment Guardrail",
    "Agent Policy Firewall",
    "Control Room",
]

_TODAY_MARKERS = [
    "x402 risk-score",
    "bazaar",
    "trust receipt pilot checkout v0",
]

_ROADMAP_MARKERS = [
    "receipt issue/fetch",
    "policy firewall",
    "control room",
]

_BOUNDARY_MARKERS = [
    "not a security guarantee",
    "not execution-quality proof",
    "not official agentkit",
    "coinbase",
    "base partnership",
]


def test_control_plane_doc_exists():
    assert DOC.is_file()


def test_control_plane_required_primitives():
    text = DOC.read_text(encoding="utf-8")
    for term in _REQUIRED_TERMS:
        assert term in text, f"missing required term: {term!r}"


def test_control_plane_today_vs_roadmap():
    low = DOC.read_text(encoding="utf-8").lower()
    for marker in _TODAY_MARKERS:
        assert marker in low, f"missing today marker: {marker!r}"
    for marker in _ROADMAP_MARKERS:
        assert marker in low, f"missing roadmap marker: {marker!r}"


def test_control_plane_claim_boundaries():
    low = DOC.read_text(encoding="utf-8").lower()
    for marker in _BOUNDARY_MARKERS:
        assert marker in low, f"missing claim boundary: {marker!r}"
