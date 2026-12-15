#!/usr/bin/env python3
"""Checked MSDS catalogue additions; preserve split public sitemap, IDs and existing pages."""
import argparse,fcntl,hashlib,json,os,re,stat,tempfile
from pathlib import Path
from html import escape
from urllib.parse import quote,urlsplit
from collections import defaultdict
import xml.etree.ElementTree as ET
BASE='https://msdsmoa.com/'
M_I='manufacturer-interflon.html'
M_K='manufacturer-kluber-korea.html'
DATA={'new': [{'name': 'EFC-PCB', 'exact': 'EFC-PCB', 'company': '이 케미칼', 'code': '', 'submission': '', 'docid': '', 'date': '2023-03-02', 'issue_date': '', 'supplier': '이 케미칼', 'supplier_role': '원문 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=3&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=3', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': 'PCB 세척제', 'aliases': [], 'path': 'products/fdeb751a1e93324ebb997862.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '61014042201c5f54896bb3383fb6614cc4d17d1385da34a7100fce0d5ddcef2c', 'display_source': '유통사 공개 원문 보관본'}, {'name': '245 Sn96.5Ag3.0Cu0.5 Solder Wire', 'exact': '245 Sn96.5Ag3.0Cu0.5 Solder Wire', 'company': 'Alpha Assembly Solutions', 'code': '', 'submission': 'AA02878-0000000061', 'docid': '', 'date': '2024-05-10', 'issue_date': '', 'supplier': 'Alpha Assembly Solutions Inc.', 'supplier_role': '원문 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=5&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=5', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '무연 솔더 와이어', 'aliases': ['케스터 245', 'Kester 245'], 'path': 'products/9010929cb68da4e476cd75f7.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': 'a7efa113cb1002a71bb90d72351ad6e960cb36ed9c90d1aa9a68e8fee11135f1', 'display_source': '유통사 공개 원문 보관본'}, {'name': '186 Flux-pen', 'exact': '186 Flux-pen', 'company': '인터켐코리아', 'code': '', 'submission': '', 'docid': '', 'date': '2021-07-05', 'issue_date': '', 'supplier': '인터켐코리아', 'supplier_role': '원문 공급자', 'manufacturer': 'Alpha Assembly Solutions Inc.', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=6&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=6', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '플럭스 펜', 'aliases': ['알파 186 플럭스펜'], 'path': 'products/881a3b1280973bd9ec14f23d.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '230036d73cdb4332e3cbab8cfe674162dde1e16a1687293b429f8c9d1c636d47', 'display_source': '유통사 공개 원문 보관본'}, {'name': '염화제2철', 'exact': '염화제2철', 'company': '에스엠이교역', 'code': '', 'submission': 'AA07903-0000000002', 'docid': '', 'date': '2022-09-28', 'issue_date': '', 'supplier': '에스엠이교역', 'supplier_role': '원문 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=7&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=7', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '에칭용 약품', 'aliases': [], 'path': 'products/2512a782f95928c213c36b61.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '589214ea9d83e8eb7f8a32b67c7ffa082fc8d409384a7a143f3f31f0aa010161', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'BCS-3000', 'exact': 'BCS-3000', 'company': '바이켐', 'code': '', 'submission': 'AA00629-0000000102', 'docid': '', 'date': '2024-07-30', 'issue_date': '', 'supplier': '바이켐주식회사', 'supplier_role': '원문 공급자', 'manufacturer': '바이켐주식회사', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=8&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=8', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '산업용 세척제', 'aliases': [], 'path': 'products/742691cb13401622e40f0539.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '324a198b0c3b81d880aa6c4191ea5fee8d6c6a2eca9a7a663965c0747a4fe3f9', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'BCS-5000', 'exact': 'BCS-5000', 'company': '바이켐', 'code': '', 'submission': 'AA00629-0000000098', 'docid': '', 'date': '2023-01-02', 'issue_date': '', 'supplier': '바이켐주식회사', 'supplier_role': '원문 공급자', 'manufacturer': '바이켐주식회사', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=9&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=9', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '산업용 세척제', 'aliases': [], 'path': 'products/5bf4fcbaee711eb3b0db7d52.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': 'd6b9fcaedb4a5c2054e61def7ca8e9f4a0ebd3e6e85fc8d9dc862447e66a557e', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'Techspray E-line Flux Remover', 'exact': 'Techspray E-line Flux Remover', 'company': '툴맥스', 'code': '', 'submission': 'AA13228-0000000005', 'docid': '', 'date': '', 'issue_date': '', 'supplier': '툴맥스', 'supplier_role': '국내 수입자', 'manufacturer': 'Techspray', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=10&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=10', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다. 원문의 날짜 표기가 일치하지 않아 개정일을 별도로 표시하지 않습니다.', 'priority_group': '플럭스 세척제', 'aliases': ['1621 세척제', '1621'], 'path': 'products/c0f492305f6c09c8e623bea9.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '2f69fba048b34b60d992459f080afdeeb24d73474b02bc1292fff611f79ddb93', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'BCS-NEW1000', 'exact': 'BCS-NEW1000', 'company': '바이켐', 'code': '', 'submission': 'AA00629-0000000001', 'docid': '', 'date': '2025-01-02', 'issue_date': '', 'supplier': '바이켐주식회사', 'supplier_role': '원문 공급자', 'manufacturer': '바이켐주식회사', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=11&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=11', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '산업용 세척제', 'aliases': [], 'path': 'products/1b82b80f37818a2e9ff75ec6.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '63ec7d238243b69b73c6b16fdd9ec51d42450d0031402e837f5f00bcbcab0141', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'Burnley Soldering Paste BSP2E-K', 'exact': 'Burnley Soldering Paste-BSP2E-K', 'company': '송정통상', 'code': '', 'submission': '', 'docid': '', 'date': '', 'issue_date': '', 'supplier': '송정통상', 'supplier_role': '원문 공급자', 'manufacturer': 'G.F. Thompson Company Ltd.', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=12&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=12', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '솔더링 페이스트', 'aliases': ['번리 솔더페이스트'], 'path': 'products/acf5d12fc3b9470e66c5b8ab.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '947ae8aa1d22b3e7bfd61c4d87123f0fb540fcedda41249a1cbd889728012fe8', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'Soldering Paste 135-up78', 'exact': 'Soldering Paste 135-up78', 'company': '툴맥스', 'code': '', 'submission': '', 'docid': '', 'date': '2021-11-01', 'issue_date': '', 'supplier': '툴맥스', 'supplier_role': '국내 수입자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=13&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=13', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '솔더링 페이스트', 'aliases': ['WSR135 135-UP78'], 'path': 'products/6c782e5683e60ce8a2fea54b.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '31e358e33e2eb1fe05db440a61b22ac234dcf11d5543c82a2c0d18bbeb85db08', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'ALPHA UP-78 Paste Flux', 'exact': 'ALPHA® UP-78 Paste Flux', 'company': 'Alpha Assembly Solutions', 'code': '', 'submission': 'AA02878-0000000129', 'docid': '', 'date': '2026-06-08', 'issue_date': '', 'supplier': 'Alpha Assembly Solutions Inc.', 'supplier_role': '원문 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=14&fid=0', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=14', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '페이스트 플럭스', 'aliases': ['알파 UP-78'], 'path': 'products/8ca8a763f503e439916a2ece.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '2347f609d2b2f688eaec47f5889961f8c63258f413e8b73b12c2e35d8f615c27', 'display_source': '유통사 공개 원문 보관본'}, {'name': 'Asahi SCS7 Core Wire', 'exact': 'SCS7 Core Wire', 'company': '선우코리아', 'code': '', 'submission': 'AA11264-0000000001', 'docid': '', 'date': '2026-01-02', 'issue_date': '', 'supplier': '선우코리아', 'supplier_role': '국내 수입자', 'manufacturer': 'Singapore Asahi Chemical & Solder Industries Pte. Ltd.', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.perfect09.com/board/download.php?bdId=perfect09&sno=15&fid=1', 'origin': 'https://www.perfect09.com/board/view.php?bdId=perfect09&sno=15', 'notes': '게시처 퍼펙트공구의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다. 문서번호가 같은 이전 공개본은 별도 등록하지 않습니다. 와이어 규격별 적용 범위는 수입자에게 확인하세요.', 'priority_group': '무연 솔더 와이어', 'aliases': ['아사히 무연납', 'SCS7'], 'path': 'products/2d8d5c8ceb0266a3646b6e85.html', 'maker': '/manufacturer-perfect09.html', 'pdf_sha256': '205a77bb96b8446c0e4780353e0b3abfd177c82d02a4a9b3b0df514ac2c98cf5', 'display_source': '유통사 공개 원문 보관본'}, {'name': '일신 폼크리너', 'exact': '일신 폼크리너', 'company': '일신케미칼', 'code': '', 'submission': '', 'docid': '', 'date': '2025-04-16', 'issue_date': '', 'supplier': '주식회사 일신케미칼', 'supplier_role': '원문 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=345', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'notes': '게시처 오성정밀화학의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다.', 'priority_group': '폼 클리너', 'aliases': [], 'path': 'products/d4da2c19ddadc244a86aa349.html', 'maker': '/manufacturer-osung.html', 'pdf_sha256': '6d04a835e684405d6c1030aff42b0a517dfc238d949e31b2604513322ab71e5d', 'display_source': '유통사 공개 원문 보관본'}, {'name': '매직씰 바이오', 'exact': '매직씰 바이오', 'company': '오성정밀화학', 'code': '', 'submission': 'AA01532-0000000026', 'docid': '', 'date': '', 'issue_date': '2013-07-01', 'supplier': '오성정밀화학', 'supplier_role': '원문 공급자', 'manufacturer': '주식회사 탑씰', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=339', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'notes': '게시처 오성정밀화학의 공개 국문 PDF에서 제품 식별과 문서 표기를 확인했습니다. 원문에 표시된 제조·공급자와 게시처는 구분했습니다. 최초 작성일만 확인된 보관본입니다. 매직씰 바이오 홈과 혼동하지 말고 라벨을 대조하세요.', 'priority_group': '실리콘 실란트', 'aliases': ['Magic Seal BIO'], 'path': 'products/138d21f569797dd1cffafeb8.html', 'maker': '/manufacturer-osung.html', 'pdf_sha256': '58f14a733de3032e8e5a3fcdbc6957342a924edd3e10f45c165162a08b077984', 'display_source': '유통사 공개 원문 보관본'}], 'updates': [{'name': 'WD-40 Multi-Use Product (Bulk Liquid)', 'exact': 'WD-40 Bulk Liquid (China Production)', 'company': 'WD-40', 'code': '', 'submission': 'AA00241-0000000187', 'docid': '', 'date': '2022-12-16', 'issue_date': '', 'supplier': '벡스인터코퍼레이션㈜', 'supplier_role': '국내 수입자', 'manufacturer': 'WD-40 Company', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://buhmwoo.com/pdf/bex/MK_WD-40%20Bulk(Rev_4_221216).pdf', 'origin': 'https://buhmwoo.com/bex/msds.php', 'notes': '국내 수입사 벡스가 공개한 중국 생산 벌크 액상 원문입니다. 다른 생산지·형태에 그대로 적용하지 말고 실제 라벨과 공급처를 대조하세요.', 'priority_group': '윤활제', 'aliases': [], 'path': 'products/e6ff899635c4b40afc84eccd.html', 'maker': '/manufacturer-wd40.html', 'pdf_sha256': '74a850944bfcf7dbf5fb59a14ae1a696c2ab19b0a0c5b9bb7e7f2ac86fa059c8', 'display_source': '국내 공식 공급사 공개 원문'}, {'name': 'WD-40 Multi-Use Product (Aerosol)', 'exact': '더블유디-40 (WD-40)', 'company': 'WD-40', 'code': '', 'submission': 'AA00459-0000000004', 'docid': '', 'date': '2026-07-30', 'issue_date': '', 'supplier': '벡스인터코퍼레이션㈜', 'supplier_role': '국내 공급자', 'manufacturer': '', 'version': '', 'language': 'ko', 'country': 'KR', 'url': 'https://buhmwoo.com/pdf/bex/GHS%20MK%20WD-40%20(REV31,%20260730).pdf', 'origin': 'https://buhmwoo.com/bex/msds.php', 'notes': '국내 공급사 벡스의 국문 Rev.31 원문입니다. 벌크 액상 중국 생산품에는 별도 문서가 있습니다.', 'priority_group': '윤활 스프레이', 'aliases': [], 'path': 'products/1cb18668f31468491e08ff72.html', 'maker': '/manufacturer-wd40.html', 'pdf_sha256': 'be7b942777f8b98692fbefaaa34887a3d8de4906a3ac294661c8de1a038ab77e', 'display_source': '국내 공식 공급사 공개 원문'}], 'counts': {'new': 14, 'updates': 2}, 'holds': ['한독 스캔과 동일 제품 후보, 한국알콜 K95 및 기존 금호피앤비 아세톤, 오성 목록의 이미 등록된 제품, 기존 크레텍 BW-100/DR.99는 신규에서 제외.']}
GUARDS={'sitemap-products-003.xml': 'dd7efa2ed49162a96daba70f2d53816ec9b0f985c12613d77b9827057a2602e8', 'sitemap-products-002.xml': '07aa3e132a742a83c45576003c8d95bedb94bdbd883cfcb1ac946d9a44b88710', 'sitemap-products-001.xml': '19cca00ba3e1be60b361842d77c5185e72712f88b4feb3ea9a89c6765c618962', 'manufacturer-osung.html': '64395ff7c30fd51bcc3671855b206be585217164c1a1d59a8c3a12e4eac3a207', 'sitemap.xml': 'f193e166ea98751428f2b640130c92a7d51282a72e8d6d51a7e0c20e14b3dda0', 'manufacturer-wd40.html': 'ded4458421879d6d847b74bfdd662202c8c65aec556acdc6c9396084c33d9905', 'sitemap-pages.xml': '9eb3b3892c6a54588ac8b2f664414a7cd386e2a8e48ea3bc57fad5c8d2857560', 'manufacturers.html': '6d8ef0204c0e33685d816cc39798bce887b3286858fdf4f2840e6f542e4cd66b', 'index.html': '8de5ac5ffc865933690a6aba7789a15e5f379c780ca1a33c3f82464a1edd9450', 'products/1cb18668f31468491e08ff72.html': '3b016ebd9a22af4b5b7cc6bdef7f5f4994e1b6fc932bda54ab4b047483577719', 'products/e6ff899635c4b40afc84eccd.html': 'd858c46fa706586d29507564567815ec2b126f34c0a8e604837dfbe2e468a1b6', 'assets/detail-index-5ff04b6d8f41.js': '5ff04b6d8f41b0fd40329c4c95a95c0337b136a3ffc76fc530a36ecd2e1030ab', 'assets/home-search-64b79b2fad0e.js': '64b79b2fad0ed7f13262cc099be77f7d119091589dbec3b5c1ffe39e1643d77f'}
WANT={'products/fdeb751a1e93324ebb997862.html': '2a3ecd88afa161c7bb1e525d5ace206f6c7efbd495c6143fca851b750c1a6b85', 'products/9010929cb68da4e476cd75f7.html': 'ca47b60fd73abf6225763aafa99f9d2e0ac924bc08706df8806b4b11beaf2b13', 'products/881a3b1280973bd9ec14f23d.html': 'cf1ac12eb7e5f41d7dcbc090195572433de14b530bae417108c6b316935b848d', 'products/2512a782f95928c213c36b61.html': '8af01e77677679273db2ea9f2424895a50ebdd418cf0ef27c2346845ce960d67', 'products/742691cb13401622e40f0539.html': 'd65ce759873c5dbc88e5e648820c8d80a5d030d950f75aa217d31983cc56db5c', 'products/5bf4fcbaee711eb3b0db7d52.html': '1e8fb866dc469e924a76ded028ee97be086c11c633650005f5231b7675f9497a', 'products/c0f492305f6c09c8e623bea9.html': '739797fa4442e15eb449fdedc477d48f5530bd3fc381661d8e0e283394046cd3', 'products/1b82b80f37818a2e9ff75ec6.html': 'ac0c8344adc30528c741d3f90df9ecd166bdc9f00625ee61df150609879bfde4', 'products/acf5d12fc3b9470e66c5b8ab.html': '259ffa5d189a940faba41fe128f16d4fd52ea6376f84a031552d9fd5e7b2adad', 'products/6c782e5683e60ce8a2fea54b.html': 'f87ec267ccb101b6ccad6c6a509d387a2c6779424aade037aecf13118513ee41', 'products/8ca8a763f503e439916a2ece.html': 'b7c8eca5c9b43a7f6465be275b9c1f9074192f4b74c824363d5455f5613933be', 'products/2d8d5c8ceb0266a3646b6e85.html': '4475776496e8284d2253e401661eb90b11c2c7aeea858a4b9f9f7edf05f6731c', 'products/d4da2c19ddadc244a86aa349.html': '0a80882742549d1d2a79e1e11338406add9ca43f2d00c10c969ad62302dd85a3', 'products/138d21f569797dd1cffafeb8.html': '652d0a786af7b8d0636e3f44f570c62071f3c9ac74ba71c0b12dcd436a8cc7ed', 'products/e6ff899635c4b40afc84eccd.html': 'a10560301e53b9180b0d0b7a155244a5f24acf5afa5ccf2389021ec451fb209f', 'products/1cb18668f31468491e08ff72.html': '4c8aee620d75e6c065fa07143b1f74e9a7fb493d9360c4310c3cd7e149443480', 'index.html': 'f01e215f947366ab2207b732c93e41ce2d44b9b12774018b79ebf03cf38a7652', 'assets/home-search-9330c4ce57ac.js': '9330c4ce57acf41248d73c7b7f4adf9c9399339cdc494fe45161dcd2d5f8def8', 'assets/detail-index-ed2f9930629f.js': 'ed2f9930629fd02344b683e654d5234889c6403943b183788dc5755e115e3ce2', 'manufacturers.html': '51a8d404924a964040eaace673d15a22972650125b8eb404e973980d516d27a5', 'manufacturer-perfect09.html': 'e1c8c14e5f2c3eb98bcab17cfeae642c4a88b91d544879f26127ac0a491a4727', 'manufacturer-osung.html': '7621361148be84475c06dbdfd2466ab61e78c6b15a6c7ee2fc97ec2892e63426', 'manufacturer-wd40.html': '72b96b3ca78d3692fb1c0f9a756fd18d54087856c0837472b41ebcd32a4610ff', 'sitemap-pages.xml': '4bb4a4ac2a904f20be153933c98465f8fb71aadb58ec71e702e9fad01dc498a8', 'sitemap-products-003.xml': '3233665ec821068709c2736e3876dd88d712f683788e65c2f1e00e5b4a3012cc'}
SEARCH='assets/home-search-64b79b2fad0e.js'
DETAIL='assets/detail-index-5ff04b6d8f41.js'
OLD='49,448'
NEW='49,462'
ASSETS={'sitemap.xml','sitemap-products-001.xml','sitemap-products-002.xml'}
PERF='manufacturer-perfect09.html'
OSUNG='manufacturer-osung.html'
WD='manufacturer-wd40.html'
NS='http://www.sitemaps.org/schemas/sitemap/0.9'
STYLE='margin:14px 0 10px;padding:12px 14px;border:1px solid #bfdbfe;border-left:4px solid #1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55'
tpl='<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n@@META@@\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<style>\n*{box-sizing:border-box}body{margin:0;background:#f4f7f8;color:#142d36;font:16px/1.65 system-ui,sans-serif;overflow-wrap:anywhere}\n.wrap{width:min(100% - 40px, 912px);margin-inline:auto}header{background:#102c35;color:white}header nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-block:12px;border-bottom:1px solid #34515a}\n.brand{display:inline-flex;align-items:center;gap:8px;color:white;text-decoration:none;font-weight:700}.hero{padding-block:40px}.hero h1{margin:0;font-size:clamp(1.75rem,4vw,2.5rem);line-height:1.25}\nmain{padding-block:28px 48px}main nav{margin-bottom:18px}section{background:white;border:1px solid #d5e2e6;border-radius:12px;padding:20px}section h2{margin-top:0}dt{font-weight:700}dd{margin:0 0 8px}\na{color:#075d4a}.action{display:inline-block;background:#a7ebd4;color:#142d36;border-radius:8px;padding:10px 16px;font-weight:700;text-decoration:none}\nfooter{background:#e7eff0;border-top:1px solid #d5e2e6;padding-block:24px}footer nav{display:flex;flex-wrap:wrap;gap:8px 18px}\n</style>\n<link rel="stylesheet" href="/ppe-reference.css?v=20261111b"><link rel="stylesheet" href="/site-clean.css?v=20261111-main"><link rel="stylesheet" href="/content-quality-v53.css"><link rel="stylesheet" href="/sitewide-quality-v55.css"><script src="/document-actions-v56.js" defer></script>@@SEO@@</head><body><header><nav class="wrap" aria-label="상단 메뉴"><a class="brand" href="/"><img src="/favicon.svg" alt="" width="28" height="28">MSDS 모아</a><a class="action" href="/manufacturers.html">제조사별 MSDS 자료실 보기</a></nav>\n<div class="wrap hero"><h1>@@TITLE@@</h1></div></header>\n<main class="wrap">@@NAV@@\n<p class="affiliate-disclosure">이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>@@CARD@@<details class="msds-reading quality-reference">\n<summary id="msds-reading-title">MSDS에서 먼저 확인할 내용</summary>\n<p>위 공식 자료를 열고 제품명·공급자·제품코드가 실제 사용하는 제품과 맞는지 확인하세요. 문서 개정일과 언어도 함께 확인합니다.</p>\n<dl>\n<dt>2항 · 유해성·위험성</dt><dd>그림문자, 신호어, 유해·위험 문구와 예방조치 문구를 확인합니다.</dd>\n<dt>4항 · 응급조치 요령</dt><dd>흡입, 피부·눈 접촉, 삼킴 등 노출 경로별 조치와 의료진에게 전달할 정보를 확인합니다.</dd>\n<dt>7항 · 취급 및 저장방법</dt><dd>안전한 취급 조건, 저장 조건과 함께 두면 안 되는 물질을 확인합니다.</dd>\n<dt>8항 · 노출방지 및 개인보호구</dt><dd>노출기준, 환기 등 공학적 관리와 호흡기·눈·손·신체 보호에 관한 내용을 확인합니다.</dd>\n<dt>15항 · 법적 규제현황</dt><dd>문서에 기재된 규제 정보를 확인하고, 실제 취급량·용도·작업 조건에 따른 적용 여부와 최신 법령을 대조합니다.</dd>\n</dl><p class="detail-note">이 페이지의 읽는 방법과 아래 보호구·법령 안내는 공통 안내입니다. 제품별 유해성·응급조치·보호구는 위 공식 MSDS에서 확인하세요.</p>\n</details>\n@@ASSIST@@<details class="ppe-selection quality-reference">\n<summary id="ppe-selection-title">보호구를 고르기 전에</summary>\n<p>MSDS 8항을 확인한 뒤 작업 시간, 취급 농도, 튀거나 묻을 가능성, 분진·미스트·가스·증기 발생과 환기 상태를 대조하세요.</p>\n<ul>\n<li><strong>손</strong> — 장갑 모델의 물질·농도별 내화학성, 투과·열화 자료와 접촉 조건을 확인합니다.</li>\n<li><strong>눈·얼굴</strong> — 비말·분진 등 노출 형태에 맞는 보호 성능과 다른 보호구와 함께 착용했을 때의 밀착 상태를 확인합니다.</li>\n<li><strong>호흡기</strong> — 오염물질의 형태와 농도에 맞는 필터·정화통을 확인합니다. 입자용 필터는 가스·증기를 제거하지 못합니다.</li>\n<li><strong>신체·발</strong> — 접촉 범위와 작업 동작에 맞는 보호복·신발의 성능, 연결부와 모델별 인증 정보를 확인합니다.</li>\n</ul><p><a class="action" href="/ppe-guide.html">작업별 보호구 선택 가이드 →</a></p>\n</details>\n<details class="ppe-shopping quality-reference"><summary id="ppe-shopping-title">보호구 구매 바로가기</summary><div class="ppe-buttons"><a class="action" href="https://link.coupang.com/a/iyOv6Yhr9o" target="_blank" rel="sponsored noopener noreferrer">호흡기 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv602oa4" target="_blank" rel="sponsored noopener noreferrer">눈 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv64wT3Q" target="_blank" rel="sponsored noopener noreferrer">손 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv68bzGK" target="_blank" rel="sponsored noopener noreferrer">신체 보호구 ↗</a></div><p>공통 보호구 종류별 쿠팡 검색입니다. 이 제품의 보호구는 상단 공식 SDS 8항에서 확인하세요.</p><p>구매 전 상품의 인증과 작업 조건을 대조하세요.</p></details><div class="ppe-reference"><a href="/ppe-guide.html">산업현장 보호구 선택 가이드</a><span>종류별 선택 기준과 구매 참고</span></div><details class="msds-law quality-reference">\n<summary id="msds-law-title">사업장에서 확인할 관련 법령</summary>\n<p>물질안전보건자료대상물질을 취급하는 경우 역할과 작업 조건에 따라 아래 의무를 확인하세요.</p>\n<dl>\n<dt>제111조 · 물질안전보건자료의 제공</dt><dd>대상물질을 양도하거나 제공하는 자의 MSDS 제공 의무와 변경 자료 제공에 관한 규정을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제111조" target="_blank" rel="noopener noreferrer">제111조 원문 ↗</a></dd>\n<dt>제114조 · 게시·관리 요령·교육</dt><dd>사업주의 작업장 내 MSDS 게시 또는 비치, 공정별 관리 요령 게시와 취급 근로자 교육에 관한 규정을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제114조" target="_blank" rel="noopener noreferrer">제114조 원문 ↗</a></dd>\n<dt>제115조 · 용기·포장 경고표시</dt><dd>대상물질을 담은 용기·포장의 경고표시 의무와 사업장 사용 용기의 표시 및 예외 요건을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제115조" target="_blank" rel="noopener noreferrer">제115조 원문 ↗</a></dd>\n</dl><p>세부 게시 방법·교육 내용·표시 방법은 해당 조문의 위임 규정과 산업안전보건법 시행규칙을 함께 확인하세요.</p>\n<p><a href="https://www.law.go.kr/법령/산업안전보건법시행규칙" target="_blank" rel="noopener noreferrer">산업안전보건법 시행규칙 ↗</a> · <a href="https://msds.kosha.or.kr/MSDSInfo/" target="_blank" rel="noopener noreferrer">안전보건공단 화학물질정보 ↗</a></p>\n<p class="detail-note">법령 안내 확인일 · 2026년 11월 11일. 제품의 규제 대상 여부는 공식 MSDS 15항과 최신 법령, 실제 취급 조건을 함께 확인하세요.</p>\n</details><nav class="quality-nav" aria-label="문서 확인 도움말"><a href="/msds-practical-guides.html">문서 확인 가이드</a><a href="/msds-document-check.html">라벨·문서 대조 도구</a></nav></main><footer><div class="wrap"><strong>MSDS 모아</strong><p>제조사·공급사 공식 물질안전보건자료로 연결합니다.</p>\n<nav aria-label="하단 메뉴"><a href="/about.html">사이트 소개</a><a href="/guide.html">이용 방법</a><a href="/#msds-law">MSDS 관련 법령</a><a href="/privacy.html">개인정보 안내</a><a href="/feedback.html">링크 오류 안내</a><a href="/#faq">자주 묻는 질문</a><a href="/about.html#catalog-policy">자료 등록·업데이트 기준</a><a href="/ppe-guide.html">산업현장 보호구 선택 가이드</a></nav></div></footer></body></html>\n'

def one(a,b,s):
 if s.count(a)!=1:raise ValueError('unexpected template anchor: '+a[:80])
 return s.replace(a,b,1)

def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')

def render(d,near):
 e=escape
 title=d['title']; desc=d['desc']; canonical=BASE+d['path']; brand=d['company']; name=d['name']; url=d['url']; domain=urlsplit(url).hostname
 if 'MSDS 다운로드' not in title:title=title.replace(' MSDS',' MSDS 다운로드',1) if ' MSDS' in title else title+' MSDS 다운로드'
 meta=f'<title>{e(title)} | MSDS 모아</title><meta name="description" content="{e(desc)}">'
 trail=[(BASE+'manufacturers.html','제조사별 자료실'),(BASE+d['maker'].lstrip('/'),brand),(canonical,title)]
 graph={'@context':'https://schema.org','@graph':[{'@type':'BreadcrumbList','@id':canonical+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(u,n) in enumerate(trail,1)]},{'@type':'WebPage','@id':canonical+'#webpage','url':canonical,'name':title,'description':desc,'inLanguage':'ko','isPartOf':{'@id':BASE+'#website'},'breadcrumb':{'@id':canonical+'#breadcrumb'}}]}
 seo=f'<link rel="canonical" href="{e(canonical)}"><script type="application/ld+json" id="seo-v86">{js(graph)}</script>'
 quality=f'{brand} · 언어 국문(KOR) · 적용 국가 한국(KOR) · 공식 MSDS · PDF'
 card=re.sub(r'^<h2>.*?</h2>','<h2>공식 물질안전보건자료</h2>',d['card'],count=1,flags=re.S)
 card=re.sub(r'<dt>[^<]+</dt><dd>\s*</dd>','',card)
 card=one('</dl>',f'<dt>자료 정보</dt><dd>{e(quality)}</dd></dl>',card)
 card=card.replace(' (원문 항목) (원문 표기)',' (원문 표기)')
 cta=re.sub(r'(<a class="action" href="[^"]+")[^>]*>.*?</a>',r'\1 target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',d['cta'],count=1,flags=re.S)
 card=one(d['cta'],cta,card)
 card='<section>'+card+d['notes']+'</section>'
 dg=quote(js({'name':name,'company':brand,'url':url}),safe='')
 related=''
 if near:
  links=''.join(f'<li><a href="/{e(x["path"])}">{e(x["name"])}</a></li>' for x in near)
  related=f'<h3>같은 업체의 다른 등록 자료</h3><p>같은 등록 업체의 다른 문서입니다. 성분·위험성·용도나 대체 가능성이 같다는 뜻은 아닙니다.</p><ul class="related-records">{links}</ul>'
 related+=f'<p><a href="{e(d["maker"])}">같은 업체의 자료 목록 보기 →</a></p>'
 request=f'제품 문서 확인 요청\n등록 업체: {brand}\n제품명: {name}\n참고 주소: {url}\n확인 요청: 실제 구매 제품에 적용되는 최신 국문 MSDS, 제품코드·등급·구성품 범위와 개정 정보를 확인 부탁드립니다.\n라벨 정보와 다른 점: [직접 작성]'
 assist=f'''<!-- product-assistance-v55 start --><section class="product-assistance" aria-labelledby="product-assistance-title"><h2 id="product-assistance-title">이 자료를 선택하기 전에</h2><p>등록 정보와 연결 경로입니다. 원문에 대한 기술 검토나 최신성 인증과는 구분하세요.</p><dl><dt>등록 업체·브랜드·공급사</dt><dd>{e(brand)}</dd><dt>대조할 제품명</dt><dd>{e(name)}</dd><dt>현재 등록된 자료 표기</dt><dd>{e(quality)}</dd><dt>이동 경로 유형</dt><dd>공식 PDF로 연결</dd><dt>연결 대상 도메인</dt><dd>{e(domain)}</dd></dl><p>원문이 열리면 제품명·공급자·제품코드·언어·개정 정보를 실제 라벨 및 현장 자료와 대조하세요.</p><a class="quality-action" href="/msds-document-check.html#document={dg}">이 제품 정보로 문서 대조 시작</a><p class="small-note">제품명·업체·원문 주소만 도구에 채웁니다. 용기 라벨 칸은 사용자가 직접 입력합니다.</p>{related}<details class="request-reference"><summary>공급사에 확인할 내용 준비하기</summary><p>아래 내용을 복사해 실제 라벨 정보와 함께 공급사에 전달하세요. 문의를 자동 전송하지 않습니다.</p><pre>{e(request)}</pre><button type="button" class="request-copy">확인 요청 내용 복사</button><span class="copy-status" role="status" aria-live="polite"></span></details></section><!-- product-assistance-v55 end -->'''
 vals={'META':meta,'SEO':seo,'TITLE':e(title),'NAV':d['nav'],'CARD':card,'ASSIST':assist}
 result=re.sub(r'@@([A-Z]+)@@',lambda m:vals[m[1]],tpl)
 assert canonical in result and e(url) in result and not re.search('KCC 락카신나|www.kccworld.co.kr',result)
 return result

def entry(row,previous=None):
    v=dict(previous or {})
    d=row['date']
    search=' '.join(x for x in (v.get('keywords',''),row['company'],row['name'],row.get('exact',''),row.get('submission',''),row.get('supplier',''),row.get('manufacturer',''),row.get('code','')) if x)
    v.update(company=row['company'],name=row['name'],url=row['url'],verifiedList=row['origin'],keywords=search,detail='공식 국문 MSDS · PDF'+(' · 원문 개정 '+d if d else ''),label='국문 MSDS PDF 다운로드 ↗',instructions='납품 라벨의 제품명·등급과 원문 개정 정보를 확인하세요.',detailPath='/'+row['path'])
    if not previous:v['keywords']+=' 산업용 '+('인터플론' if row['maker']=='/'+M_I else '클루버 써밋 Summit Klüber' if row['maker']=='/'+M_K else '')
    return v

def card(row):
    e=escape
    attrs=[('제품명',row['name']),('원문 제품명',row.get('exact','')),(row.get('supplier_role','원문 공급자'),row.get('supplier','')),('원문 제조자',row.get('manufacturer','')),('품목 번호',row.get('code','')),('원문 문서 식별번호',row.get('docid','')),('원문 국가 연락처',row.get('krcontact','')),('원문 발행일',row.get('issue_date','')),('원문 개정일',row['date']),('원문 표시 버전',row['version']),('원문 MSDS 제출번호',row.get('submission',''))]
    dd=''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in attrs if v)
    cta=f'<a class="action" href="{e(row["url"])}">국문 MSDS PDF 다운로드 ↗</a>'
    body=f'<h2>공식 물질안전보건자료</h2><dl>{dd}</dl><p>{cta} <a href="{e(row["origin"])}" target="_blank" rel="noopener noreferrer">공식 자료 목록 ↗</a></p>'
    nav=f'<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › <a href="{e(row["maker"])}">{e(row["company"])}</a></nav>'
    name=row['name']; company=row['company']; title=f'{company} {name} MSDS'
    return dict(row,title=title,desc=title+' 국문 PDF. 제품명과 공급자, 개정 정보를 원문과 납품 라벨에서 대조하세요.',card=body,nav=nav,cta=cta,notes=(f'<p>{e(row["notes"])}</p>' if row.get('notes') else '')+'<p>문서에 표시된 제품과 실제 취급 제품이 같은지 확인하세요. 최신판이 필요한 경우 공급처에 확인하세요.</p>')

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read_file(p):
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f"Not a regular file: {p.name}")
    return p.read_bytes()

def canonical_note(r):
    fields=[('원문 제품명',r['exact'])]
    for k,l in [('submission','MSDS 번호'),('date','원문 개정'),('issue_date','원문 작성')]:
        if r.get(k):fields.append((l,r[k]))
    items=' · '.join(f'<strong>{escape(k)}</strong> {escape(v)}' for k,v in fields)
    extra=f'<p style="margin:4px 0 0">{escape(r["notes"])}</p>' if r['company']=='WD-40' else ''
    return f'<aside class="msds-verified-document-facts" aria-label="원문에서 확인한 정보" style="{STYLE}"><strong>원문에서 확인한 정보</strong><p style="margin:4px 0 0">{items}</p>{extra}</aside>\n'

def doc(r, all_rows):
    near=[x for x in all_rows if x['path']!=r['path'] and x['company']==r['company']][:3]
    v=render(card(r),near)
    if r['maker']=='/'+PERF:
        v=v.replace('공식 자료 목록 ↗','퍼펙트공구 원문 게시글 ↗').replace('공식 MSDS · PDF','유통사 공개 국문 원문 · PDF')
    if r['maker']=='/'+OSUNG:
        v=v.replace('공식 MSDS · PDF','오성정밀화학 공개 국문 원문 · PDF')
    shape='<p><a class="action" href="'+escape(r['url'])+'" target="_blank" rel="noopener noreferrer">'
    v=one(shape,canonical_note(r)+shape,v)
    return v.encode()

def row(r):
    kw=' '.join([r['name'],r['company'],r['priority_group'],*r['aliases']])
    return (f'<article class="row catalog-item" data-search="{escape(kw)}"><div>'
            f'<div class="status">{escape(r["company"])} · 국문 MSDS 원문</div>'
            f'<h3><a href="/{escape(r["path"])}">{escape(r["name"])}</a></h3>'
            f'<p class="meta">{escape(r["supplier_role"])}: {escape(r["supplier"])}</p></div>'
            f'<div class="result-actions"><a class="action" href="{escape(r["url"])}" target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>'
            f'<a class="meta" href="{escape(r["origin"])}" target="_blank" rel="noopener noreferrer">원문 게시 위치</a></div></article>')

def archive(rows):
    title='퍼펙트공구 공개 국문 MSDS 자료실'
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{title} | MSDS 모아</title><meta name="description" content="전자 작업용 플럭스·솔더·세척제 국문 MSDS와 원문 문서 식별 정보입니다.">'
      f'<link rel="canonical" href="{BASE}{PERF}"><link rel="stylesheet" href="/site-clean.css?v=20261111-main">'
      '<style>.wrap{width:min(980px,94vw);margin:auto}.row{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between;padding:14px;margin:9px 0;background:#f5f8f9;border-radius:8px}.result-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.meta{font-size:.9rem}</style></head>'
      f'<body><header class="wrap"><nav aria-label="상단"><a href="/">MSDS 모아</a> · <a href="/manufacturers.html">제조사별 자료실</a></nav><h1>{title}</h1>'
      '<p>퍼펙트공구는 PDF 게시처입니다. 제조자와 국내 공급자는 문서 1항에 표시된 경우 제품별로 구분했습니다.</p>'
      f'<p>등록 자료 {len(rows)}건</p></header><main class="wrap">'+''.join(row(r) for r in rows)+'</main></body></html>').encode()

def swap_row(s,r):
    path=r['path']
    matches=[x[0] for x in re.finditer(r'<article class="row catalog-item"[^>]*>.*?</article>',s,re.S) if path in x[0]]
    if len(matches)!=1:raise ValueError('Existing manufacturer row mismatch: '+path)
    return one(matches[0],row(r),s)

def search_entry(r, previous=None):
    v=entry(r,previous)
    v['keywords']+=' '+' '.join([r['priority_group'],*r['aliases']])
    v['detail']=r['display_source']+' · 국문 MSDS'+(' · 원문 개정 '+r['date'] if r['date'] else '')
    v['instructions']=r['notes']
    return v

def build(o):
    rows=DATA['new']
    updates=DATA['updates']
    diff={}
    groups=defaultdict(list)
    for r in rows:groups[r['maker']].append(r)
    raw=o[DETAIL].decode(); prefix='window.msdsDetailIndex='
    if not raw.startswith(prefix):raise ValueError('Unexpected detail index')
    db=json.loads(raw[len(prefix):].rstrip().removesuffix(';'))
    seen=set(db.values())
    for r in rows+updates:
        val='/'+r['path']
        pair=js([r['company'],r['name']]); triple=json.dumps([r['company'],r['name'],r['url']],ensure_ascii=False,separators=(',',':'))
        if r in rows:
            if pair in db or val in seen:raise ValueError('Duplicate product: '+r['name'])
            db[pair]=val; seen.add(val)
        elif db.get(pair)!=val:
            raise ValueError('Existing detail target changed: '+r['name'])
        if triple in db:raise ValueError('Source index already exists: '+r['name'])
        db[triple]=val
        diff[r['path']]=doc(r,updates if r in updates else groups[r['maker']])
    d=(prefix+json.dumps(db,ensure_ascii=False,separators=(',',':'))+';\n').encode()
    dn='assets/detail-index-'+sha(d)[:12]+'.js'
    src=o[SEARCH].decode()
    for r in updates:
        pat=r'\{\s*"company"\s*:\s*"WD-40"\s*,\s*"name"\s*:\s*"'+re.escape(r['name'])+r'"[^{}]+\}'
        old=re.findall(pat,src)
        if len(old)!=1:raise ValueError('Existing WD-40 search row changed')
        src=one(old[0],js(search_entry(r,json.loads(old[0]))),src)
    token="const query = document.querySelector('#query');"
    src=one(token,'// Verified electronics and maintenance SDS\nproducts.push(...'+js([search_entry(r) for r in rows])+');\n'+token,src)
    src=one('등록 자료 '+OLD+'건','등록 자료 '+NEW+'건',src).encode()
    sn='assets/home-search-'+sha(src)[:12]+'.js'
    h=o['index.html'].decode()
    if h.count(OLD)!=2:raise ValueError('Unexpected home total')
    h=one('/'+SEARCH,'/'+sn,one('/'+DETAIL,'/'+dn,h)).replace(OLD,NEW)
    diff.update({'index.html':h.encode(),sn:src,dn:d})
    directory=one('등록 자료 '+OLD+'건','등록 자료 '+NEW+'건',o['manufacturers.html'].decode())
    total=re.search(r'총 (\d+)개 제조사·브랜드·공급사',directory)
    if not total or PERF in directory:raise ValueError('Unexpected manufacturer directory')
    directory=one(total[0],f'총 {int(total[1])+1}개 제조사·브랜드·공급사',directory)
    os_count=re.search(r'<article class="row">[^<]*(?:(?!</article>).)*href="/?manufacturer-osung\.html"(?:(?!</article>).)*</article>',directory,re.S)
    if not os_count:raise ValueError('Missing existing archive card')
    card_orig=os_count[0];old_count=re.search(r'등록 자료 ([\d,]+)건',card_orig)
    if not old_count:raise ValueError("Missing O-Sung total")
    num=int(old_count[1].replace(',',''))
    rs=groups['/'+OSUNG]; after=num+len(rs)
    directory=one(card_orig,one(old_count[0],f'등록 자료 {after:,}건',card_orig),directory)
    section='<section class="catalog-hub" aria-label="제조사 목록">'
    rs_p=groups['/'+PERF]
    directory=one(section,section+f'<article class="row"><div><h2>퍼펙트공구 공개 국문 MSDS</h2><p class="meta">전자 작업용 플럭스·솔더·세척제</p><p class="catalog-count">등록 자료 {len(rs_p)}건</p></div><a class="action" href="/{PERF}">자료 목록 보기 →</a></article>',directory)
    diff['manufacturers.html']=directory.encode()
    diff[PERF]=archive(rs_p)
    old_os=o[OSUNG].decode().replace(f'등록 자료 {num:,}건',f'등록 자료 {after:,}건')
    first=old_os.find('<article class="row catalog-item"')
    if first<0 or f'등록 자료 {after:,}건' not in old_os:raise ValueError('Missing O-Sung row container')
    diff[OSUNG]=(old_os[:first]+''.join(row(r) for r in rs)+old_os[first:]).encode()
    old_wd=o[WD].decode()
    for r in updates:old_wd=swap_row(old_wd,r)
    diff[WD]=old_wd.encode()
    # Keep the existing sitemap index bytes and put additions in its existing child files.
    i=ET.fromstring(o['sitemap.xml'])
    if i.tag!='{'+NS+'}sitemapindex':raise ValueError('Expected existing sitemap index')
    shards={x.text.removeprefix(BASE) for x in i.iter('{'+NS+'}loc')}
    if shards!=set(['sitemap-pages.xml','sitemap-products-001.xml','sitemap-products-002.xml','sitemap-products-003.xml']):
        raise ValueError('Unexpected sitemap shards')
    current=set()
    for f in shards:
        z=ET.fromstring(o[f]); urls={x.text for x in z.iter('{'+NS+'}loc')}
        if len(z)!=len(urls) or urls&current:raise ValueError('Invalid or duplicate public sitemap locs')
        current.update(urls)
    if len(current)!=49784:raise ValueError('Unexpected sitemap total')
    for f,paths in [('sitemap-pages.xml',[PERF]),('sitemap-products-003.xml',[r['path'] for r in rows])]:
        z=o[f].decode(); urls={BASE+p for p in paths}
        if urls&current or len(ET.fromstring(z))+len(urls)>50000:raise ValueError('Sitemap duplicate or limit')
        diff[f]=one('</urlset>',''.join('<url><loc>'+escape(x)+'</loc></url>' for x in sorted(urls))+'</urlset>',z).encode()
        current.update(urls)
    if len(current)!=49799:raise ValueError('Unexpected post-apply sitemap size')
    return diff

def stage(p,b,mode):
    fd,n=tempfile.mkstemp(dir=p.parent,prefix=".msds-catalog-")
    t=Path(n)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(b);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
        return t
    except BaseException:
        t.unlink(missing_ok=True);raise

def run(root, apply):
    for name in ('assets','products'):
        p=root/name
        if p.is_symlink() or not p.is_dir():raise ValueError('Expected regular directory: '+name)
    if WANT and all((root/p).exists() and sha(read_file(root/p))==v for p,v in WANT.items()):
        print('ALREADY APPLIED: 14 new detail pages and 2 existing document updates.');return
    old={}
    for p,h in GUARDS.items():
        old[p]=read_file(root/p)
        if sha(old[p])!=h:raise ValueError('Unexpected baseline: '+p)
    diff=build(old)
    if not WANT or {p:sha(b) for p,b in diff.items()}!=WANT:raise ValueError('Checksum discrepancy')
    for p,v in diff.items():
        if p not in old and os.path.lexists(root/p) and read_file(root/p)!=v:raise ValueError('Unexpected new path exists: '+p)
    if not apply:
        print('DRY RUN: 14 new detail pages; 2 document updates; no files changed.');return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-solder-backup-'));tmp={};swapped=[];created=[]
    try:
        for p,b in diff.items():
            f=root/p
            if p in old:
                dest=backup/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(old[p])
                mode=stat.S_IMODE(f.stat().st_mode)
            else:mode=0o644
            tmp[p]=stage(f,b,mode)
        for p,b in old.items():
            if read_file(root/p)!=b:raise ValueError('Concurrent baseline change: '+p)
        for p,v in diff.items():
            if p in old:continue
            if os.path.lexists(root/p):
                if read_file(root/p)!=v:raise ValueError('Conflicting path: '+p)
            else:os.link(tmp[p],root/p);created.append(p)
        # Home and sitemaps are published only after their linked assets/pages.
        for p in sorted((k for k in diff if k in old),key=lambda k:k=='index.html' or k.startswith('sitemap-')):
            f=root/p;os.replace(tmp[p],f);swapped.append(p)
        for p,b in diff.items():
            if read_file(root/p)!=b:raise ValueError('Readback mismatch: '+p)
    except BaseException:
        for p in reversed(swapped):
            f=root/p;os.replace(stage(f,old[p],stat.S_IMODE(f.stat().st_mode)),f)
        for p in reversed(created):(root/p).unlink(missing_ok=True)
        raise
    finally:
        for t in tmp.values():t.unlink(missing_ok=True)
    print(f'Backup: {backup}')
    print('APPLIED: 14 new detail pages; 2 document updates; 49,462 catalog records; 49,799 sitemap URLs.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('--apply',action='store_true');a=p.parse_args()
    try:
        fd=os.open(a.root,os.O_RDONLY|os.O_DIRECTORY)
        try:fcntl.flock(fd,fcntl.LOCK_EX);run(a.root,a.apply)
        finally:os.close(fd)
    except (OSError,ValueError,ET.ParseError) as e:p.exit(1,f'NOT APPLIED: {e}\n')

if __name__=='__main__':main()
