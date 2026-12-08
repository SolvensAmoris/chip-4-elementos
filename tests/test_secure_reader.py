import os
import pytest

from chip4_elements.starkcore_epis.secure_reader import (
    FileSizeError, HardlinkError, NotRegularFileError, PathTraversalError,
    SecureFileReader, SymlinkError,
)


@pytest.fixture
def ingest_dir(tmp_path):
    path = tmp_path / "ingest"
    path.mkdir()
    return path


def test_valid_read(ingest_dir):
    (ingest_dir / "valid.json").write_bytes(b'{"ok": true}')
    with SecureFileReader(str(ingest_dir)) as reader:
        assert reader.read_file("valid.json") == b'{"ok": true}'


@pytest.mark.parametrize("name", ["../secret", "/etc/passwd", ".", "..", "a/b", ""])
def test_rejects_non_basename(ingest_dir, name):
    with SecureFileReader(str(ingest_dir)) as reader:
        with pytest.raises(PathTraversalError):
            reader.read_file(name)


def test_rejects_symlink(ingest_dir, tmp_path):
    target = tmp_path / "target"
    target.write_bytes(b"secret")
    (ingest_dir / "link").symlink_to(target)
    with SecureFileReader(str(ingest_dir)) as reader:
        with pytest.raises(SymlinkError):
            reader.read_file("link")


def test_rejects_hardlink(ingest_dir, tmp_path):
    target = tmp_path / "target"
    target.write_bytes(b"data")
    os.link(target, ingest_dir / "linked")
    with SecureFileReader(str(ingest_dir)) as reader:
        with pytest.raises(HardlinkError):
            reader.read_file("linked")


def test_rejects_directory(ingest_dir):
    (ingest_dir / "subdir").mkdir()
    with SecureFileReader(str(ingest_dir)) as reader:
        with pytest.raises(NotRegularFileError):
            reader.read_file("subdir")


def test_fifo_does_not_block_and_is_rejected(ingest_dir):
    os.mkfifo(ingest_dir / "pipe")
    with SecureFileReader(str(ingest_dir)) as reader:
        with pytest.raises(NotRegularFileError):
            reader.read_file("pipe")


def test_rejects_initial_oversize(ingest_dir):
    (ingest_dir / "large").write_bytes(b"x" * 11)
    with SecureFileReader(str(ingest_dir), max_size_bytes=10) as reader:
        with pytest.raises(FileSizeError):
            reader.read_file("large")


def test_accepts_exact_limit(ingest_dir):
    (ingest_dir / "exact").write_bytes(b"x" * 10)
    with SecureFileReader(str(ingest_dir), max_size_bytes=10) as reader:
        assert reader.read_file("exact") == b"x" * 10


def test_accepts_empty_file_with_zero_limit(ingest_dir):
    (ingest_dir / "empty").write_bytes(b"")
    with SecureFileReader(str(ingest_dir), max_size_bytes=0) as reader:
        assert reader.read_file("empty") == b""


def test_rejects_nonempty_file_with_zero_limit(ingest_dir):
    (ingest_dir / "nonempty").write_bytes(b"x")
    with SecureFileReader(str(ingest_dir), max_size_bytes=0) as reader:
        with pytest.raises(FileSizeError):
            reader.read_file("nonempty")


def test_rejects_symlink_directory(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(SymlinkError):
        with SecureFileReader(str(link)):
            pass


def test_requires_context_manager(ingest_dir):
    reader = SecureFileReader(str(ingest_dir))
    with pytest.raises(RuntimeError):
        reader.read_file("missing")
