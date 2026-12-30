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
    / "branch-policy.yml"
)


def run_workflow_step(step: str, shell_name: str, env: dict[str, str]) -> int:
    shell = shutil.which(shell_name)
    if shell is None:
        pytest.skip(f"El workflow requiere el shell {shell_name}")

    workflow = WORKFLOW.read_text(encoding="utf-8")
    section = re.search(
        rf"(?ms)^      - name: {re.escape(step)}\n(.*?)(?=^      - name:|\Z)",
        workflow,
    )
    assert section is not None
    block = re.search(
        r"(?m)^        run: \|\n((?:^ {10}[^\n]*\n)+)",
        section.group(1),
    )
    assert block is not None

    result = subprocess.run(
        [shell, "-c", textwrap.dedent(block.group(1))],
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode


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
    env = {"BASE_REPO": base_repo, "HEAD_REPO": head_repo, "HEAD_REF": head_ref}
    status = run_workflow_step("Validar rama y repositorio de origen", "sh", env)
    assert status == expected


@pytest.mark.parametrize(
    ("head_repo", "head_ref", "expected"),
    [
        ("owner/repo", "feature/ci/mejorar-checks", 0),
        ("owner/repo", "feature/release/v1.2.0", 0),
        ("fork/repo", "feature/ui/tarjeta-2", 0),
        ("owner/repo", "feature/ui/tema/subtema", 1),
        ("owner/repo", "feature/ui", 1),
        ("owner/repo", "feature/ui/", 1),
        ("owner/repo", "feature//tema", 1),
        ("owner/repo", "feature/UI/tema", 1),
        ("owner/repo", "feature/ui/Tema", 1),
        ("owner/repo", "feature/área/tema", 1),
        ("owner/repo", "feature/ui/mi_tema", 1),
        ("owner/repo", "feature/r.x/tema", 1),
        ("owner/repo", "feature/release/v1..0", 1),
        ("owner/repo", "feature/release/v1.", 1),
        ("owner/repo", "feature/ui/-tema", 1),
        ("owner/repo", "feature/ui/tema-", 1),
        ("owner/repo", "feature/ui/mi--tema", 1),
        ("owner/repo", "release/v1-2-0", 1),
        ("owner/repo", "feature/ui/tema; exit 0", 1),
        ("owner/repo", "feature/ui/tema\nfeature/ui/otro", 1),
        ("owner/repo", "Feature/ui/tema", 1),
        ("owner/repo", "feature/-ui/tema", 1),
        ("owner/repo", "feature/ui/tema.otra", 0),
    ],
)
def test_integration_accepts_only_feature_slugs(
    head_repo: str, head_ref: str, expected: int
) -> None:
    env = {"HEAD_REPO": head_repo, "HEAD_REF": head_ref, "LC_ALL": "C"}
    assert run_workflow_step("Validar nombre de la rama", "bash", env) == expected


def test_branch_policy_keeps_required_checks_and_metadata_only_contract() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert not WORKFLOW.with_name("origen-promocion.yml").exists()
    assert "permissions: {}" in workflow
    assert re.search(
        r"(?m)^  pull_request_target:\n    branches:\n"
        r"      - produccion\n      - desarrollo\n"
        r"    types: \[opened, reopened, synchronize, edited\]$",
        workflow,
    )
    # Un solo job y un check según la base: un job omitido puede aprobar.
    assert re.findall(r"(?m)^  ([a-z-]+):$", workflow.split("jobs:", 1)[1]) == [
        "validate"
    ]
    assert (
        "name: ${{ github.base_ref == 'produccion' && "
        "'Origen de promoción' || 'Nombre de rama de integración' }}"
        in workflow
    )
    assert "if: github.base_ref == 'produccion'" in workflow
    assert "if: github.base_ref == 'desarrollo'" in workflow
    assert "uses:" not in workflow
    assert "secrets." not in workflow
    assert "github.token" not in workflow
    assert "checkout" not in workflow.lower().split("steps:", 1)[1]
