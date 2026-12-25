"""Raises the app's version when a newer Docker image is published, so Home Assistant offers the update.

The dashboard's image workflow writes the exact version to the org.opencontainers.image.version
annotation of the "latest" image. Only the standard library is used, so the job installs nothing.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Optional

APP_DIR = Path(__file__).resolve().parents[2] / "dashboard_for_toyota"
DASHBOARD_URL = "https://github.com/stone17/myvehicle-dashboard-for-toyota"
VERSION_ANNOTATION = "org.opencontainers.image.version"
INDEX_TYPES = "application/vnd.oci.image.index.v1+json"
TIMEOUT_SECONDS = 30
VERSION_PATTERN = re.compile(r"\d+(\.\d+){2,3}")
CONFIG_VERSION = re.compile(r'^version: "([^"]+)"$', re.M)
CONFIG_IMAGE = re.compile(r"^image: ghcr\.io/(\S+)$", re.M)


class UpdateError(Exception):
    """The published version could not be determined; nothing was changed."""


class ImageRegistry:
    """Reads public image metadata from ghcr.io."""

    def __init__(self, repository: str, opener: Callable = urllib.request.urlopen):
        self.repository = repository
        self.opener = opener
        self._token: Optional[str] = None

    def _get(self, url: str, headers: dict) -> dict:
        try:
            with self.opener(urllib.request.Request(url, headers=headers), timeout=TIMEOUT_SECONDS) as response:
                return json.load(response)
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise UpdateError(f"Could not read {url}: {e}") from e

    def manifest(self, tag: str) -> dict:
        if self._token is None:
            url = f"https://ghcr.io/token?scope=repository:{self.repository}:pull"
            self._token = self._get(url, {}).get("token")
        return self._get(
            f"https://ghcr.io/v2/{self.repository}/manifests/{tag}",
            {"Authorization": f"Bearer {self._token}", "Accept": INDEX_TYPES},
        )

    def latest_version(self) -> str:
        """The exact version of the "latest" image, whose own tag is confirmed to exist."""
        version = (self.manifest("latest").get("annotations") or {}).get(VERSION_ANNOTATION) or ""
        if not VERSION_PATTERN.fullmatch(version):
            raise UpdateError(f"The latest image has no valid {VERSION_ANNOTATION} annotation (got '{version}').")
        self.manifest(version)
        return version


class AppFiles:
    """The app's config.yaml and CHANGELOG.md. Edited as text to keep comments and formatting."""

    def __init__(self, app_dir: Path = APP_DIR):
        self.config = app_dir / "config.yaml"
        self.changelog = app_dir / "CHANGELOG.md"

    def _config_value(self, pattern: re.Pattern) -> str:
        match = pattern.search(self.config.read_text(encoding="utf-8"))
        if not match:
            raise UpdateError(f"{self.config} has no line matching {pattern.pattern}")
        return match.group(1)

    @property
    def version(self) -> str:
        return self._config_value(CONFIG_VERSION)

    @property
    def image_repository(self) -> str:
        return self._config_value(CONFIG_IMAGE)

    @staticmethod
    def changelog_entry(version: str) -> str:
        numbers = version.split(".")
        if len(numbers) > 3:
            text = "Newest version of pytoyoda, the library that talks to Toyota. The dashboard itself is unchanged."
        else:
            text = f"New dashboard version, see the [release notes]({DASHBOARD_URL}/releases/tag/v{version})."
        return f"## {version}\n\n- {text}\n"

    def raise_to(self, version: str) -> None:
        changelog = self.changelog.read_text(encoding="utf-8")
        title, separator, entries = changelog.partition("\n## ")
        if not separator:
            raise UpdateError(f"{self.changelog} has no version entries.")
        config = CONFIG_VERSION.sub(f'version: "{version}"', self.config.read_text(encoding="utf-8"), count=1)
        self.changelog.write_text(f"{title}\n{self.changelog_entry(version)}\n## {entries}", encoding="utf-8")
        self.config.write_text(config, encoding="utf-8")


def version_key(version: str) -> tuple:
    """0.7.1 < 0.7.1.1 < 0.7.1.10 < 0.7.2"""
    return tuple(int(number) for number in version.split("."))


def update(files: AppFiles, registry: ImageRegistry) -> Optional[str]:
    """Writes the published version if it is newer; returns it, or None if nothing changed."""
    current, latest = files.version, registry.latest_version()
    if version_key(latest) <= version_key(current):
        print(f"Nothing to do: the app has {current}, the latest image is {latest}.")
        return None
    files.raise_to(latest)
    print(f"Raised the app from {current} to {latest}.")
    return latest


def main() -> int:
    files = AppFiles()
    try:
        update(files, ImageRegistry(files.image_repository))
    except UpdateError as e:
        print(f"::error::{e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
