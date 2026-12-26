from __future__ import annotations

import shutil
from io import BytesIO

import pytest
from PIL import ExifTags, Image, PngImagePlugin

from app.analyzers.metadata import extract_metadata


def test_pillow_fallback_reads_camera_and_capture_time(monkeypatch) -> None:
    monkeypatch.setattr("app.analyzers.metadata.shutil.which", lambda _: None)
    image = Image.new("RGB", (12, 12), "white")
    exif = image.getexif()
    make_tag = next(tag for tag, name in ExifTags.TAGS.items() if name == "Make")
    model_tag = next(tag for tag, name in ExifTags.TAGS.items() if name == "Model")
    capture_tag = next(tag for tag, name in ExifTags.TAGS.items() if name == "DateTimeOriginal")
    exif[make_tag] = "ExampleCam"
    exif[model_tag] = "Model 1"
    exif[capture_tag] = "2026:08:20 15:32:11"
    buffer = BytesIO()
    image.save(buffer, format="JPEG", exif=exif.tobytes())

    metadata = extract_metadata(buffer.getvalue())

    assert metadata.exif is True
    assert metadata.camera == "ExampleCam Model 1"
    assert metadata.captured_at is not None
    assert metadata.captured_at.year == 2026


XMP = (
    b'<x:xmpmeta xmlns:x="adobe:ns:meta/">'
    b'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
    b'<rdf:Description xmlns:xmp="http://ns.adobe.com/xap/1.0/">'
    b"<xmp:CreatorTool>Example Editor</xmp:CreatorTool>"
    b"</rdf:Description></rdf:RDF></x:xmpmeta>"
)


@pytest.fixture(params=["exiftool", "pillow"])
def extractor(request, monkeypatch) -> str:
    """Run a test through both extraction paths, because deployments differ."""

    if request.param == "pillow":
        monkeypatch.setattr("app.analyzers.metadata.shutil.which", lambda _: None)
    elif shutil.which("exiftool") is None:
        pytest.skip("ExifTool is not installed")
    return request.param


def _jpeg(**save_options) -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (12, 12), "white").save(buffer, format="JPEG", **save_options)
    return buffer.getvalue()


def _with_iptc(jpeg: bytes) -> bytes:
    keyword = b"private place"
    record = b"\x1c\x02\x19" + len(keyword).to_bytes(2, "big") + keyword
    record += b"\x00" * (len(record) % 2)
    block = b"Photoshop 3.0\x008BIM\x04\x04\x00\x00" + len(record).to_bytes(4, "big") + record
    return jpeg[:2] + b"\xff\xed" + (len(block) + 2).to_bytes(2, "big") + block + jpeg[2:]


def test_reports_xmp_without_claiming_other_blocks(extractor) -> None:
    metadata = extract_metadata(_jpeg(xmp=XMP))

    assert (metadata.exif, metadata.xmp, metadata.iptc) == (False, True, False)
    assert metadata.software == "Example Editor"


def test_reports_iptc_without_claiming_other_blocks(extractor) -> None:
    metadata = extract_metadata(_with_iptc(_jpeg()))

    assert (metadata.exif, metadata.xmp, metadata.iptc) == (False, False, True)


def test_reports_no_metadata_for_a_plain_image(extractor) -> None:
    metadata = extract_metadata(_jpeg())

    assert (metadata.exif, metadata.xmp, metadata.iptc) == (False, False, False)
    assert (metadata.software, metadata.camera, metadata.captured_at) == (None, None, None)


def test_reads_exif_values_next_to_xmp(extractor) -> None:
    exif = Image.Exif()
    exif[ExifTags.Base.Make] = "ExampleCam"
    exif[ExifTags.Base.Model] = "Model 1"
    exif[ExifTags.Base.Software] = "Camera Firmware"
    exif[ExifTags.Base.DateTimeOriginal] = "2026:08:20 15:32:11"

    metadata = extract_metadata(_jpeg(exif=exif, xmp=XMP))

    assert (metadata.exif, metadata.xmp, metadata.iptc) == (True, True, False)
    assert metadata.camera == "ExampleCam Model 1"
    assert metadata.software == "Camera Firmware"
    assert metadata.captured_at is not None
    assert metadata.captured_at.year == 2026


def test_png_software_text_is_not_reported_as_exif(extractor) -> None:
    info = PngImagePlugin.PngInfo()
    info.add_text("Software", "Example Painter")
    buffer = BytesIO()
    Image.new("RGB", (12, 12), "white").save(buffer, format="PNG", pnginfo=info)

    assert extract_metadata(buffer.getvalue()).exif is False
