import argparse
import os
import re
from pathlib import Path
import shutil
import tempfile

STYLE = """<style id="register-guide-style-v2">
#register-guide-v2 h3{margin:1.4rem 0 .45rem;font-size:1.05rem}
#register-guide-v2 .register-preview{margin:1.4rem 0 0}
#register-guide-v2 .register-preview figcaption{font-weight:700;margin-bottom:.6rem}
#register-guide-v2 .register-sheets{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#register-guide-v2 .register-sheet{overflow:hidden;border:1px solid #cbded7;border-radius:9px;background:#f9fcfb}
#register-guide-v2 .register-sheet p{padding:9px 12px;margin:0;font-size:.88rem}
#register-guide-v2 .sheet-name{display:block;background:#dceee5;padding:8px 12px;font-weight:700}
#register-guide-v2 table{width:100%;border-collapse:collapse;font-size:.94rem}
#register-guide-v2 th,#register-guide-v2 td{border:1px solid #d5e2df;padding:9px 11px;text-align:left;vertical-align:top;overflow-wrap:anywhere}
#register-guide-v2 thead th{background:#e6f2ec}
#register-guide-v2 tbody th{background:#f3f8f6}
#register-guide-v2 .guide-step{width:24%}
#register-guide-v2 .law-topic{width:26%}
#register-guide-v2 .law-ref{display:block;margin-top:4px;font-size:.87rem}
#register-guide-v2 details{margin-top:14px}
#register-guide-v2 summary{min-height:44px;align-content:center;font-size:.95rem}
@media(max-width:600px){
 #register-guide-v2 .register-sheets{grid-template-columns:1fr}
 #register-guide-v2 th,#register-guide-v2 td{padding:8px;font-size:.88rem}
 #register-guide-v2 .guide-step,#register-guide-v2 .law-topic{width:32%}
}
</style>"""

GUIDE = """  <section id="register-guide-v2" aria-labelledby="register-guide-title">
    <h2 id="register-guide-title">관리대장 만드는 방법</h2>
    <table aria-label="관리대장 만드는 순서">
      <thead><tr><th scope="col" class="guide-step">단계</th><th scope="col">할 일</th></tr></thead>
      <tbody>
        <tr><th scope="row">1. PDF 첨부</th><td>텍스트를 선택할 수 있는 MSDS PDF를 여러 개 첨부하세요. 파일당 30MB, 150쪽까지 읽을 수 있습니다.</td></tr>
        <tr><th scope="row">2. 원문과 대조</th><td>‘PDF 원문 열기’와 항목별 ‘근거’를 보고 추출값을 수정하세요. 사용량과 사용장소는 직접 입력합니다.</td></tr>
        <tr><th scope="row">3. 엑셀 저장</th><td>‘엑셀 다운로드’를 누르면 PDF 한 개당 한 행이 만들어집니다. 한 PDF에 여러 제품이 있으면 제품별 파일을 준비하세요.</td></tr>
      </tbody>
    </table>

    <figure class="register-preview">
      <figcaption>엑셀 파일에 들어가는 두 시트 · 예시</figcaption>
      <div class="register-sheets">
        <div class="register-sheet">
          <strong class="sheet-name">MSDS 관리대장</strong>
          <table aria-label="관리대장 시트 일부">
            <thead><tr><th scope="col">제품명</th><th scope="col">사용장소</th><th scope="col">법적 정보</th></tr></thead>
            <tbody><tr><td>예시 제품 A</td><td>세척실</td><td>MSDS 15항 발췌</td></tr></tbody>
          </table>
          <p>제품·성분 정보, 현장 입력값, 위험성평가 참고자료, 화재대처 정보를 한 행에 정리합니다.</p>
        </div>
        <div class="register-sheet">
          <strong class="sheet-name">추출 근거</strong>
          <table aria-label="추출 근거 시트 일부">
            <thead><tr><th scope="col">항목</th><th scope="col">페이지</th><th scope="col">발췌 내용</th></tr></thead>
            <tbody><tr><td>제품명</td><td>1쪽</td><td>제품명 · 예시 제품 A</td></tr></tbody>
          </table>
          <p>어느 PDF의 몇 쪽에서 가져왔는지와 사용자가 수정한 항목을 확인할 수 있습니다.</p>
        </div>
      </div>
    </figure>

    <h3>법적 정보 읽는 법</h3>
    <p>엑셀의 ‘법적 정보’에는 MSDS 15항 발췌가 들어갑니다. 현장 적용 여부는 <strong>3항의 성분명·CAS 번호·함유량, 실제 작업과 노출 조건</strong>을 해당 법령과 대조해 확인하세요.</p>
    <table aria-label="산업안전보건법 주요 확인 항목">
      <thead><tr><th scope="col" class="law-topic">항목</th><th scope="col">현장에서 확인할 내용</th></tr></thead>
      <tbody>
        <tr><th scope="row">작업환경측정<br>(측정)</th><td>별표 21의 유해인자에 노출되는 근로자가 있는 작업장인지 확인합니다. 측정 제외 조건은 시행규칙 제186조에서 함께 확인하세요.<a class="law-ref" href="https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&amp;lsJoLnkSeq=1033353063">산안법 제125조 · 시행규칙 제186조 및 별표 21</a></td></tr>
        <tr><th scope="row">특수건강진단<br>(특검)</th><td>별표 22의 유해인자에 노출되는 업무에 종사하는 근로자가 있는지 확인합니다.<a class="law-ref" href="https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&amp;lspttninfSeq=154553">산안법 제130조 · 시행규칙 제201조 및 별표 22</a></td></tr>
        <tr><th scope="row">특별교육<br>(특별)</th><td>작업자가 실제로 하는 일이 별표 5의 특별교육 대상 작업에 해당하는지 확인합니다. 교육시간은 별표 4, 교육내용은 별표 5를 확인하세요.<a class="law-ref" href="https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&amp;lsJoLnkSeq=1033355051">산안법 제29조 · 시행규칙 제26조 및 별표 4·5</a></td></tr>
      </tbody>
    </table>
    <p>원문이 비어 있거나 현장 조건을 확인하지 못한 항목은 <strong>확인 필요</strong>로 남겨두세요.</p>

    <details>
      <summary>정보가 비어 있거나 PDF를 읽지 못할 때</summary>
      <p>스캔본은 원문을 보며 직접 입력하세요. 암호가 걸린 PDF는 잠금을 해제한 파일을 준비하세요.</p>
      <p>파일은 브라우저에서 처리합니다. 새로고침하거나 페이지를 닫기 전에 결과를 엑셀로 저장하세요.</p>
    </details>
  </section>
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("register_dir", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = args.register_dir.resolve() / "index.html"
    original = path.read_bytes()
    page = original.decode("utf-8")
    if 'id="register-guide-v2"' in page:
        print("Already applied.")
        return
    if 'id="review"' not in page or page.count("</main>") != 1:
        parser.error("Could not locate the management register content.")
    old = re.compile(r'<section id="register-help-v1"[^>]*>.*?</section>', re.S)
    page, replaced = old.subn(lambda _: GUIDE.strip(), page, count=1)
    if not replaced:
        page = page.replace("</main>", GUIDE + "</main>", 1)
    if page.count("</head>") != 1:
        parser.error("Could not locate the document head.")
    result = page.replace("</head>", STYLE + "\n</head>", 1).encode("utf-8")
    if not args.apply:
        print("To update: index.html")
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-register-help-", dir=path.parent.parent.parent))
    shutil.copy2(path, backup / path.name)
    descriptor, filename = tempfile.mkstemp(prefix=".register-help-", dir=path.parent)
    staged = Path(filename)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(result)
        shutil.copystat(path, staged)
        if os.geteuid() == 0:
            stat = path.stat()
            os.chown(staged, stat.st_uid, stat.st_gid)
        if path.read_bytes() != original:
            parser.error("Register page changed during installation.")
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)
    print(f"APPLIED index.html. Backup: {backup}")


if __name__ == "__main__":
    main()
