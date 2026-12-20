import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

WORKFLOW = (
    Path(__file__).resolve().parents[2]
    / ".github"
    / "workflows"
    / "origen-promocion.yml"
)


@pytest.mark.parametrize(
    ("base_repo", "head_repo", "head_ref", "expected"),
    [
        ("owner/repo", "owner/repo", "desarrollo", 0),
        ("owner/repo", "owner/repo", "feature/ci/prueba", 1),
        ("owner/repo", "fork/repo", "desarrollo", 1),
        ("owner/repo", "", "desarrollo", 1),
        ("", "", "desarrollo", 1),
        ("owner/repo", "owner/repo", "desarrollo; exit 0", 1),
    ],
)
def test_promotion_validates_same_repository_and_exact_branch(
    base_repo: str, head_repo: str, head_ref: str, expected: int
) -> None:
    shell = shutil.which("sh")
    if shell is None:
        pytest.skip("El workflow de promoción usa un shell POSIX")

    workflow = WORKFLOW.read_text(encoding="utf-8")
    block = re.search(r"(?m)^        run: \|\n((?:^ {10}[^\n]*\n)+)", workflow)
    assert block is not None

    result = subprocess.run(
        [shell, "-c", textwrap.dedent(block.group(1))],
        env={"BASE_REPO": base_repo, "HEAD_REPO": head_repo, "HEAD_REF": head_ref},
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == expected
