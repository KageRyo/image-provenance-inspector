# Changelog

## 0.2.3 - Compare large photos with less memory

- Use much less memory to compare photos. Two 12-megapixel photos need 387 MB instead of 1,762 MB, with the same result.
- Keep `/health` and other API requests responsive while an image is processed.

## 0.2.2 - Report XMP and IPTC with ExifTool

- Report XMP and IPTC data when ExifTool is installed. Before, reports and
  sanitization summaries said both were missing. The Docker image includes
  ExifTool, so it was affected by default.
- Stop counting a PNG text field as EXIF.
- Run the Docker image as a non-root user.
- Allow OpenCV 5 in the optional `analysis` extra.

## 0.2.1 - Dependency updates

- Require Pillow 13 and python-multipart 0.0.32.

## 0.2.0 - Privacy-safe sanitization

- Add `POST /api/v1/sanitize` for selected privacy EXIF cleanup.
- Add the CLI `sanitize` command and a Streamlit privacy-sanitization tab.
- Preserve XMP, IPTC, software metadata, and C2PA provenance blocks.
- Leave C2PA-bearing files byte-for-byte unchanged and report why.
- Add before/after pixel comparison and a structured sanitization report.
