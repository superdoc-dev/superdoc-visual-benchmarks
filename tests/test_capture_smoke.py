"""Capture a small document with real SuperDoc releases from npm.

Needs npm, network access and Playwright's Chromium. Does not need Word.
"""

import zipfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from superdoc_benchmark.superdoc import capture, version

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

RELATIONSHIPS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOCUMENT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>First page</w:t></w:r></w:p>
    <w:p><w:r><w:br w:type="page"/></w:r><w:r><w:t>Second page</w:t></w:r></w:p>
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>"""


@pytest.fixture
def two_page_docx(tmp_path: Path) -> Path:
    path = tmp_path / "two-pages.docx"
    with zipfile.ZipFile(path, "w") as docx:
        docx.writestr("[Content_Types].xml", CONTENT_TYPES)
        docx.writestr("_rels/.rels", RELATIONSHIPS)
        docx.writestr("word/document.xml", DOCUMENT)
    return path


@pytest.mark.parametrize("superdoc_version", ["latest", "1.44.3"])
def test_captures_every_page(
    superdoc_version: str,
    two_page_docx: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(version, "WORKSPACE_DIR", tmp_path / "workspace")
    version.install_superdoc_version(superdoc_version)

    output_dir = tmp_path / "pages"
    result = capture.capture_single_document(two_page_docx, output_dir)

    assert result["page_count"] == 2
    for name in ("page_0001.png", "page_0002.png"):
        with Image.open(output_dir / name) as image:
            assert np.asarray(image.convert("L")).min() < 128, f"{name} is blank"
