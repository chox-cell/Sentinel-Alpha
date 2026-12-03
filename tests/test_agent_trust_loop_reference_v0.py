"""Agent Trust Loop Reference v0 — composability research doc and claim boundaries."""

from pathlib import Path

DOC = Path("docs/internal/17_growth/AGENT_TRUST_LOOP_REFERENCE_V0.md")
ROADMAP = Path("docs/internal/00_project/SENTINEL_ALPHA_ROADMAP_TRACKER.md")

_REQUIRED_LAYERS = [
    "AURA",
    "optional reputation axis",
    "Sentinel",
    "pre-execution decision",
    "Nobulex-style",
    "canonical receipt binding",
    "AgentKit-style",
    "execution layer",
    "Mycelium-style",
    "post-action trail",
    "Trust Receipt v0",
]

_BOUNDARY_MARKERS = [
    "no official partnership",
    "no endorsement",
    "no standard claim",
    "no security guarantee",
    "not verified integration",
    "composability research",
]

_FORBIDDEN_CLAIMS = [
    "official integration",
    "official partnership",
    "formal standard",
    "certified",
    "endorsed",
]


def test_v0_doc_exists():
    assert DOC.is_file()


def test_v0_doc_includes_required_layers():
    text = DOC.read_text(encoding="utf-8")
    low = text.lower()
    for marker in _REQUIRED_LAYERS:
        assert marker.lower() in low, f"missing layer marker: {marker!r}"


def test_v0_doc_claim_boundaries():
    low = DOC.read_text(encoding="utf-8").lower()
    for marker in _BOUNDARY_MARKERS:
        assert marker in low, f"missing claim boundary: {marker!r}"


def test_v0_doc_nobulex_is_placeholder_only():
    low = DOC.read_text(encoding="utf-8").lower()
    assert "placeholder" in low
    assert "nobulex" in low
    assert "no nobulex partnership" in low or "no nobulex" in low


def test_roadmap_lists_v0_as_composability_research_not_verified_integration():
    text = ROADMAP.read_text(encoding="utf-8")
    low = text.lower()
    assert "agent trust loop reference v0" in low
    assert "composability research" in low
    assert "not verified integration" in low


def test_v0_action_ref_boundary_markers_present():
    low = DOC.read_text(encoding="utf-8").lower()
    required = [
        "action_ref",
        "reference-only",
        "immutable",
        "quality verdict",
        "separate event",
        "composability research",
        "action-ref.md",
        "examples/conformance",
    ]
    for marker in required:
        assert marker in low, f"missing action_ref boundary marker: {marker!r}"


def test_v0_action_ref_boundary_forbidden_claims_absent():
    low = DOC.read_text(encoding="utf-8").lower()
    lines = [line.strip() for line in low.splitlines()]
    for phrase in _FORBIDDEN_CLAIMS:
        for line in lines:
            if phrase in line and "no " not in line and "not " not in line:
                raise AssertionError(f"forbidden positive claim found: {phrase!r} in {line!r}")
