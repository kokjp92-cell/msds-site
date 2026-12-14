#!/usr/bin/env python3
"""Publish the verified original Sika and Chokwang case notes on five pages."""
import argparse, hashlib, os, stat, sys, tempfile
from pathlib import Path

EDITS = [('index.html', '3e5b2e74ddb2cd57372ad20244904ecffd21924cd3aad528bbbd57460abab1bc', '43587183f2830bceea91a78647c40419e5631e3e3f31ca15036b9f3048a52652', '<p class="quality-nav"><a href="/msds-reviewed-examples.html#reviewed-documents-v1">원문 대조 제품 36건 보기</a></p>', '<p class="quality-nav"><a href="/msds-reviewed-examples.html#sika-e-lining-v1">같은 개정일인데 다른 문서: 씨카 A/B</a> · <a href="/msds-reviewed-examples.html#ckpc-twin-check-v1">조광페인트 신나 374: 제품코드로 원문 찾기</a></p>\n<p class="quality-nav"><a href="/msds-reviewed-examples.html#reviewed-documents-v1">원문 대조 제품 36건 보기</a></p>'), ('msds-reviewed-examples.html', '9d2676202b8d69c2a4cc2c14b6fa286c9cfc5ee336c7f055fdfc5494285ccbe5', 'a5e2ff2935ed550e1db7f55402e6f0d36d0ce777107168e81bb3877e3adc8ef2', '<section class="card"><h2 id="reviewed-documents-v1">', '<section class="card" aria-labelledby="sika-e-lining-v1">\n <h2 id="sika-e-lining-v1">씨카 Sikafloor E-Lining: 날짜가 같아도 A와 B 문서는 다릅니다</h2>\n <p class="meta">원문 대조 <time datetime="2026-12-14">2026년 12월 14일</time> · 확인 범위: 제조사 국문 문서 첫 페이지의 제품명, 문서번호, 개정일.</p>\n <p><strong>두 용기를 함께 받았다면 한쪽 PDF만 저장하고 끝내지 마세요.</strong> <a href="https://kor.sika.com/ko/construction/46917/46920/sikafloor-e-lining.html">씨카코리아 제품 페이지</a>에는 같은 제품군으로 소개되지만, 국문 MSDS의 첫 페이지에서 A와 B에는 서로 다른 문서번호가 붙습니다. 체크 기준은 파일 이름이나 저장 날짜가 아니라 용기에 표시된 A/B와 원문 첫 장의 제품명입니다.</p>\n <dl>\n  <dt><strong>A 표시 용기 → Sikafloor® E-Lining Part A</strong></dt>\n  <dd>MSDS 번호 <strong>AA09999-0000000244</strong> · 씨카 내부 SDS 번호 100000073117 · <a href="/products/04b52692a4c8838165cbbd87.html">A 상세 및 씨카 원문</a></dd>\n  <dt><strong>B 표시 용기 → Sikafloor® E-Lining Part B</strong></dt>\n  <dd>MSDS 번호 <strong>AA09999-0000000245</strong> · 씨카 내부 SDS 번호 100000073116 · <a href="/products/03476a74df749bf16be335f6.html">B 상세 및 씨카 원문</a></dd>\n </dl>\n <p>두 원문 다 버전 1.0, 최종 개정일 2026-04-02입니다. 즉, <strong>날짜나 버전만 비교하면 문서를 잘못 골라도 알아채기 어렵습니다.</strong> 내부 SDS 번호의 끝자리 순서도 MSDS 번호와 같지 않습니다. 두 번호를 기록한다면 반드시 항목명을 함께 적으세요.</p>\n <p>한쪽 용기 표기를 읽을 수 없거나 번호가 다르면 A/B를 추정하지 말고 납품 공급자에게 그 용기에 해당하는 자료를 확인하세요. 이 사례는 문서 식별을 돕는 자료이며, 적용 적합성 판정이나 제조사 원문을 대신하지 않습니다.</p>\n</section>\n<section class="card" aria-labelledby="ckpc-twin-check-v1">\n <h2 id="ckpc-twin-check-v1">조광페인트 신나: 이름 앞부분보다 제품코드를 먼저 보세요</h2>\n <p class="meta">원문 대조 <time datetime="2026-12-14">2026년 12월 14일</time> · 확인 범위: 공식 목록과 PDF 첫 페이지의 제품명·제품코드·MSDS 번호.</p>\n <p>회사명이 같고 둘 다 ‘신나’로 시작해도 같은 문서가 아닙니다. MSDS 모아는 제품명과 제품코드가 각각 일치하는지 제조사 목록과 PDF에서 확인했습니다.</p>\n <dl>\n  <dt><strong>신나 374 / TTA125</strong></dt>\n  <dd>공식 PDF 첫 페이지 MSDS 번호 AA02666-0000035574. <a href="https://www.ckpc.co.kr/kr/datasearch/msds?searchKey=TTA125">조광페인트 TTA125 목록</a> · <a href="/products/c1e52a86fa7bfab589ac8617.html">신나 374 상세 및 원문</a></dd>\n  <dt><strong>신나 402 (하) / TTA157</strong></dt>\n  <dd>공식 PDF 첫 페이지 MSDS 번호 AA02666-0000003853. <a href="https://www.ckpc.co.kr/kr/datasearch/msds?searchKey=TTA157">조광페인트 TTA157 목록</a> · <a href="https://www.ckpc.co.kr/cm/fileDownMan.ck?attcFilSn=10035">신나 402 (하) 제조사 원문</a></dd>\n </dl>\n <p><strong>한 줄 기록 예시:</strong> 조광페인트 / 용기 표기 신나 374 / 제품코드 TTA125 / 원문 MSDS 번호 AA02666-0000035574. 공급자와 문서 개정일은 사용 중인 제품과 원문에서 따로 확인하세요. 이 예시를 다른 코드의 제품에 복사하지 마세요.</p>\n <p><a href="/msds-document-check.html">내 제품의 라벨과 원문을 대조 기록하기</a></p>\n</section>\n\n<section class="card"><h2 id="reviewed-documents-v1">'), ('products/04b52692a4c8838165cbbd87.html', '17b020b24e7d253e54583216d74c2453e9d2ff4d3963720c1585f77a07af0f96', '0af3450f658d9f4732801776b0481897763564d771edfee8c881f70ee291463e', '<h2>공식 물질안전보건자료</h2>', '<h2>공식 물질안전보건자료</h2><p><strong>A 표시 용기용 문서:</strong> 첫 페이지 제품명이 Part A이고 MSDS 번호는 <strong>AA09999-0000000244</strong>입니다. A와 B의 개정일이 같아도 원문은 다릅니다. <a href="/msds-reviewed-examples.html#sika-e-lining-v1">A/B 원문을 나란히 비교한 기록</a></p>'), ('products/03476a74df749bf16be335f6.html', '1d8dd60c08d7159395686a6276c6fcd0ddd5cf53a16222cf604553ff3b1b7c56', 'ff4b776d741420fdad7a03678f3d66a66bab419b23e55b076b963b06c74cccc8', '<h2>공식 물질안전보건자료</h2>', '<h2>공식 물질안전보건자료</h2><p><strong>B 표시 용기용 문서:</strong> 첫 페이지 제품명이 Part B이고 MSDS 번호는 <strong>AA09999-0000000245</strong>입니다. A와 B의 개정일이 같아도 원문은 다릅니다. <a href="/msds-reviewed-examples.html#sika-e-lining-v1">A/B 원문을 나란히 비교한 기록</a></p>'), ('products/c1e52a86fa7bfab589ac8617.html', 'caba6c4d66c6d62b95ce40dae61ddb3ea5005350bbdde43542ef04318f588e40', '03e07ab7813b36c4b10fd9aabdd9c9cb23b8b502eb94dc7bc93445700ba73689', '<h2>공식 물질안전보건자료</h2>', '<h2>공식 물질안전보건자료</h2><p><strong>신나 374 확인:</strong> 용기 표기와 PDF 첫 페이지의 <strong>TTA125</strong>를 대조하세요. 확인한 원문의 MSDS 번호는 AA02666-0000035574입니다. <a href="/msds-reviewed-examples.html#ckpc-twin-check-v1">같은 제조사의 다른 신나와 구분하는 사례</a></p>')]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('webroot',type=Path)
    parser.add_argument('--apply',action='store_true')
    a=parser.parse_args()
    root=a.webroot.resolve(strict=True)
    plan=[]
    for name,old_hash,new_hash,anchor,replacement in EDITS:
        f=root/name
        if f.resolve()!=f or not f.is_file(): raise ValueError(f'not a site file: {name}')
        old=f.read_bytes()
        h=digest(old)
        if h==new_hash: print('ALREADY',name); continue
        if h!=old_hash: raise ValueError(f'file changed since verification: {name}')
        raw=anchor.encode('utf-8')
        if old.count(raw)!=1: raise ValueError(f'anchor mismatch: {name}')
        new=old.replace(raw,replacement.encode('utf-8'),1)
        if digest(new)!=new_hash: raise ValueError(f'output mismatch: {name}')
        plan.append((name,f,old,new,f.stat()))
        print('READY',name)
    if not a.apply: print(f'DRY RUN OK: {len(plan)} files'); return
    if not plan: print('ALREADY APPLIED'); return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-original-cases-',dir='/var/tmp'))
    staged=[]
    try:
        for name,f,old,new,st in plan:
            copy=backup/name
            copy.parent.mkdir(parents=True,exist_ok=True)
            copy.write_bytes(old)
            with tempfile.NamedTemporaryFile(dir=f.parent,prefix='.msdsmoa-ed-',delete=False) as tmp:
                staged.append((Path(tmp.name),f))
                tmp.write(new);tmp.flush();os.fsync(tmp.fileno())
                now=os.fstat(tmp.fileno())
                if (now.st_uid,now.st_gid)!=(st.st_uid,st.st_gid):
                    os.fchown(tmp.fileno(),st.st_uid,st.st_gid)
                os.fchmod(tmp.fileno(),stat.S_IMODE(st.st_mode))
        if any(f.read_bytes()!=old for _,f,old,_,_ in plan):
            raise ValueError('site changed while staging; no edits made')
        print('Backup:',backup,flush=True)
        for tmp,f in staged: os.replace(tmp,f)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError) as e: sys.exit(f'STOP: {e}')
