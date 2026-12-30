import argparse
from html import escape, unescape
import os
from pathlib import Path
import re
import shutil
import tempfile

GUIDES = {
    "msds-practical-guides.html": (
        "제품 라벨과 MSDS 원문 1항에서 제품명·공급사·제품코드를 먼저 대조하세요. 일치하면 원문에 표시된 개정일·언어·적용 범위와 실제 작업에 필요한 항목을 확인하세요.",
        "제품 라벨과 MSDS 원문 1항에서 제품명·공급사·제품코드를 대조하는 방법입니다. 개정일, 언어, 주제·경화제 구분을 실제 등록 사례로 확인하세요.",
    ),
    "msds-label-check.html": (
        "용기 라벨의 제품명·공급사·제품 식별정보를 MSDS 원문 1항과 비교하세요. 제품명이 비슷하면 등급·제품코드·구성품 표시까지 대조하세요.",
        "용기 라벨의 제품명·공급사·제품코드를 MSDS 1항과 대조하는 방법입니다. 이름이 비슷한 제품과 제조사·공급사가 다르게 표시된 사례를 확인하세요.",
    ),
    "msds-components.html": (
        "도료나 접착제의 주제와 경화제는 각 용기에 적힌 제품명·코드로 문서를 찾으세요. 혼합 후 자료가 필요하다면 문서가 실제 혼합물과 작업 단계에 적용되는지 공급사에 확인하세요.",
        "도료·접착제의 주제와 경화제는 구성품별 이름과 코드로 MSDS를 찾으세요. 혼합 전후 문서의 적용 범위와 공급사 문의 요령을 안내합니다.",
    ),
    "msds-reading-order.html": (
        "제품 확인은 1항, 주요 유해성은 2항, 취급·보관은 7항, 노출 방지와 보호구는 8항에서 찾으세요. 응급조치·화재·누출 대응은 각각 4항·5항·6항을 확인하세요.",
        "MSDS에서 제품 정보는 1항, 유해성은 2항, 취급·보관은 7항, 보호구는 8항에서 확인하세요. 응급조치·화재·누출 정보가 있는 항목도 안내합니다.",
    ),
    "msds-version-language.html": (
        "MSDS 판본을 비교할 때는 자료실 게시일과 PDF 원문의 최종 개정일·개정번호를 구분하세요. 원문 언어와 적용 국가도 함께 확인하세요.",
        "자료실 게시일과 MSDS 원문의 작성일·최종 개정일·개정번호를 구분하세요. 언어와 적용 국가가 다른 SDS를 비교하는 방법을 사례로 확인할 수 있습니다.",
    ),
}

def replace_once(text, pattern, replacement):
    updated, count = re.subn(pattern, replacement, text, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, found {count}")
    return updated

def metadata(text, key, value, field="name"):
    pattern = rf'(<meta {field}="{re.escape(key)}" content=")[^"]*(")'
    return replace_once(text, pattern, lambda m: m[1] + escape(value, quote=True) + m[2])

def guide(text, answer, description):
    text = replace_once(text, r'(<h1[^>]*>.*?</h1>\s*)<p>.*?</p>',
                        lambda m: m[1] + '<p>' + escape(answer) + '</p>')
    text = metadata(text, "description", description)
    if 'property="og:description"' in text:
        text = metadata(text, "og:description", description, "property")
    return text

def horiba(text):
    fields = dict((name, unescape(value).strip()) for name, value in
                  re.findall(r'<dt>([^<]+)</dt>\s*<dd>([^<]+)</dd>', text))
    if fields.get("제조사·공급사") != "HORIBA" or fields.get("문서 범위") != "영문 MSDS · PDF":
        raise ValueError("Unexpected HORIBA publisher or document language")
    code = fields["제품코드"]
    product = fields["제품명"].removesuffix(f" ({code})")
    name = product if len(product) <= 32 else re.split(r"\(", product, maxsplit=1)[0].strip()
    title = f"HORIBA {name} 영문 MSDS | MSDS 모아"
    description = f"HORIBA {product}의 영문 MSDS PDF와 제조사 자료 페이지를 확인하세요. 제품코드 {code}."
    text = replace_once(text, r'<title>[^<]*</title>', lambda m: f'<title>{escape(title)}</title>')
    text = metadata(text, "description", description)
    text = metadata(text, "og:title", title, "property")
    return metadata(text, "og:description", description, "property"), title

def publish(path, payload):
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(payload)
        shutil.copystat(path, temp)
        if os.geteuid() == 0:
            owner = path.stat()
            os.chown(temp, owner.st_uid, owner.st_gid)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    targets = {}
    def prepare(name, transform):
        path = root / name
        old = path.read_bytes()
        new = transform(old.decode("utf-8")).encode("utf-8")
        if old != new:
            targets[path] = old, new

    for name, copy in GUIDES.items():
        prepare(name, lambda text: guide(text, *copy))
    catalog = (root / "manufacturer-horiba.html").read_text()
    detail = list(dict.fromkeys(re.findall(r'href="/(products/[a-f0-9]+\.html)"', catalog)))
    if len(detail) != 43:
        raise ValueError(f"Expected 43 reviewed HORIBA pages, found {len(detail)}")
    titles = set()
    def prepare_horiba(text):
        new, title = horiba(text)
        if title in titles:
            raise ValueError(f"Duplicate title: {title}")
        titles.add(title)
        return new
    for name in detail:
        prepare(name, prepare_horiba)
    print(f"Reviewed {len(GUIDES)} guides and {len(detail)} HORIBA pages. To update: {len(targets)} files.")
    if not args.apply or not targets:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-ai-search-answers-", dir=root.parent))
    written = []
    try:
        for path, (old, new) in targets.items():
            if path.read_bytes() != old:
                raise RuntimeError(f"Concurrent change: {path}")
            saved = backup / path.relative_to(root)
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            publish(path, new)
            written.append((path, old))
    except BaseException:
        for path, original in reversed(written):
            publish(path, original)
        raise
    print(f"APPLIED {len(written)} files. Backup: {backup}")

if __name__ == "__main__":
    main()
