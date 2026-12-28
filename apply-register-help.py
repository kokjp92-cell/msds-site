import argparse
import os
from pathlib import Path
import shutil
import tempfile

GUIDE = """  <section id="register-help-v1" aria-labelledby="register-help-title">
    <h2 id="register-help-title">관리대장 만드는 방법</h2>
    <ol>
      <li><strong>PDF 첨부</strong> — MSDS PDF를 한 번에 여러 개 선택하세요. 파일당 30MB, 150쪽까지 읽을 수 있습니다.</li>
      <li><strong>원문과 대조</strong> — 각 파일의 ‘PDF 원문 열기’와 항목 아래 ‘근거’를 눌러 값을 비교하세요. 사용량과 사용장소는 직접 입력하고, 추출값도 수정할 수 있습니다.</li>
      <li><strong>엑셀 저장</strong> — 검토가 끝나면 ‘엑셀 다운로드’를 누르세요. PDF 한 개당 한 행이 만들어지므로, 한 PDF에 여러 제품이 들어 있다면 제품별 파일을 준비하세요.</li>
    </ol>
    <details>
      <summary>자동으로 채워지는 항목과 엑셀 구성</summary>
      <p>제품명, 제조·공급사, 제·개정일, 성분명, CAS 번호, 함유량 등을 PDF에서 가져옵니다. 인화점, H-code, 소화제와 법적 정보는 문서에서 인식할 수 있는 경우 함께 표시합니다.</p>
      <p>엑셀의 <strong>MSDS 관리대장</strong> 시트에는 검토한 값이, <strong>추출 근거</strong> 시트에는 항목별 PDF 페이지와 발췌 문구가 담깁니다. 법적 정보는 MSDS 15항 발췌이며, 사업장 적용 여부는 별도로 확인하세요.</p>
    </details>
    <details>
      <summary>정보가 비어 있거나 PDF를 읽지 못할 때</summary>
      <p>값이 비어 있으면 원문에서 확인해 입력하세요. 이미지로 스캔된 PDF는 자동으로 읽기 어려워 직접 입력해야 합니다. 암호가 걸린 PDF는 잠금을 해제한 파일을 준비하세요.</p>
      <p>작업은 브라우저에서 처리합니다. 입력한 내용이 필요하면 페이지를 새로고침하거나 닫기 전에 엑셀로 저장하세요.</p>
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
    if 'id="register-help-v1"' in page:
        print("Already applied.")
        return
    anchor = "</main>"
    if page.count(anchor) != 1 or 'id="review"' not in page:
        parser.error("Could not locate the management register content.")
    result = page.replace(anchor, GUIDE + anchor, 1).encode("utf-8")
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
