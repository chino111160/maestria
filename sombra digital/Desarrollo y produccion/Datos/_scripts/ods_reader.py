"""Minimal ODS reader: returns {sheet: list of rows (list of cell strings)}.
Handles repeated rows/columns and cells with formula errors (kept as text)."""
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
}
T = "{%s}" % NS["table"]
O = "{%s}" % NS["office"]
X = "{%s}" % NS["text"]
MAX_REPEAT = 200  # trailing empty rows/cols are repeated thousands of times


def _cell_value(c):
    vt = c.get(O + "value-type")
    if vt in ("float", "percentage", "currency"):
        return c.get(O + "value")
    if vt == "date":
        return c.get(O + "date-value")
    if vt == "time":
        return c.get(O + "time-value")
    if vt == "boolean":
        return c.get(O + "boolean-value")
    txt = " ".join("".join(p.itertext()) for p in c.findall(X + "p"))
    return txt or None


def read_ods(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("content.xml"))
    out = {}
    for tbl in root.iter(T + "table"):
        rows = []
        for row in tbl.iter(T + "table-row"):
            cells = []
            for c in row:
                if c.tag not in (T + "table-cell", T + "covered-table-cell"):
                    continue
                n = int(c.get(T + "number-columns-repeated", "1"))
                v = _cell_value(c)
                cells.extend([v] * min(n, MAX_REPEAT))
            while cells and cells[-1] in (None, ""):
                cells.pop()
            n = int(row.get(T + "number-rows-repeated", "1"))
            rows.extend([cells] * min(n, MAX_REPEAT if cells else 1))
        while rows and not rows[-1]:
            rows.pop()
        out[tbl.get(T + "name")] = rows
    return out
