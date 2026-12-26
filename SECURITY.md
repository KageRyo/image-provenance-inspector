# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.2.x (alpha) | Yes. Please check the latest release first. |
| 0.1.x | No |

## Report a vulnerability

Do not open a public issue. Send a [private report](https://github.com/KageRyo/image-provenance-inspector/security/advisories/new) with:

- the version or commit, and how you run it (API, CLI, Streamlit or Docker)
- whether ExifTool is installed, and its version
- the settings that matter, such as `IPI_MAX_UPLOAD_BYTES` and your reverse proxy setup
- the steps to reproduce the problem
- what an attacker could do with it

If the problem needs a sample image, use one you made for the report. Remove passwords, tokens, and personal details such as names and GPS locations from images and logs.

## In scope

- An image that crashes or hangs the app, or runs code
- An upload that reads or writes files it should not touch
- One person's image or metadata being kept after the request or shown to someone else
- A sanitized copy that still has an EXIF field the report lists as removed
- Outdated dependencies pinned in this repository, when they have a known security flaw

## Out of scope

- A wrong or missing origin, editing or C2PA result. Open a normal issue.
- Metadata that the sanitizer is [documented to keep](README.md#privacy-sanitized-copy)
- Open access for anyone who can reach the server. The app has no login.
- Flaws in Pillow, ExifTool or the C2PA library themselves. Report them to those projects.

## Safe deployment

The API and the Streamlit page have no login. Run them on your own computer unless you add access control.

- **API:** the `uvicorn` command in the README listens on localhost only.
- **Docker:** `-p 8000:8000` opens the port on every network interface. Use `-p 127.0.0.1:8000:8000` to keep it local.
- **Streamlit:** it listens on every network interface by default. Add `--server.address 127.0.0.1` to keep it local.
- **Sharing it:** use a reverse proxy that requires login and uses HTTPS. Set a request size limit, timeouts and a rate limit there. `IPI_MAX_UPLOAD_BYTES` checks each file in the API and does not replace them.

Check a "sanitized" copy before you share it. It can still hold private details in XMP or IPTC, including a location. Files with C2PA data are returned unchanged, with all their metadata. Read `sanitized` and `warnings` in the report, and see [Scope and limitations](README.md#scope-and-limitations).
