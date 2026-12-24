"""Собирает FlashExam.html и FlashExam-OCR.html из файлов в папке src."""
import base64
import json
from pathlib import Path

root = Path(__file__).parent
src = root / "src"
vendor = src / "vendor"


def read(path):
    return path.read_text(encoding="utf-8")


def put(page, marker, text):
    assert page.count(marker) == 1, marker
    return page.replace(marker, text)


def script(name):
    text = read(vendor / name)
    assert "</script" not in text.lower() and "<!--" not in text, name
    return text


data = json.loads((src / "questions.json").read_text(encoding="utf-8-sig"))
for q in data:
    assert q["question"].strip() and q["answers"], f"Вопрос {q['id']}: нет текста или ответа"
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
# "<" экранируется, чтобы текст вопроса не мог закрыть тег <script>
blob = blob.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
template = read(src / "template.html")

code = read(src / "ocr-code.html")
code = put(code, "/*TESSERACT*/", script("tesseract.min.js"))
code = put(code, "/*CORE*/", script("tesseract-core-simd-lstm.wasm.js"))
code = put(code, "/*WORKER*/", script("worker.min.js"))
code = put(code, "/*LANG*/", base64.b64encode((vendor / "eng.traineddata.gz").read_bytes()).decode())
text_block = '  <details id="ocr" hidden><summary>Распознанный текст</summary><div id="ocr-text" class="text"></div></details>'

versions = {
    "FlashExam.html": ("", "", ""),
    "FlashExam-OCR.html": (read(src / "ocr-ui.html"), text_block, code),
}
for name, (ui, text, js) in versions.items():
    page = put(template, "<!--OCR_UI-->\n", ui)
    page = put(page, "<!--OCR_TEXT-->\n", text)
    page = put(page, "<!--OCR_CODE-->\n", js)
    page = put(page, "/*DATA*/[]", blob)
    (root / name).write_text(page, encoding="utf-8")
    print(f"{name}: {len(data)} вопросов, {len(page.encode()) / 1e6:.1f} МБ")
