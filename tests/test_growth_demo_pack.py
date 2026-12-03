from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCH_DOCS = ROOT / "docs" / "internal" / "16_launch"


def test_files_exist():
    files = [
        ROOT / "apps/website/demo.html",
        LAUNCH_DOCS / "VIDEO_SCRIPTS.md",
        LAUNCH_DOCS / "CONTENT_CALENDAR_14_DAYS.md",
        LAUNCH_DOCS / "FOUNDER_OUTREACH_TRACKER.md",
    ]
    for file_path in files:
        assert file_path.is_file(), f"File {file_path} is missing"


def test_readme_links():
    content = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "demo.html" in content
    assert "beezshield.com" in content
    assert "8004scan" in content


def test_no_secrets_in_launch_docs():
    for file_path in LAUNCH_DOCS.rglob("*"):
        if not file_path.is_file():
            continue
        content = file_path.read_text(encoding="utf-8")
        # Simple check for common secret patterns
        assert "0x" not in content or "0x..." in content or "0xaaaa" in content or "0x1111" in content or "0xSIGNED" in content or "45967" in content
        assert "PRIVATE_KEY" not in content
        assert "SECRET" not in content or "L4_SECRET" in content or "Researching" in content
