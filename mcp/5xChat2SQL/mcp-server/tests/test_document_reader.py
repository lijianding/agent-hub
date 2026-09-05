import zipfile

from src.utils.document_reader import read_document_text


def test_reads_utf8_text(tmp_path):
    path = tmp_path / "interface.md"
    path.write_text("接口字段说明", encoding="utf-8")
    assert read_document_text(str(path)) == "接口字段说明"


def test_reads_docx_paragraphs_and_tables(tmp_path):
    path = tmp_path / "interface.docx"
    document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
      <w:body>
        <w:p><w:r><w:t>6.10 电子病历数据采集</w:t></w:r></w:p>
        <w:tbl><w:tr>
          <w:tc><w:p><w:r><w:t>参数代码</w:t></w:r></w:p></w:tc>
          <w:tc><w:p><w:r><w:t>字段含义</w:t></w:r></w:p></w:tc>
        </w:tr></w:tbl>
      </w:body>
    </w:document>"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", document_xml)

    text = read_document_text(str(path))
    assert "6.10 电子病历数据采集" in text
    assert "参数代码\t字段含义" in text
