from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_announce_recovery_only_posts_an_existing_release_from_main():
    workflow = (ROOT / ".github" / "workflows" / "announce-release.yml").read_text(
        encoding="utf-8"
    )

    assert "workflow_dispatch:" in workflow
    assert "if: github.ref == 'refs/heads/main'" in workflow
    assert "contents: read" in workflow
    assert "actions: read" in workflow
    assert "packages: write" not in workflow
    assert "git merge-base --is-ancestor" in workflow
    assert 'gh release view "$RELEASE_TAG"' in workflow
    assert "isDraft == false" in workflow
    assert "python scripts/announce_release.py" in workflow
    assert "secrets.DISCORD_RELEASE_WEBHOOK" in workflow
    assert "secrets.DISCORD_ROMARRNG_WEBHOOK" in workflow
    assert "inputs.receipt_run_id" in workflow
    assert "discord-release-receipts-" in workflow


def test_docker_release_accepts_a_nonempty_prepared_changelog_fallback():
    workflow = (ROOT / ".github" / "workflows" / "docker.yml").read_text(
        encoding="utf-8"
    )
    release_job = workflow.split("\n  release:\n", 1)[1]

    assert "--require-prepared-changelog" in release_job
    assert "--allow-existing-prepared-changelog" in release_job
