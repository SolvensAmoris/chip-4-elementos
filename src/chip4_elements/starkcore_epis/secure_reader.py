"""Descriptor-relative reader for a trusted EPIS ingestion directory (Linux/POSIX)."""
from __future__ import annotations

import errno
import os
import stat


class SecureFileReaderError(Exception):
    """Base error for rejected or inaccessible ingestion objects."""


class SymlinkError(SecureFileReaderError):
    pass


class HardlinkError(SecureFileReaderError):
    pass


class NotRegularFileError(SecureFileReaderError):
    pass


class FileSizeError(SecureFileReaderError):
    pass


class PathTraversalError(SecureFileReaderError):
    pass


class OwnershipOrModeError(SecureFileReaderError):
    pass


class SecureFileReader:
    """Read one basename from an already trusted directory descriptor.

    max_size_bytes bounds accepted file content. It is not a guarantee about
    total process RSS: Python's bytes return value and temporary read buffers
    have their own allocation overhead.
    """

    def __init__(
        self,
        directory_path: str,
        max_size_bytes: int = 10 * 1024 * 1024,
        expected_uid: int | None = None,
        expected_gid: int | None = None,
        expected_dir_mode: int | None = None,
        expected_file_uid: int | None = None,
        expected_file_gid: int | None = None,
        expected_file_mode: int | None = None,
    ) -> None:
        if isinstance(max_size_bytes, bool) or not isinstance(max_size_bytes, int) or max_size_bytes < 0:
            raise ValueError("max_size_bytes debe ser un entero >= 0")
        self.directory_path = os.fspath(directory_path)
        self.max_size_bytes = max_size_bytes
        self.expected_uid = expected_uid
        self.expected_gid = expected_gid
        self.expected_dir_mode = expected_dir_mode
        self.expected_file_uid = expected_file_uid
        self.expected_file_gid = expected_file_gid
        self.expected_file_mode = expected_file_mode
        self.dir_fd: int | None = None

    def __enter__(self) -> "SecureFileReader":
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        try:
            fd = os.open(self.directory_path, flags)
        except OSError as exc:
            if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                raise SymlinkError(f"Directorio no válido o symlink: {exc}") from exc
            raise SecureFileReaderError(f"No se pudo abrir el directorio: {exc}") from exc

        try:
            st = os.fstat(fd)
            if not stat.S_ISDIR(st.st_mode):
                raise NotRegularFileError("El descriptor no corresponde a un directorio.")
            if self.expected_uid is not None and st.st_uid != self.expected_uid:
                raise OwnershipOrModeError("UID del directorio no autorizado.")
            if self.expected_gid is not None and st.st_gid != self.expected_gid:
                raise OwnershipOrModeError("GID del directorio no autorizado.")
            if self.expected_dir_mode is not None and stat.S_IMODE(st.st_mode) != self.expected_dir_mode:
                raise OwnershipOrModeError("Modo del directorio no autorizado.")
        except Exception:
            os.close(fd)
            raise

        self.dir_fd = fd
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.dir_fd is not None:
            os.close(self.dir_fd)
            self.dir_fd = None

    @staticmethod
    def _validate_filename(filename: str) -> None:
        if not isinstance(filename, str) or not filename or "\x00" in filename:
            raise PathTraversalError("Se requiere un nombre base no vacío.")
        if (
            filename in (".", "..")
            or os.path.isabs(filename)
            or "/" in filename
            or (os.altsep is not None and os.altsep in filename)
        ):
            raise PathTraversalError("Solo se permiten nombres base, sin componentes de ruta.")

    def read_file(self, filename: str) -> bytes:
        if self.dir_fd is None:
            raise RuntimeError("SecureFileReader debe usarse dentro de un bloque 'with'.")
        self._validate_filename(filename)

        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
        try:
            fd = os.open(filename, flags, dir_fd=self.dir_fd)
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise SymlinkError(f"Symlink rechazado: {filename}") from exc
            raise SecureFileReaderError(f"No se pudo abrir {filename}: {exc}") from exc

        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise NotRegularFileError("El objeto no es un archivo regular.")
            if st.st_nlink != 1:
                raise HardlinkError(f"Se requieren exactamente 1 enlace; encontrados {st.st_nlink}.")
            if self.expected_file_uid is not None and st.st_uid != self.expected_file_uid:
                raise OwnershipOrModeError("UID del archivo no autorizado.")
            if self.expected_file_gid is not None and st.st_gid != self.expected_file_gid:
                raise OwnershipOrModeError("GID del archivo no autorizado.")
            if self.expected_file_mode is not None and stat.S_IMODE(st.st_mode) != self.expected_file_mode:
                raise OwnershipOrModeError("Modo del archivo no autorizado.")
            if st.st_size > self.max_size_bytes:
                raise FileSizeError("El tamaño declarado excede el máximo permitido.")

            content = bytearray()
            while len(content) < self.max_size_bytes:
                remaining = self.max_size_bytes - len(content)
                chunk = os.read(fd, min(8192, remaining))
                if not chunk:
                    break
                content.extend(chunk)

            # Probe one byte without retaining it: detects growth past the
            # limit while keeping accepted content at or below max_size_bytes.
            if len(content) == self.max_size_bytes and os.read(fd, 1):
                raise FileSizeError("El archivo excede el máximo permitido durante la lectura.")
            return bytes(content)
        finally:
            os.close(fd)
