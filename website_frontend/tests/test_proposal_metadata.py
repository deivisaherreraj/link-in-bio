"""Validate the shared scalar proposal contract without a YAML dependency.

This is a structural check. An evidence reference does not itself prove that
an approval was granted, a commit integrated, or an acceptance test executed.
"""

import datetime as dt
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROPOSALS = ROOT / "docs" / "proposals"
KEYS = {
    "id",
    "title",
    "kind",
    "status",
    "created_at",
    "updated_at",
    "reviewed_by",
    "reviewed_at",
    "base_commit",
    "implementation_pr",
    "implementation_commit",
    "verification",
}
KINDS = {"radar", "improvement", "test", "architecture"}
STATUSES = {
    "proposed",
    "reviewed",
    "accepted",
    "in_progress",
    "implemented",
    "verified",
    "deferred",
    "rejected",
    "superseded",
}
REVIEWED_STATES = {"reviewed", "accepted", "in_progress", "implemented", "verified"}
NAME = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.es\.md")
SHA = re.compile(r"[0-9a-f]{40}")
VERIFICATION = re.compile(r"(?:passed|failed|blocked): \S[^\r\n\t]*")
Metadata = dict[str, str | None]


def metadata(text: str) -> Metadata:
    """Accept only quoted JSON strings (YAML subset), bare enums, and null."""
    match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", text)
    if match is None:
        raise ValueError("missing YAML front matter")
    data: Metadata = {}
    for line in match.group(1).splitlines():
        field = re.fullmatch(r"([a-z_]+): (.+)", line)
        if field is None:
            raise ValueError("expected one scalar per line")
        key, raw = field.groups()
        if key in data:
            raise ValueError(f"duplicate key: {key}")
        value: str | None
        if raw == "null":
            value = None
        elif key in {"kind", "status"} and re.fullmatch(r"[a-z_]+", raw):
            value = raw
        elif raw.startswith('"'):
            parsed = json.loads(raw)
            if (
                not isinstance(parsed, str)
                or not parsed.strip()
                or any(char in parsed for char in "\r\n\t")
            ):
                raise ValueError(f"{key} must be a nonempty single-line string")
            value = parsed
        else:
            raise ValueError(f"{key} must use a quoted string or null")
        data[key] = value
    if data.keys() != KEYS:
        raise ValueError(f"missing or unexpected fields: {data.keys() ^ KEYS}")
    return data


def iso_date(value: str | None) -> dt.date:
    if value is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("expected YYYY-MM-DD")
    return dt.date.fromisoformat(value)


def validate(data: Metadata, filename: str, ids: set[str]) -> None:
    if not NAME.fullmatch(filename):
        raise ValueError("invalid proposal filename")
    proposal_id = data["id"]
    if not proposal_id or "YYYY-MM-DD" in proposal_id or proposal_id in ids:
        raise ValueError("missing, placeholder or duplicate ID")
    if not data["title"]:
        raise ValueError("title is required")
    if data["kind"] not in KINDS or data["status"] not in STATUSES:
        raise ValueError("unknown kind or status")
    created, updated = iso_date(data["created_at"]), iso_date(data["updated_at"])
    if updated < created or created.isoformat() != filename[:10]:
        raise ValueError("creation/update date or filename mismatch")
    if data["reviewed_at"] is not None:
        reviewed = iso_date(data["reviewed_at"])
        if not created <= reviewed <= updated:
            raise ValueError("review date outside proposal lifetime")
    if bool(data["reviewed_by"]) != bool(data["reviewed_at"]):
        raise ValueError("reviewer and review date must be recorded together")
    if data["status"] in REVIEWED_STATES and not data["reviewed_by"]:
        raise ValueError("review evidence required")
    if data["base_commit"] is None:
        raise ValueError("full base SHA required")
    for key in ("base_commit", "implementation_commit"):
        commit = data[key]
        if commit is not None and not SHA.fullmatch(commit):
            raise ValueError(f"{key} must be a full SHA")
    verification = data["verification"]
    if verification is not None and not VERIFICATION.fullmatch(verification):
        raise ValueError("verification requires an outcome and evidence reference")
    if data["status"] == "implemented" and not (
        data["implementation_pr"] or data["implementation_commit"]
    ):
        raise ValueError("implemented needs evidence")
    if data["status"] == "verified" and not (
        data["implementation_commit"]
        and verification
        and verification.startswith("passed: ")
    ):
        raise ValueError("verified needs integrated commit and passed test evidence")
    ids.add(proposal_id)


def validate_index(source: str, entries: dict[str, tuple[str, str]]) -> None:
    heading = re.search(r"(?m)^## Índice$", source)
    if heading is None:
        raise ValueError("missing proposal index")
    section = re.split(r"(?m)^## ", source[heading.end() :], maxsplit=1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    if rows[:2] != ["| ID | Propuesta |", "| --- | --- |"]:
        raise ValueError("index must not duplicate status")
    indexed: dict[str, tuple[str, str]] = {}
    for row in rows[2:]:
        match = re.fullmatch(r"\| ([^|]+) \| \[([^\n]+)\]\(([^)]+)\) \|", row)
        if match is None:
            raise ValueError(f"invalid index row: {row}")
        proposal_id, title, filename = match.groups()
        if filename in indexed:
            raise ValueError(f"duplicate indexed file: {filename}")
        indexed[filename] = (proposal_id, title)
    if indexed != entries:
        raise ValueError("index must cover every proposal exactly once")


def test_real_proposals_and_index() -> None:
    ids: set[str] = set()
    entries: dict[str, tuple[str, str]] = {}
    for path in sorted(PROPOSALS.glob("*.md")):
        if path.name in {"README.md", "TEMPLATE.es.md"}:
            continue
        data = metadata(path.read_text(encoding="utf-8"))
        validate(data, path.name, ids)
        proposal_id, title = data["id"], data["title"]
        assert proposal_id is not None and title is not None
        entries[path.name] = (proposal_id, title)

    validate_index((PROPOSALS / "README.md").read_text(encoding="utf-8"), entries)


@pytest.mark.parametrize(
    "replacement",
    [
        "| TEST-OTHER | [Fixture](2026-12-30-fixture.es.md) |",
        "| TEST-FIXTURE | [Fixture](2026-12-30-missing.es.md) |",
        "| TEST-FIXTURE | [Wrong title](2026-12-30-fixture.es.md) |",
        "",
        "| TEST-FIXTURE | [Fixture](2026-12-30-fixture.es.md) | proposed |",
    ],
)
def test_reject_incomplete_or_stale_index(replacement: str) -> None:
    entries = {"2026-12-30-fixture.es.md": ("TEST-FIXTURE", "Fixture")}
    source = (
        "## Índice\n\n| ID | Propuesta |\n| --- | --- |\n"
        "| TEST-FIXTURE | [Fixture](2026-12-30-fixture.es.md) |\n"
    )
    validate_index(source, entries)
    row = "| TEST-FIXTURE | [Fixture](2026-12-30-fixture.es.md) |"
    with pytest.raises(ValueError):
        validate_index(source.replace(row, replacement), entries)
    with pytest.raises(ValueError):
        validate_index(source + row + "\n", entries)
    with pytest.raises(ValueError):
        validate_index(
            source.replace("| ID | Propuesta |", "| ID | Propuesta | Estado |"),
            entries,
        )


def test_skill_packaging() -> None:
    """Check packaging only, not compliance by an actual CLI model."""
    skill = ROOT / ".agents" / "skills" / "proposal-workflow"
    source = (skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", source)
    assert match is not None
    header = match.group(1)
    assert re.search(r"(?m)^name: proposal-workflow$", header)
    description = re.search(r"(?m)^description: (.+)$", header)
    assert description is not None
    value = json.loads(description.group(1))
    assert isinstance(value, str) and 0 < len(value.strip()) <= 1024
    assert not re.search(r"(?m)^allowed-tools:", header)
    references = set(re.findall(r"\]\((references/[a-z-]+\.md)\)", source))
    assert references == {
        "references/lifecycle.md",
        "references/review-checklist.md",
        "references/examples.md",
    }
    for reference in references:
        assert (skill / reference).read_text(encoding="utf-8").strip()
    assert len(source.splitlines()) <= 500


def test_template_is_a_placeholder_not_a_real_proposal() -> None:
    data = metadata((PROPOSALS / "TEMPLATE.es.md").read_text(encoding="utf-8"))
    assert data["status"] == "proposed"
    assert data["created_at"] == data["updated_at"] == "YYYY-MM-DD"
    for key in (
        "reviewed_by",
        "reviewed_at",
        "base_commit",
        "implementation_pr",
        "implementation_commit",
        "verification",
    ):
        assert data[key] is None


@pytest.fixture
def source() -> str:
    return (
        (PROPOSALS / "TEMPLATE.es.md")
        .read_text(encoding="utf-8")
        .replace("YYYY-MM-DD", "2026-12-30")
        .replace("base_commit: null", f'base_commit: "{"a" * 40}"')
    )


FILENAME = "2026-12-30-fixture.es.md"


@pytest.mark.parametrize(
    ("changes", "valid"),
    [
        ({}, True),
        ({"status": "reviewed"}, False),
        ({"status": "accepted"}, False),
        ({"status": "in_progress"}, False),
        ({"base_commit": None}, False),
        ({"base_commit": "abc1234"}, False),
        ({"created_at": "2026-12-29"}, False),
        ({"updated_at": "2026-12-29"}, False),
        ({"created_at": "2026-02-30"}, False),
        ({"reviewed_by": "agent"}, False),
        ({"reviewed_at": "2026-12-30"}, False),
        ({"reviewed_by": "agent", "reviewed_at": "2026-12-29"}, False),
        ({"reviewed_by": "agent", "reviewed_at": "2026-12-31"}, False),
        ({"verification": "passed: "}, False),
        ({"verification": "success: CI"}, False),
        ({"verification": "failed: CI"}, True),
        ({"verification": "blocked: no runner"}, True),
    ],
)
def test_validate_metadata(source: str, changes: Metadata, valid: bool) -> None:
    data = metadata(source) | changes
    if valid:
        validate(data, FILENAME, set())
    else:
        with pytest.raises(ValueError):
            validate(data, FILENAME, set())


@pytest.mark.parametrize(
    ("status", "commit", "pr", "verification", "valid"),
    [
        ("reviewed", None, None, None, True),
        ("accepted", None, None, None, True),
        ("in_progress", None, None, None, True),
        ("implemented", None, None, None, False),
        ("implemented", None, "https://example.invalid/pr/1", None, True),
        ("implemented", "b" * 40, None, "failed: check", True),
        ("verified", None, "https://example.invalid/pr/1", "passed: CI", False),
        ("verified", "b" * 40, None, None, False),
        ("verified", "b" * 40, None, "failed: check", False),
        ("verified", "b" * 40, None, "blocked: runner", False),
        ("verified", "b" * 40, None, "passed: CI and acceptance log", True),
    ],
)
def test_review_and_implementation_evidence(
    source: str,
    status: str,
    commit: str | None,
    pr: str | None,
    verification: str | None,
    valid: bool,
) -> None:
    data = metadata(source) | {
        "status": status,
        "reviewed_by": "fixture agent",
        "reviewed_at": "2026-12-30",
        "implementation_pr": pr,
        "implementation_commit": commit,
        "verification": verification,
    }
    if valid:
        validate(data, FILENAME, set())
    else:
        with pytest.raises(ValueError):
            validate(data, FILENAME, set())


@pytest.mark.parametrize(
    "replacement",
    [
        "status: proposed\nstatus: verified",
        "status: proposed\nextra: null",
        "status: {value: proposed}",
        "status: [proposed]",
        'status: "proposed\\nverified"',
        "status: proposed # comment",
        "",
    ],
)
def test_reject_malformed_scalars(source: str, replacement: str) -> None:
    text = source.replace("status: proposed", replacement)
    with pytest.raises(ValueError):
        validate(metadata(text), FILENAME, set())


def test_duplicate_id(source: str) -> None:
    data = metadata(source)
    ids: set[str] = set()
    validate(data, FILENAME, ids)
    with pytest.raises(ValueError, match="duplicate ID"):
        validate(data, FILENAME, ids)
