import argparse
import re
import xml.etree.ElementTree as ET
import os
from pathlib import Path
import shutil
import tempfile

PAGE = '<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>냉매·산업용 가스 MSDS 찾기 | MSDS 모아</title>\n<meta name="description" content="후성 R-410A·R-32·R-134a 등 국문 냉매 MSDS와 코리아에어텍 기체질소·액화질소 문서를 찾으세요. 냉매 번호, 공급사, 가스 형태를 용기 라벨과 대조하는 방법도 안내합니다.">\n<link rel="canonical" href="https://msdsmoa.com/gas-msds-guide.html">\n<link rel="icon" href="/favicon.svg">\n<style>*{box-sizing:border-box}body{margin:0;color:#17323c;background:#f4f7f8;font:16px/1.85 system-ui,sans-serif} .wrap{width:min(960px,calc(100% - 40px));margin:auto}header{background:#102c35;color:white;padding:22px 0}header a{color:#a7ebd4}nav{display:flex;gap:20px;flex-wrap:wrap}main{padding:32px 0 56px}h1{font-size:clamp(26px,4vw,38px);line-height:1.35}h2{font-size:23px;margin-top:32px;line-height:1.4}a{color:#08664f;text-underline-offset:4px}article,.card{background:white;border:1px solid #d5e2e6;border-radius:14px;padding:clamp(20px,4vw,36px);margin:20px 0}p{max-width:76ch}table{width:100%;border-collapse:collapse;display:block;overflow:auto}th,td{border:1px solid #c4d4d9;padding:12px;text-align:left}th{background:#eaf4f1}.callout,.example{padding:18px;background:#edf7f4;border-left:4px solid #118367}.meta{font-size:14px;color:#49636c}label{display:block;font-weight:600;margin:16px 0 6px}input,select,textarea,button{font:inherit}input,textarea{width:100%;padding:12px;border:1px solid #8aa4ac;border-radius:8px}button,.button{display:inline-block;padding:10px 18px;background:#a7ebd4;border:1px solid #72c8ac;border-radius:8px;color:#17323c;cursor:pointer;text-decoration:none;margin:12px 8px 0 0}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}input[type=checkbox]{width:auto}footer{border-top:1px solid #d5e2e6;padding:24px 0} :focus-visible{outline:3px solid #057abd;outline-offset:3px}@media(max-width:600px){.grid{grid-template-columns:1fr}}@media print{header,footer,button{display:none}body{background:white}article,.card{border:0;padding:0}}</style></head><body>\n<header><nav class="wrap" aria-label="상단 메뉴"><a href="/">MSDS 모아</a><a href="/manufacturers.html">제조사별 자료실</a><a href="/msds-practical-guides.html">문서 확인 가이드</a></nav></header>\n<main class="wrap">\n<h1>냉매·산업용 가스 MSDS 찾기</h1>\n<p>냉매는 용기에 적힌 <strong>냉매 번호와 공급사</strong>로, 산업용 가스는 <strong>가스 이름과 공급 형태</strong>로 MSDS를 고르세요. 같은 번호나 CAS 번호가 표시된 문서도 제품명, 공급사 또는 기체·액화 표기가 다를 수 있습니다.</p>\n<section class="card" aria-labelledby="refrigerants">\n<h2 id="refrigerants">후성 냉매 번호별 국문 MSDS</h2>\n<table><thead><tr><th scope="col">용기 표기</th><th scope="col">제품별 문서</th></tr></thead><tbody>\n<tr><th scope="row">R-410A / K-410A</th><td><a href="/products/9be006c0a1ea91a2e13ed629.html">R-410A</a> · <a href="/products/ea2ba347949941c7f9dbd20f.html">K-410A</a></td></tr>\n<tr><th scope="row">R-32 / K-32</th><td><a href="/products/1bdd89645a8056b99d86d076.html">R-32</a> · <a href="/products/ab65e9799703094d2b745904.html">K-32</a></td></tr>\n<tr><th scope="row">R-22 / K-22</th><td><a href="/products/d380df579fd66c884a819e14.html">R-22</a> · <a href="/products/e881622a3e4e7cbc6ead68c2.html">K-22</a></td></tr>\n<tr><th scope="row">R-134a · R-404A · R-407C · R-507</th><td><a href="/products/d8ba43ee2436d7853aeb1da5.html">R-134a</a> · <a href="/products/1f2336f4f7c3fb54b9de2a24.html">R-404A</a> · <a href="/products/52c81bc5774091bea25e6014.html">R-407C</a> · <a href="/products/510922a4eea3e8983ac9ba3d.html">R-507</a></td></tr>\n</tbody></table>\n<p>R-410A와 K-410A는 후성이 각각 문서를 공개합니다. 라벨에 적힌 표기 그대로 골라 MSDS 1항의 제품명과 공급사를 확인하세요.</p>\n<p><a href="/manufacturer-foosung.html">후성 전체 문서</a> · <a href="/manufacturer-solstice-materials.html">Solstice R-452A·R-1234yf 자료</a> · <a href="/manufacturer-puremann.html">퓨어만 냉매 자료</a></p>\n<p class="meta">원문 출처 <a href="https://www.foosungchem.com/pro/product_ref.asp">후성 냉매 자료실</a> · <a href="https://cooltech.kr/msds/">쿨텍 자료실</a> · <a href="https://puremann.com/referenceroom">퓨어만 자료실</a></p>\n</section>\n<section class="card" aria-labelledby="gases">\n<h2 id="gases">산업용 가스는 기체·액화 표기를 확인하세요</h2>\n<p>예를 들어 코리아에어텍 온산공장의 기체질소와 액화질소는 CAS 번호가 같지만, 공급 형태가 다르고 공식 MSDS도 별도입니다. 장비나 납품 자료에서 공급 공장과 형태를 확인한 뒤 제품 상세에서 원문으로 이동하세요.</p>\n<ul>\n<li><a href="/products/0153353a815e892576e0801d.html">기체질소 · 온산공장</a></li>\n<li><a href="/products/303065e2cc05bc0624ca6e28.html">액화질소 · 온산공장</a></li>\n<li><a href="/products/99dcfa852efaeba8d6c9f639.html">액화질소 · 울산공장</a></li>\n</ul>\n<p>산소, 액화아르곤, 액화 이산화탄소와 드라이아이스는 <a href="/manufacturer-korea-airtech.html">코리아에어텍 자료실</a>에서 확인할 수 있습니다.</p>\n<p class="meta">원문 출처 <a href="https://korea-airtech.co.kr/product/msds.php">코리아에어텍 공장별 MSDS</a></p>\n</section>\n<section class="card" aria-labelledby="next">\n<h2 id="next">찾은 MSDS를 대조하고 정리하기</h2>\n<p><a href="/msds-label-check.html">라벨과 MSDS 원문 대조 방법</a>을 확인하거나, 여러 문서를 <a href="/msds-register/">MSDS 관리대장에서 엑셀로 정리</a>할 수 있습니다. 국문 PDF로 표지 초안을 만들 때는 <a href="/ghs-label.html">GHS 경고표지 도구</a>를 이용하세요.</p>\n</section>\n</main>\n</body></html>\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    changes = []
    guide_url = "/gas-msds-guide.html"
    for filename, anchor in (("index.html", r'<h2 id="moa-guide-title"[^>]*>.*?</h2>'),
                             ("msds-practical-guides.html", r'<h1[^>]*>.*?</h1>')):
        path = root / filename
        original = path.read_bytes()
        page = original.decode("utf-8")
        if guide_url in page:
            continue
        matches = list(re.finditer(anchor,page,re.S))
        if len(matches) != 1:
            parser.error(f"Could not locate the guide heading in {filename}")
        position = matches[0].end()
        link = '<p><a href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a></p>'
        changes.append((path,original,(page[:position]+link+page[position:]).encode()))

    path = root / "sitemap-pages.xml"
    original = path.read_bytes()
    tree = ET.fromstring(original)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    if tree.tag != ns + "urlset":
        parser.error("Expected a page sitemap.")
    known = {node.text for node in tree.findall(f"{ns}url/{ns}loc")}
    new_urls = ["/msds-register/","/ghs-label.html",guide_url]
    missing = [url for url in new_urls if "https://msdsmoa.com"+url not in known]
    if missing:
        marker = b"</urlset>"
        if original.count(marker) != 1:
            parser.error("Could not locate sitemap end.")
        fragment = "".join(f"<url><loc>https://msdsmoa.com{url}</loc></url>\n" for url in missing).encode()
        changes.append((path,original,original.replace(marker,fragment+marker,1)))

    guide = root / guide_url.lstrip("/")
    if guide.exists() and guide.read_bytes() != PAGE.encode():
        parser.error("The gas guide already exists with different content.")
    if not guide.exists():
        changes.insert(0,(guide,None,PAGE.encode()))
    print(f"To update: {len(changes)} files.")
    if not args.apply or not changes:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-discovery-", dir=root.parent))
    with tempfile.TemporaryDirectory(prefix=".discovery-", dir=root) as stage:
        for path, original, result in changes:
            relative = path.relative_to(root)
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            if original is not None:
                shutil.copy2(path, saved)
            staged = Path(stage) / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(result)
            if original is not None:
                shutil.copystat(path, staged)
            else:
                staged.chmod(0o644)
            if original is not None and os.geteuid() == 0:
                stat = path.stat()
                os.chown(staged, stat.st_uid, stat.st_gid)
        for path, original, _ in changes:
            if (path.read_bytes() if path.exists() else None) != original:
                parser.error(f"{path.name} changed during installation")
        for path, _, _ in changes:
            os.replace(Path(stage) / path.relative_to(root), path)
    print(f"APPLIED {len(changes)} files. Backup: {backup}")


if __name__ == "__main__":
    main()
