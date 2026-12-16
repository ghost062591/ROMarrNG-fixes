"""Descriptor-relative, transactional writes beneath an operator-chosen root."""
from contextlib import contextmanager
import sys
import tempfile
import os
from pathlib import Path, PurePosixPath
import secrets
import shutil
import stat


def relative_parts(name):
    text = str(name).replace("\\", "/")
    parts = text.split("/")
    if (not text or text.startswith("/") or ":" in text or "\0" in text
            or any(p in {"", ".", ".."} for p in parts)):
        raise ValueError("unsafe relative file name")
    return parts


def _reserved(name):
    if hasattr(os.path, "isreserved"):
        return os.path.isreserved(name)
    return Path(name).is_reserved() or name.endswith((" ", ".")) or ":" in name


@contextmanager
def _windows_directory(path, create):
    """Use the same native parent handles as library moves and sidecar reads."""
    from .file_reports import _PinnedLibrary
    path = Path(os.path.abspath(path))
    if any(_reserved(part) for part in path.parts[1:]):
        raise ValueError("reserved path component")
    with _PinnedLibrary(path.anchor) as pins:
        # parent() pins all but the last component without opening that leaf.
        relative = (path / "leaf").relative_to(path.anchor)
        parent, _, _ = pins.parent(relative.as_posix(), create_windows_parents=create)
        yield pins, parent, path


@contextmanager
def directory_fd(path, *, create=False):
    """Walk every component with O_NOFOLLOW; keep the selected inode open."""
    if os.name == "nt":
        with _windows_directory(path, create) as pinned:
            yield pinned
        return
    if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
        raise OSError("safe imports require descriptor-relative filesystem support")
    path = Path(os.path.abspath(path))
    if sys.platform == "darwin" and path.parts[1:2] in (("var",), ("tmp",), ("etc",)):
        # macOS exposes these system directories through aliases to /private.
        path = Path("/private").joinpath(*path.parts[1:])
    fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:]:
            if create:
                try:
                    os.mkdir(part, dir_fd=fd)
                except FileExistsError:
                    pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


@contextmanager
def parent_fd(root, destination):
    root = Path(os.path.abspath(root))
    destination = Path(os.path.abspath(destination))
    parts = relative_parts(destination.relative_to(root).as_posix())
    with directory_fd(root, create=True) as root_fd:
        fd = os.dup(root_fd)
        try:
            for part in parts[:-1]:
                try:
                    os.mkdir(part, dir_fd=fd)
                except FileExistsError:
                    pass
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd, parts[-1]
        finally:
            os.close(fd)


@contextmanager
def staging(parent):
    temporary = ".romarr-stage-" + secrets.token_hex(16)
    os.mkdir(temporary, 0o700, dir_fd=parent)
    fd = os.open(temporary, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)
        # Darwin's /dev/fd entries cannot be traversed as directories.
        if sys.version_info >= (3, 11):
            shutil.rmtree(temporary, dir_fd=parent)
        else:
            shutil.rmtree(fd_path(parent) / temporary)


@contextmanager
def _windows_staging(root, destination):
    target = Path(os.path.abspath(destination))
    relative_parts(target.relative_to(os.path.abspath(root)).as_posix())
    if _reserved(target.name):
        raise ValueError("reserved file name")
    with directory_fd(target.parent, create=True):
        with tempfile.TemporaryDirectory(dir=target.parent, prefix=".romarr-stage-") as stage:
            payload = Path(stage) / "payload"
            yield payload, target


def atomic_file(root, destination, write, *, overwrite=False):
    if os.name == "nt":
        with _windows_staging(root, destination) as (payload, target):
            with payload.open("xb") as output:
                write(output)
                output.flush()
                os.fsync(output.fileno())
            # Windows rename fails atomically if the destination exists.
            (os.replace if overwrite else os.rename)(payload, target)
        return Path(destination)
    with parent_fd(root, destination) as (parent, name), staging(parent) as stage:
        fd = os.open("payload", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o666, dir_fd=stage)
        with os.fdopen(fd, "wb") as output:
            write(output)
            output.flush()
            os.fsync(output.fileno())
        if overwrite:
            os.replace("payload", name, src_dir_fd=stage, dst_dir_fd=parent)
        else:
            os.link("payload", name, src_dir_fd=stage, dst_dir_fd=parent,
                    follow_symlinks=False)
            os.unlink("payload", dir_fd=stage)
        os.fsync(parent)
    return Path(destination)


def fd_path(fd):
    for base in ("/proc/self/fd", "/dev/fd"):
        path = Path(base) / str(fd)
        if path.is_dir():
            return path
    raise OSError("descriptor path access unavailable")


def _rename_directory(source_fd, source, target_fd, target, flags):
    # Linux renameat2 supplies no-replace and exchange without a check/use gap.
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    rename = getattr(libc, "renameat2", None)
    if rename is None:
        raise OSError("atomic directory publication requires renameat2")
    if rename(source_fd, os.fsencode(source), target_fd, os.fsencode(target), flags):
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def atomic_directory(root, destination, write, *, overwrite=False):
    if os.name == "nt":
        with _windows_staging(root, destination) as (payload, target):
            payload.mkdir()
            write(payload)
            # Windows cannot exchange populated directories. Refuse an
            # existing target rather than deleting the last complete set.
            os.rename(payload, target)
        return Path(destination)
    with parent_fd(root, destination) as (parent, name), staging(parent) as stage:
        os.mkdir("payload", dir_fd=stage)
        payload = os.open("payload", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=stage)
        try:
            write(fd_path(payload))
            # Flush every completed member before publishing the set.
            for current, dirs, files in os.walk(fd_path(payload), followlinks=False):
                for filename in files:
                    with open(Path(current) / filename, "rb") as member:
                        os.fsync(member.fileno())
            os.fsync(payload)
            if overwrite:
                try:
                    _rename_directory(stage, "payload", parent, name, 2)  # EXCHANGE
                except FileNotFoundError:
                    _rename_directory(stage, "payload", parent, name, 1)
            else:
                _rename_directory(stage, "payload", parent, name, 1)  # NOREPLACE
            os.fsync(parent)
        finally:
            os.close(payload)
    return Path(destination)


@contextmanager
def source_file(path):
    path = Path(path)
    with directory_fd(path.parent) as parent:
        if os.name == "nt":
            if _reserved(path.name):
                raise ValueError("reserved file name")
            pins, handle, directory = parent
            with pins.open((handle, directory, path.name)) as source:
                yield source
            return
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise OSError("source is not a regular file")
            yield source
