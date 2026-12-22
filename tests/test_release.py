"""Check that tag publication rejects incorrect distributions."""

import io
import tarfile
import zipfile
from pathlib import Path

import pytest

from scripts.check_release import check_release, project_name

PROJECT = "mcp-mysql-ops"


def write_distributions(directory: Path, version: str, name: str = PROJECT) -> None:
    metadata = f"Name: {name}\nVersion: {version}\n".encode()
    with zipfile.ZipFile(directory / "package.whl", "w") as archive:
        archive.writestr("mcp_mysql_ops.dist-info/METADATA", metadata)
    with tarfile.open(directory / "package.tar.gz", "w:gz") as archive:
        member = tarfile.TarInfo("mcp_mysql_ops/PKG-INFO")
        member.size = len(metadata)
        archive.addfile(member, io.BytesIO(metadata))


@pytest.mark.parametrize("tag", ["1.0.1", "v1.0.1", "1.0.1rc1", "v1.0.1a1"])
def test_matching_release(tag: str, tmp_path: Path) -> None:
    write_distributions(tmp_path, tag.removeprefix("v"))
    check_release(tag, tmp_path, PROJECT)


@pytest.mark.parametrize("tag", ["latest", "1.0", "1.0.1+dirty", "01.0.1", "1.0.1-rc1"])
def test_invalid_release_tag(tag: str, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Use a tag"):
        check_release(tag, tmp_path, PROJECT)


@pytest.mark.parametrize("version,name", [("1.0.2", PROJECT), ("1.0.1", "other")])
def test_wrong_distribution(version: str, name: str, tmp_path: Path) -> None:
    write_distributions(tmp_path, version, name)
    with pytest.raises(ValueError, match=f"expected {PROJECT} 1.0.1"):
        check_release("1.0.1", tmp_path, PROJECT)


@pytest.mark.parametrize("name", ["mcp_mysql_ops", "MCP.MySQL-Ops"])
def test_name_is_compared_after_pep503_normalization(name: str, tmp_path: Path) -> None:
    write_distributions(tmp_path, "1.0.1", name)
    check_release("1.0.1", tmp_path, PROJECT)


def test_project_name_comes_from_pyproject() -> None:
    assert project_name() == PROJECT


def test_sdist_version_must_also_match(tmp_path: Path) -> None:
    write_distributions(tmp_path, "1.0.2")
    with zipfile.ZipFile(tmp_path / "package.whl", "w") as archive:
        archive.writestr(
            "mcp_mysql_ops.dist-info/METADATA",
            f"Name: {PROJECT}\nVersion: 1.0.1\n",
        )
    with pytest.raises(ValueError, match="package.tar.gz"):
        check_release("1.0.1", tmp_path, PROJECT)


def test_incomplete_distributions(tmp_path: Path) -> None:
    write_distributions(tmp_path, "1.0.1")
    (tmp_path / "package.tar.gz").unlink()
    with pytest.raises(ValueError, match="exactly one"):
        check_release("1.0.1", tmp_path, PROJECT)
