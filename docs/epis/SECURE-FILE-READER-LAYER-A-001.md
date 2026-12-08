# EPIS Secure File Reader, Layer A

**Status:** implementation candidate, pending repository CI and host-level validation  
**Version:** 1.1.1  
**Target:** Linux/POSIX; relies on `dir_fd`, `O_DIRECTORY`, `O_NOFOLLOW`, `O_NONBLOCK`, and `O_CLOEXEC`.

## Purpose

Read a single regular file from an already trusted ingestion directory. The reader rejects path components, symlinks, hardlinks, non-regular objects, and content larger than the configured byte limit. It opens the directory once and performs file opens relative to that descriptor.

## Security properties implemented

- Strict basename validation: no empty names, NUL, absolute paths, separators, `.`, or `..`.
- Directory opened with `O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`; UID, GID, and exact permission mode can be checked.
- File opened relative to the retained directory descriptor with `O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC`.
- Validation uses `fstat(fd)`: regular-file type, exactly one hardlink, and optional UID/GID/mode.
- Accepted content is bounded by `max_size_bytes`. When the bound is reached, a one-byte probe detects additional content without appending it to the content buffer.
- Directory descriptors are closed if entry validation fails and when the context exits.

**Important precision:** `max_size_bytes` is a maximum accepted file-content size, not a hard cap on total process RSS. Python's read chunks and conversion from `bytearray` to `bytes` have allocation overhead.

## Validation record

A previous prototype was reported as passing 15 host tests on Linux x86_64, kernel 6.18.64, Python 3.13.5, pytest 9.0.2. Those results do **not** validate this revised implementation. CI and the tests in this directory must run against this exact commit before a PASS can be recorded. No production-host result is claimed here.

## Open limitations

1. **Concurrent replacement:** no adversarial multiprocess race test has yet been run. Descriptor-relative open plus `O_NOFOLLOW` and `fstat(fd)` bind checks to the opened object, but do not prove every surrounding deployment property.
2. **Real service identities:** ownership checks are configurable, but a test with distinct root and `epis-ingest` accounts, real `chown`, and production-equivalent directory ownership/mode is pending.
3. **Parent path trust:** `O_NOFOLLOW` protects the final directory component only. Parent components of `directory_path` must be provisioned and protected by trusted system administration, or resolved through a separately hardened path-opening procedure.
4. **Kernel and deployment profile:** no production kernel, mount configuration, ACL, namespace, or service sandbox has been audited.
5. **No complete receiver:** this module is a reader primitive, not the full EPIS local-ingestion service or privileged handoff.

## Acceptance rule

Do not mark Layer A production-accepted based solely on unit tests or a merged specification. Require exact-commit CI, race tests, real-identity tests, and host configuration evidence.