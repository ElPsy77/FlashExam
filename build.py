"""Собирает FlashExam.html из src/template.html и src/questions.json."""
import json
from pathlib import Path

root = Path(__file__).parent
data = json.loads((root / "src/questions.json").read_text(encoding="utf-8-sig"))
for q in data:
    assert q["question"].strip() and q["answers"], f"Вопрос {q['id']}: нет текста или ответа"
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
# "<" экранируется, чтобы текст вопроса не мог закрыть тег <script>
blob = blob.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
page = (root / "src/template.html").read_text(encoding="utf-8")
assert page.count("/*DATA*/[]") == 1
(root / "FlashExam.html").write_text(page.replace("/*DATA*/[]", blob), encoding="utf-8")
print(f"FlashExam.html: {len(data)} вопросов")
