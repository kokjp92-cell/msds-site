import argparse
import html
import re
import os
from pathlib import Path
import shutil
import tempfile

DESCRIPTIONS = {'calcium-chloride-msds.html': ('국내 공급 염화칼슘의 고체·액상·혼합제설제 MSDS를 구분하고 제품명·공급자·함량·문서 날짜를 대조하세요.', '제설용·공업용 염화칼슘 MSDS를 공급사와 제품 형태별로 찾으세요. 고체, 액상, 혼합제설제를 구분하고 납품 라벨에 표시된 제품명과 함량을 공급사 문서의 기재 내용과 대조할 수 있습니다.'), 'gasoline-msds.html': ('보통·고급 휘발유와 항공용 제품의 제조사 공식 MSDS 경로를 확인하세요.', '보통·고급 휘발유와 항공용 제품의 MSDS를 제조사별로 찾으세요. 연료의 용도와 등급, 실제 공급사를 납품 자료에서 확인하고 해당 제품의 공식 문서 경로로 이동할 수 있습니다.'), 'manufacturer-dana.html': ('단아 물질안전보건자료(MSDS·SDS) 1건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '단아 먹물의 물질안전보건자료(MSDS) 등록 정보와 공개 보관 문서로 이동하는 방법을 확인하세요. 사용 중인 제품의 라벨과 원문에 표시된 제품명, 공급사 및 작성·개정일을 대조할 수 있습니다.'), 'manufacturer-dyepoxy.html': ('동양에폭시 물질안전보건자료(MSDS·SDS) 85건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '동양에폭시 주입기 세척제, DY-202 친환경 타일용 접착제(유성), DU-1000 등의 MSDS를 찾으세요. 포장의 제품 코드와 용도 표기를 대조한 뒤 제품별 공식 자료로 이동할 수 있습니다.'), 'manufacturer-hanwha-solutions.html': ('한화솔루션 물질안전보건자료(MSDS·SDS) 11건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '한화솔루션의 CCBA-8725BK, CCBA-8735BK, CHBA-8241BK 등 등록 제품의 MSDS를 모델별로 확인하세요. 이름이 비슷한 제품은 라벨의 전체 코드와 등급을 대조한 뒤 원문을 선택할 수 있습니다.'), 'manufacturer-hanwha-totalenergies.html': ('한화토탈에너지스 물질안전보건자료(MSDS·SDS) 13건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '한화토탈에너지스 1,3-부타디엔과 410G, 4141C 등 등록 제품의 물질안전보건자료를 검색하세요. 납품 자료에 적힌 물질명이나 제품 등급을 확인한 뒤 일치하는 공급사 문서로 이동할 수 있습니다.'), 'manufacturer-one-polymer.html': ('원폴리머 물질안전보건자료(MSDS·SDS) 1건입니다. 제품명·등급·언어를 확인하고 공개 보관 원문과 문서 작성·개정일을 확인하세요.', '원폴리머 파워 더스트(POWER DUST)의 MSDS 등록 정보와 공개 보관 원문을 확인하세요. 한글명과 영문명을 실제 제품 라벨과 대조한 후, 원문에 표시된 공급사와 작성·개정일도 확인할 수 있습니다.'), 'manufacturer-sungjin-chem.html': ('성진켐 물질안전보건자료(MSDS·SDS) 1건입니다. 제품명·등급·언어를 확인하고 공개 보관 문서로 이동하세요.', '성진켐 스피드 세탁세제의 물질안전보건자료(MSDS) 등록 정보와 보관 문서 경로를 확인하세요. 실제 사용 제품의 이름과 공급사를 라벨에서 확인하고 원문의 제품 정보와 문서 날짜를 대조할 수 있습니다.'), 'manufacturer-taejin.html': ('태진상사 물질안전보건자료(MSDS·SDS) 159건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '태진상사의 요소, 희석한황산 pH 4, 크리스탈바이올렛용액 등 등록 시약의 MSDS를 검색하세요. 제품명이 비슷한 경우 포장에 표시된 농도와 등급까지 확인하고 일치하는 공식 문서로 이동할 수 있습니다.'), 'manufacturer-youngjin-chemical.html': ('영진 물질안전보건자료(MSDS·SDS) 23건입니다. 제품명·등급·언어를 확인하고 제조사 공식 문서로 이동하세요.', '영진의 피로인산나트륨 10수염, 트리폴리인산나트륨, 제3인산칼륨 등 제품의 물질안전보건자료를 찾으세요. 물질명과 수화물 표기를 라벨과 대조한 뒤 제조사 공식 자료를 선택할 수 있습니다.'), 'products/1b163d5252d4cfe939f4db90.html': ('KCC 숲으로광택플러스(반광)-I-NC0272 MSDS 다운로드. 문서 언어 국문(KOR), 적용 국가 한국(KOR). 제품명·공급자·개정일을 원문 및 납품 라벨과 대조하세요.', 'KCC 숲으로광택플러스(반광)-I-NC0272의 한국용 국문 MSDS를 확인하세요. 용기 라벨의 반광 표기와 NC0272 식별 정보를 원문 제품명과 대조하고 공급사·개정일을 확인할 수 있습니다.'), 'products/9cbd0a79a89584099ce853be.html': ('GS칼텍스 톨루엔 물질안전보건자료(MSDS)와 제조사 공식 자료 경로를 확인하세요.', 'GS칼텍스 톨루엔의 물질안전보건자료(MSDS) 상세 페이지입니다. 같은 물질명의 다른 공급사 자료와 구분할 수 있도록 제품 라벨과 원문의 제조·공급사 표기를 대조하고 공식 자료 경로를 확인하세요.'), 'products/a13af4f61f37cef1f27fbb2b.html': ('KCC 프라임코트-USS MSDS 다운로드. 문서 언어 국문(KOR), 적용 국가 한국(KOR). 제품명·공급자·개정일을 원문 및 납품 라벨과 대조하세요.', 'KCC 프라임코트-USS의 한국용 국문 MSDS를 확인하세요. 납품 라벨의 전체 제품명과 USS 표기를 공급사 원문의 제품 정보와 대조하고, 개정일과 적용 국가도 함께 확인할 수 있습니다.'), 'products/a6723cf76ab8ce91fec87d5d.html': ('노루페인트 애니탄 2740 (반광) (주제) (덕성 적색 G-30) MSDS 다운로드. 제품코드 PUG105941. 원문에서 제품명·공급자·개정일을 납품 라벨과 대조하세요.', '노루페인트 애니탄 2740 반광 주제 덕성 적색 G-30의 MSDS 상세입니다. 제품코드 PUG105941을 용기 라벨과 대조하고 색상·광택이나 주제·경화제 구분이 다른 문서와 구별해 원문을 확인하세요.'), 'products/fe181c8bded90fda35856dd4.html': ('조선선재 CR-14 물질안전보건자료(MSDS)와 제조사 공식 자료 경로를 확인하세요.', '조선선재 CR-14 용접재료의 물질안전보건자료(MSDS) 상세입니다. 포장에 표시된 CR-14 모델명과 제조사를 원문 제품 정보와 대조하고, 해당 제조사 공식 자료 경로에서 문서를 확인하세요.')}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    changes = []
    tag_pattern = re.compile(rb'<meta\s+name="description"\s+content="([^"]*)"', re.I)
    for filename, (previous, description) in DESCRIPTIONS.items():
        path = root / filename
        original = path.read_bytes()
        matches = list(tag_pattern.finditer(original))
        if len(matches) != 1:
            parser.error(f"Expected one meta description in {filename}")
        current = html.unescape(matches[0][1].decode("utf-8"))
        if current == description:
            continue
        if current != previous:
            parser.error(f"Description changed since audit: {filename}")
        start, end = matches[0].span(1)
        result = original[:start] + html.escape(description, quote=True).encode("utf-8") + original[end:]
        changes.append((path, original, result))
    print(f"To update: {len(changes)} files.")
    if not args.apply or not changes:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-bing-meta-", dir=root.parent))
    with tempfile.TemporaryDirectory(prefix=".bing-meta-", dir=root) as stage:
        for path, original, result in changes:
            relative = path.relative_to(root)
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            staged = Path(stage) / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(result)
            shutil.copystat(path, staged)
            if os.geteuid() == 0:
                stat = path.stat()
                os.chown(staged, stat.st_uid, stat.st_gid)
        for path, original, _ in changes:
            if path.read_bytes() != original:
                parser.error(f"{path.name} changed during installation")
        for path, _, _ in changes:
            os.replace(Path(stage) / path.relative_to(root), path)
    print(f"APPLIED {len(changes)} files. Backup: {backup}")


if __name__ == "__main__":
    main()
