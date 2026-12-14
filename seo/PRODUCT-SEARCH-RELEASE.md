# 제품 검색 노출: 신규 MSDS 발행 점검

목표: `조광페인트 신나 374 MSDS`처럼 검색하면 홈페이지 대신 기존 제품 상세 URL을 검색엔진이 발견하고 이해할 수 있는 구조를 유지한다.

- 홈페이지 → 제조사별 자료실 → 제조사 목록(페이지 이동 링크 포함) → 개별 제품 상세. 제품 상세는 처음부터 HTML에 존재하고 기존 URL을 유지한다.
- 상세 제목과 H1은 제조사, 제품명, MSDS를 포함한다. 제품별 공식 문서 링크와 기존 제품코드·농도·언어를 보존한다. 근거가 없는 별칭, 번역, 코드, 문서번호, 개정일 또는 평가를 자동으로 만들지 않는다.
- 크롤링 가능한 제조사 링크가 있고 제목과 H1이 일치하며 자기 자신을 대표 URL로 지정한 상세만 기존 XML 사이트맵에 보완한다. 별칭과 noindex는 건드리지 않는다. 기존 사이트맵 항목을 자동 삭제하지 않는다.

## 운영 설치와 첫 점검

1. 스크립트를 **사이트 밖**(예: `$HOME/msdsmoa-tools`)에 둔다.
2. 배포 체크아웃이나 서버의 웹 루트를 대상으로 읽기 전용 점검을 한다.

```bash
python3 "$HOME/msdsmoa-tools/product-search-release.py" /var/www/msdsmoa --report "$HOME/msdsmoa-tools/search-release-report.json"
```

3. 보고서에 계획된 변경이 있다면 내용을 확인한 뒤 `--apply`로 반영한다. 기본 50파일 상한. 변경 전 원본을 사이트 밖 `/var/tmp`에 보관한다. 검토 대상은 임의로 수정하지 않는다. `NO CHANGES NEEDED`는 오류가 아니라 기존 구조가 수정 요건을 이미 만족한다는 뜻이다. `missing_local_file`나 `sitemap_url_needs_review`는 수동 확인 대상이다.
4. 제품 추가용 패키지를 실행할 때는 **상품 파일, 제조사 목록, 마지막 사이트맵 생성이 완료된 다음** 이 검사를 마지막 단계로 실행한다. 예전 누적 ZIP 전체를 재배포하지 않는다.

```bash
sudo python3 "$HOME/msdsmoa-tools/product-search-release.py" /var/www/msdsmoa \
  --require products/c1e52a86fa7bfab589ac8617.html --apply
```

위 URL은 기존 샘플이다. 신규 등록 때에는 그 제품의 상대경로로 교체한다. 여러 건이면 `--require`를 반복한다. 제조사 목록에서 발견되지 않거나 상세의 표준 조건이 불충분하면 쓰기 전에 중단한다. 스크립트는 검색엔진의 색인·순위·실제 유입을 보장하거나 Search Console에 자동 제출하지 않는다. 배포 후 확인은 Search Console의 URL 검사와 검색어/페이지별 노출·클릭에서 한다.

## 검증 범위

실제 공개 신나 374 상세와 5개 제조사 목록·47개 상세 파일 표본, 운영 사이트맵 목록에서 점검했다. 별도 테스트에서는 신규 제품의 2페이지 목록 발견, 제목·H1 보완, 읽을 수 있는 일반 링크 문구로 변경, 사이트맵 보완, 별칭/noindex 유지, 재실행 불변을 확인했다. 서버의 45,673개 상세 HTML을 전수 검사한 결과는 아니다. 첫 서버 읽기 전용 점검에서 그 결과를 확인한다.

[고정 버전 스크립트](https://raw.githubusercontent.com/kokjp92-cell/msds-site/af1ad5aa7b28b2f5768d6377e3899473e6db04a2/seo/product-search-release.py)
