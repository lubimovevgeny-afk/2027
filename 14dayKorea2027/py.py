from pathlib import Path
import base64
import hashlib
import re
from zipfile import ZipFile, ZIP_DEFLATED

folder = Path(__file__).resolve().parent
source = folder / "index.html"
page = source.read_text(encoding="utf-8")
images = {}

def save_image(match):
    kind, encoded = match.groups()
    data = base64.b64decode(encoded, validate=True)
    extension = "jpg" if kind == "jpeg" else kind
    name = hashlib.sha256(data).hexdigest()[:16] + "." + extension
    images[name] = data
    return name

page = re.sub(
    r"data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)",
    save_image,
    page,
)

for pattern in (
    r"<svg\b[^>]*>.*?</svg\s*>",
    r"<div class=si-client-actions-container>.*?(?=<div class=sidebar-container>)",
    r"<div class=si-trip-price>.*?</div>",
    r"<footer class=public-footer>.*?</footer>",
    r'<div class=day-label-container>\s*<div class=day-label>\s*'
    r'<span title="Памятка участника">Памятка участника</span>\s*</div>\s*</div>',
):
    page = re.sub(pattern, "", page, flags=re.S | re.I)

page = page.replace("Памятка участника", "")

archive = folder / "Askold-2027.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as out:
    out.writestr("index.html", page)
    for name, data in images.items():
        out.writestr(name, data)

with ZipFile(archive) as check:
    html = check.read("index.html").decode("utf-8")
    refs = set(re.findall(r"\b[0-9a-f]{16}\.(?:jpg|png|webp)\b", html))
    assert refs == set(check.namelist()) - {"index.html"}
    assert len(refs) == 122 and check.testzip() is None

print(f"Готово: {archive}")
print("Проверены все 122 изображения.")