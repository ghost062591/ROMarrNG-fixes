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


def test_docker_release_requires_the_tag_to_be_on_main():
    workflow = (ROOT / ".github" / "workflows" / "docker.yml").read_text(
        encoding="utf-8"
    )
    assert "inputs.release_tag" in workflow
    assert '"$ACTION" != "publish"' in workflow
    assert "git merge-base --is-ancestor" in workflow


def test_published_release_builds_images_and_stable_aliases():
    workflow = (ROOT / ".github" / "workflows" / "docker.yml").read_text(
        encoding="utf-8"
    )

    assert "release:\n    types: [published]" in workflow
    assert "github.event.release.tag_name" in workflow
    assert "scripts/release/release_cli.py resolve --tag \"$TAG\"" in workflow
    assert "type=raw,value=latest" in workflow
    assert "github.event_name == 'release' && !contains(github.event.release.tag_name, '-')" in workflow
    assert "(inputs.release_tag != '' || github.event_name == 'release') && 'stable-releases'" in workflow
