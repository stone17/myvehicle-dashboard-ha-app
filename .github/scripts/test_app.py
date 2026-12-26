"""Run with: pip install pytest pyyaml && python -m pytest .github/scripts"""

import io
import json
import shutil
import struct
import urllib.error
from pathlib import PurePosixPath

import pytest
import yaml

from update_version import APP_DIR, VERSION_ANNOTATION, AppFiles, ImageRegistry, UpdateError, update, version_key

LANGUAGES = {"en", "de", "fr", "nl", "es"}


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


@pytest.fixture
def files(tmp_path):
    for name in ("config.yaml", "CHANGELOG.md"):
        shutil.copy(APP_DIR / name, tmp_path)
    app = AppFiles(tmp_path)
    app.config.write_text(app.config.read_text().replace(f'version: "{app.version}"', 'version: "0.7.1"'))
    return app


def registry(annotation, tags=None):
    """A registry whose "latest" image has the given version annotation."""

    def opener(request, timeout):
        name = request.full_url.rsplit("/", 1)[1]
        if "/token?" in request.full_url:
            body = {"token": "t"}
        elif name == "latest":
            body = {"annotations": {VERSION_ANNOTATION: annotation} if annotation is not None else None}
        elif name in (tags if tags is not None else [annotation]):
            body = {}
        else:
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", None, None)
        return io.BytesIO(json.dumps(body).encode())

    return ImageRegistry("owner/app", opener)


@pytest.mark.parametrize("latest, text", [("0.7.1.1", "pytoyoda"), ("0.7.1.10", "pytoyoda"), ("0.8.0", "/releases/tag/v0.8.0")])
def test_new_version_is_written(files, latest, text):
    before = files.config.read_text()
    assert update(files, registry(latest)) == latest
    assert files.config.read_text() == before.replace('"0.7.1"', f'"{latest}"')  # Nothing else changes.
    entries = files.changelog.read_text().split("\n## ")
    assert entries[0] == "# Changelog\n" and entries[1].startswith(f"{latest}\n") and text in entries[1]
    assert len(entries) == 1 + 1 + (APP_DIR / "CHANGELOG.md").read_text().count("\n## ")


@pytest.mark.parametrize("latest", ["0.7.1", "0.7.0", "0.7.0.9"])
def test_same_or_older_version_changes_nothing(files, latest):
    before = files.config.read_text(), files.changelog.read_text()
    assert update(files, registry(latest)) is None
    assert (files.config.read_text(), files.changelog.read_text()) == before


@pytest.mark.parametrize("source", [registry(None), registry(""), registry("latest"), registry("0.8.0", tags=[])])
def test_unusable_registry_answer_changes_nothing(files, source):
    before = files.config.read_text()
    with pytest.raises(UpdateError):
        update(files, source)
    assert files.config.read_text() == before


def test_versions_are_compared_as_numbers():
    versions = ["0.7.1", "0.7.1.1", "0.7.1.2", "0.7.1.10", "0.7.2", "0.10.0"]
    assert sorted(reversed(versions), key=version_key) == versions


def test_only_the_database_copies_are_left_out_of_backups():
    """The Supervisor tests each item's full path like this, and skips a matching folder with its content."""
    data_dir = PurePosixPath("/data/apps/data/1234_dashboard_for_toyota")
    patterns = load(APP_DIR / "config.yaml")["backup_exclude"]
    items = ["database_copies", "mytoyota.db", "user_config.yaml", "secrets.key", "credentials.json", "options.json"]
    assert [item for item in items if any((data_dir / item).match(p) for p in patterns)] == ["database_copies"]


def test_app_config():
    config = load(APP_DIR / "config.yaml")
    assert config["environment"] == {"APP_DATA_DIR": "/data", "APP_INSTALL_CHANNEL": "addon"}
    assert config["options"] == {"require_login": True, "reset_accounts": False}
    assert config["options"].keys() == config["schema"].keys()
    assert config["version"] == AppFiles().version and AppFiles().image_repository
    assert f"## {config['version']}\n" in (APP_DIR / "CHANGELOG.md").read_text()


def test_translations_cover_all_options():
    config = load(APP_DIR / "config.yaml")
    translations = {path.stem: load(path) for path in (APP_DIR / "translations").glob("*.yaml")}
    assert translations.keys() == LANGUAGES
    for texts in translations.values():
        assert texts["configuration"].keys() == config["schema"].keys()
        assert all(option["name"] and option["description"] for option in texts["configuration"].values())
        assert texts["network"].keys() == config["ports"].keys()


def test_icon_is_a_square_png():
    data = (APP_DIR / "icon.png").read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", data[16:24]) == (128, 128)
