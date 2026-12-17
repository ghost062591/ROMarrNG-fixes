from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def test_release_pipeline_uses_public_hosted_capacity():
    workflow = yaml.safe_load((WORKFLOWS / "docker.yml").read_text())
    for job in workflow["jobs"].values():
        if "uses" in job:
            continue
        if "matrix" in job.get("strategy", {}):
            assert job["runs-on"] == "${{ matrix.runner }}"
            matrix = job["strategy"]["matrix"]
            runners = {x["runner"] for x in matrix["include"]} if "include" in matrix else set(matrix["runner"])
            assert runners == {"ubuntu-24.04", "ubuntu-24.04-arm"}
        else:
            assert job["runs-on"] in {"ubuntu-24.04", "ubuntu-latest", "ubuntu-24.04-arm"}
    assert "test" in workflow["jobs"]["image"]["needs"]
    windows = yaml.safe_load((WORKFLOWS / "frontend-contracts.yml").read_text())
    assert windows["jobs"]["windows"]["runs-on"] == "windows-2025"


def test_manual_release_requires_public_pool_and_tag_on_main():
    source = (WORKFLOWS / "docker.yml").read_text()
    assert "options: [public]" in source
    assert "git merge-base --is-ancestor" in source
    assert "refs/remotes/origin/main" in source


def test_cross_platform_ci_keeps_native_os_and_exposes_macos_capacity_failures():
    workflow = yaml.safe_load((WORKFLOWS / "cross-platform.yml").read_text())
    assert workflow["jobs"]["tests"]["runs-on"] == "${{ matrix.os }}"
    assert workflow["jobs"]["tests"]["continue-on-error"] == "${{ matrix.platform == 'macOS' }}"
    assert workflow["jobs"]["macos-archive-transfer-proofs"]["runs-on"] == "macos-latest"
    assert workflow["jobs"]["macos-archive-transfer-proofs"]["continue-on-error"] is True


def test_fork_validation_uses_disposable_hosted_runner_without_secrets():
    source = (WORKFLOWS / "fork-safe-validation.yml").read_text()
    workflow = yaml.safe_load(source)
    assert workflow["jobs"]["validate"]["runs-on"] == "ubuntu-24.04"
    assert workflow["permissions"] == {"contents": "read"}
    assert "secrets." not in source
    assert "persist-credentials: false" in source


def test_gvisor_smoke_keeps_special_capability_route():
    source = (WORKFLOWS / "gvisor-runner-smoke.yml").read_text()
    assert "options: [private]" in source
    assert "gvisor" in source.lower()

