#!/usr/bin/env python3
"""Add original-document selection guidance without changing URLs, PDF links or SEO tags."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import stat
import tempfile

PATCH = {'04b52692a4c8838165cbbd87': ('0af3450f658d9f4732801776b0481897763564d771edfee8c881f70ee291463e',
                              '98eae4748276f7af4e63874d85513e64ec8804e410288c483a88bf3b073c967f',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/0/MSDS%20Sikafloor%C2%AE%20E-Lining%20%28A%29_KR_v1_260402_AA09999-0000000244.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining Part '
                              'A</strong><br>MSDS 제출번호 AA09999-0000000244 · 개정 2026-04-02 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">용기에 Part A인지 Part B인지 확인하세요. 라벨에 201 '
                              'Clear가 적혀 있다면 아래 201 Clear 문서를 따로 대조하세요.</p><p style="margin:4px 0 0">비슷한 제품: '
                              '<a href="/products/03476a74df749bf16be335f6.html">Sikafloor E-Lining Part '
                              'B</a> · <a href="/products/16fe3665f8913b1fc3b90fa1.html">Sikafloor E-Lining '
                              '201 Clear (A)</a></p></aside>\n'),
 '03476a74df749bf16be335f6': ('ff4b776d741420fdad7a03678f3d66a66bab419b23e55b076b963b06c74cccc8',
                              'a2aa625f1c5ff31e86c226e3bd3740915442d16ad10fadb17adec9bc63424bfd',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/7/MSDS_Sikafloor%C2%AE%20E-Lining%20%28B%29_KR_260402_AA09999-0000000245.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining Part '
                              'B</strong><br>MSDS 제출번호 AA09999-0000000245 · 개정 2026-04-02 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">용기에 Part A인지 Part B인지 확인하세요. 라벨에 201 '
                              'Clear가 적혀 있다면 아래 201 Clear 문서를 따로 대조하세요.</p><p style="margin:4px 0 0">비슷한 제품: '
                              '<a href="/products/04b52692a4c8838165cbbd87.html">Sikafloor E-Lining Part '
                              'A</a> · <a href="/products/3fbbefc4e527fb9c0a7c13c8.html">Sikafloor E-Lining '
                              '201 Clear (B) 동절</a></p></aside>\n'),
 '16fe3665f8913b1fc3b90fa1': ('121e02bf7f3705bfb5116149006b2242431610c758a7cb9967fd12121749ba83',
                              '70712bf72e8423124fae1fa93f39332c9b8b14f11d958b0c8c61d861dd7051e6',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/g/MSDS_Sikafloor%C2%AE%20E-Lining%20201%20clear%20%28A%29_KR_230503_AA09999-0000000078.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining 201 '
                              'Clear (A)</strong><br>MSDS 번호 AA09999-0000000078 · 개정 2023-05-03 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">라벨에 201 Clear와 (A)가 함께 적혀 있는지 보세요. 일반 '
                              'E-Lining Part A나 201 Clear (B)의 문서와는 번호가 다릅니다.</p><p style="margin:4px 0 '
                              '0">비슷한 제품: <a href="/products/3fbbefc4e527fb9c0a7c13c8.html">Sikafloor '
                              'E-Lining 201 Clear (B) 동절</a> · <a '
                              'href="/products/04b52692a4c8838165cbbd87.html">Sikafloor E-Lining Part '
                              'A</a></p></aside>\n'),
 '3fbbefc4e527fb9c0a7c13c8': ('1692df2001a51e252ac91adc2439c6806d82a4085b4ea5683a903e0c45cc2919',
                              'ebd5e5171548dfeb705375c443cda5013210fec59305b813cc24a8d5a39c6770',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/w/MSDS_Sikafloor%C2%AE%20E-Lining%20201%20Clear%20%28B%29%20%EB%8F%99%EC%A0%88_KR_241220_AA09999-0000000120.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining 201 '
                              'Clear (B) 동절</strong><br>MSDS 번호 AA09999-0000000120 · 개정 2024-12-20 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">이 원문은 (B) 동절용입니다. 라벨이 일반 E-Lining Part '
                              'B이거나 동절 표기가 확인되지 않으면 이 문서로 대신하지 말고 공급자에게 맞는 문서를 확인하세요.</p><p '
                              'style="margin:4px 0 0">비슷한 제품: <a '
                              'href="/products/16fe3665f8913b1fc3b90fa1.html">Sikafloor E-Lining 201 Clear '
                              '(A)</a> · <a href="/products/03476a74df749bf16be335f6.html">Sikafloor '
                              'E-Lining Part B</a></p></aside>\n'),
 '66b65bfbb03c6c0b5945f9ed': ('4ca7e44c035a6cede487cdacc76c4d6ee257dfd0449f3d50086ce91320ce6bf0',
                              '6c35f6aa0700c58320f3acc1d1050ee9a65d5c17d2a175e73d00080b49bface5',
                              '<p><a class="action" '
                              'href="https://www.kccsilicone.com/fileDownload.do?filePath=/techDoc/c02/cvt/F202607029716324.pdf&amp;fileNm=MSDS_SL907%20%ED%94%84%EB%A6%AC%EB%AF%B8%EC%97%84-%EB%B0%B1" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>SL907 '
                              '프리미엄-백</strong><br>KCC실리콘 · MSDS 번호 AA00078-0000000416 · 개정 2026-06-30 · 원문 '
                              '대조 2026-12-15</p><p style="margin:4px 0">라벨에 SL907 프리미엄과 색상 백(백색)이 함께 적혀 있는지 '
                              '확인하세요. 흑과 투명의 원문 번호는 각각 다릅니다.</p><p style="margin:4px 0 0">비슷한 제품: <a '
                              'href="/products/842de9e269649d23955cb5a4.html">SL907 프리미엄-흑</a> · <a '
                              'href="/products/bb433b5c0315fbf00403cfa6.html">SL907 '
                              '프리미엄-투명</a></p></aside>\n'),
 '842de9e269649d23955cb5a4': ('c3147a2e9c32b3a8bd01622a5b9b38733e64ef0583b7243ab22e2712f806495b',
                              '365a7f7d0b7d565b30792ba3a228c49744108a3022f65b79572697e8704376c1',
                              '<p><a class="action" '
                              'href="https://www.kccsilicone.com/fileDownload.do?filePath=/techDoc/c02/cvt/F202607029716545.pdf&amp;fileNm=MSDS_SL907%20%ED%94%84%EB%A6%AC%EB%AF%B8%EC%97%84-%ED%9D%91" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>SL907 '
                              '프리미엄-흑</strong><br>KCC실리콘 · MSDS 번호 AA00078-0000000444 · 개정 2026-07-02 · 원문 '
                              '대조 2026-12-15</p><p style="margin:4px 0">라벨에 SL907 프리미엄과 색상 흑(흑색)이 함께 적혀 있는지 '
                              '확인하세요. 백과 투명의 원문 번호는 각각 다릅니다.</p><p style="margin:4px 0 0">비슷한 제품: <a '
                              'href="/products/66b65bfbb03c6c0b5945f9ed.html">SL907 프리미엄-백</a> · <a '
                              'href="/products/bb433b5c0315fbf00403cfa6.html">SL907 '
                              '프리미엄-투명</a></p></aside>\n'),
 'bb433b5c0315fbf00403cfa6': ('5c81e99639c78e23e9b18b465fc61e8c9e35618901e80686b52089f5b3116cd2',
                              '18fc81fc071855875663f15ff9892696c9721d45bfd42c570743f4a214b82a17',
                              '<p><a class="action" '
                              'href="https://www.kccsilicone.com/fileDownload.do?filePath=/techDoc/c02/cvt/F202607029716325.pdf&amp;fileNm=MSDS_SL907%20%ED%94%84%EB%A6%AC%EB%AF%B8%EC%97%84-%ED%88%AC%EB%AA%85" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>SL907 '
                              '프리미엄-투명</strong><br>KCC · MSDS 번호 AA00078-0000002322 · 개정 2026-06-30 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">라벨에 SL907 프리미엄과 투명이 함께 적혀 있는지 확인하세요. '
                              '백·흑 원문에는 KCC실리콘, 이 투명 원문에는 KCC로 회사명이 적혀 있습니다.</p><p style="margin:4px 0 '
                              '0">비슷한 제품: <a href="/products/66b65bfbb03c6c0b5945f9ed.html">SL907 프리미엄-백</a> '
                              '· <a href="/products/842de9e269649d23955cb5a4.html">SL907 '
                              '프리미엄-흑</a></p></aside>\n'),
 '7eda00131c5c40b87c8256c5': ('dcc52129c4ae3f5d00519ada67907f971a88ba3d239683777d316d660df559b7',
                              '5f13d0926f0601506bc2238596121c11af27f5472e98ceb4be2495bf5e8cfde6',
                              '<p><a class="action" '
                              'href="https://www.kccsilicone.com/fileDownload.do?filePath=/techDoc/c02/cvt/F202607289761039.pdf&amp;fileNm=MSDS_SL999-%ED%9D%91" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px '
                              '0"><strong>SL999-흑</strong><br>KCC실리콘 · MSDS 번호 AA00078-0000000425 · 개정 '
                              '2026-07-28 · 원문 대조 2026-12-15</p><p style="margin:4px 0">같은 SL999라도 라벨 끝의 '
                              '흑(흑색)과 회(회색)를 확인하세요. 두 문서의 개정일은 같지만 MSDS 번호는 다릅니다.</p><p style="margin:4px 0 '
                              '0">비슷한 제품: <a '
                              'href="/products/c6027bdae61a13f0cc4acb59.html">SL999-회</a></p></aside>\n'),
 'c6027bdae61a13f0cc4acb59': ('08e9e223a92dfc9ccf4eecf7623c39c915b2a89899627b97ffdf42e5b82660cf',
                              'ec6eba93aaefc30b9cd3f6fa75c0bf5ac5afe44539453e35d20034d5b78680b8',
                              '<p><a class="action" '
                              'href="https://www.kccsilicone.com/fileDownload.do?filePath=/techDoc/c02/cvt/F202607289761038.pdf&amp;fileNm=MSDS_SL999-%ED%9A%8C" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px '
                              '0"><strong>SL999-회</strong><br>KCC실리콘 · MSDS 번호 AA00078-0000000432 · 개정 '
                              '2026-07-28 · 원문 대조 2026-12-15</p><p style="margin:4px 0">같은 SL999라도 라벨 끝의 '
                              '흑(흑색)과 회(회색)를 확인하세요. 두 문서의 개정일은 같지만 MSDS 번호는 다릅니다.</p><p style="margin:4px 0 '
                              '0">비슷한 제품: <a '
                              'href="/products/7eda00131c5c40b87c8256c5.html">SL999-흑</a></p></aside>\n'),
 'df08ec7d1d59deab0ddfbe61': ('d328d0eed06413ceab4d5d0f2769d1b948fc3e044afa6b230a9598fb3d091baa',
                              'e02ba586e9e08756d480aac99708f8f3a35822cb59c16734db0499e73316690d',
                              '<a class="action" '
                              'href="https://www.meta-biomed.com/download/dental/PP%28MSDS%29_R5%2820230102%29.pdf" '
                              'target="_blank" rel="noopener noreferrer">영문 MSDS/SDS PDF 열기 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>메타바이오메드 Absorbent Paper '
                              'Points</strong><br>제품코드 D21P · 영문 원문 Rev. 5 · 원문 대조 2026-12-15</p><p '
                              'style="margin:4px 0">이름이 같아도 포장에 적힌 공급자를 먼저 확인하세요. 이 영문 원문은 메타바이오메드 제품 '
                              'D21P용이며 다이아덴트 문서와 별개입니다.</p><p style="margin:4px 0 0">비슷한 제품: <a '
                              'href="/products/fa2fce82a6dfb27dc92d7f34.html">다이아덴트 Absorbent Paper '
                              'Points</a></p></aside>\n'),
 'fa2fce82a6dfb27dc92d7f34': ('b37dd42cc115395abbc7f03abe07d167c2963a7745bd5c3b5557a7532349ded8',
                              '19fb38a7f47acd99e6341d9ea097b7104c1c677ddde52e69c0fdd555c4281785',
                              '<a class="action" '
                              'href="https://cdn.shopify.com/s/files/1/0534/5892/7774/files/SDS_Absorbent_Paper_Points_EN_Rev.6.pdf?v=1764365123" '
                              'target="_blank" rel="noopener noreferrer">영문 MSDS/SDS PDF 열기 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>다이아덴트 Absorbent Paper '
                              'Points</strong><br>영문 원문 Rev. 6 · 개정 2025-11-20 · 원문 대조 2026-12-15</p><p '
                              'style="margin:4px 0">이름이 같아도 포장에 적힌 공급자를 먼저 확인하세요. 이 영문 원문은 다이아덴트용이며, 메타바이오메드 '
                              'D21P 문서로 대신할 수 없습니다.</p><p style="margin:4px 0 0">비슷한 제품: <a '
                              'href="/products/df08ec7d1d59deab0ddfbe61.html">메타바이오메드 Absorbent Paper '
                              'Points</a></p></aside>\n'),
 'e8a0679ed7e2308df8984952': ('00d60ab478b17b6822545b10e758137fac38f7917fd31644dfed1d48c7ac549d',
                              'a1f3b853e63754699261285b89a01b2e760ff77e163a5f32973e06d29df9ec64',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/f/MSDS_Sikafloor%C2%AE%20E-Lining%20%28A%29_KR_260402_AA09999-0000000244.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining Part '
                              'A</strong><br>MSDS 제출번호 AA09999-0000000244 · 개정 2026-04-02 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">용기에 Part A인지 Part B인지 확인하세요. 라벨에 201 '
                              'Clear가 적혀 있다면 아래 201 Clear 문서를 따로 대조하세요.</p><p style="margin:4px 0 0">비슷한 제품: '
                              '<a href="/products/03476a74df749bf16be335f6.html">Sikafloor E-Lining Part '
                              'B</a> · <a href="/products/16fe3665f8913b1fc3b90fa1.html">Sikafloor E-Lining '
                              '201 Clear (A)</a></p></aside>\n'),
 '68635806c83fa9bcd9333381': ('9f1d0cb86ebd6abcf855cf80153522712a7890e3db36a71970188803ba809814',
                              'ac4d49bdbc6654d443beab9f4dc789aea3644489a8088320dada8d6834af204f',
                              '<p><a class="action" '
                              'href="https://kor.sika.com/dam/dms/kr01/p/MSDS%20Sikafloor%C2%AE%20E-Lining%20%28B%29_KR_v1_260402_AA09999-0000000245.pdf" '
                              'target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',
                              '<aside class="msds-document-choice" aria-label="이 제품의 MSDS 고르기" '
                              'style="margin:14px 0 10px;padding:12px 14px;border:1px solid '
                              '#bfdbfe;border-left:4px solid '
                              '#1d4ed8;border-radius:8px;background:#eff6ff;color:#172554;overflow-wrap:anywhere;line-height:1.55"><strong>이 '
                              '제품의 MSDS 고르기</strong><p style="margin:4px 0"><strong>Sikafloor E-Lining Part '
                              'B</strong><br>MSDS 제출번호 AA09999-0000000245 · 개정 2026-04-02 · 원문 대조 '
                              '2026-12-15</p><p style="margin:4px 0">용기에 Part A인지 Part B인지 확인하세요. 라벨에 201 '
                              'Clear가 적혀 있다면 아래 201 Clear 문서를 따로 대조하세요.</p><p style="margin:4px 0 0">비슷한 제품: '
                              '<a href="/products/04b52692a4c8838165cbbd87.html">Sikafloor E-Lining Part '
                              'A</a> · <a href="/products/3fbbefc4e527fb9c0a7c13c8.html">Sikafloor E-Lining '
                              '201 Clear (B) 동절</a></p></aside>\n')}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read(p):
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f"Not a regular file: {p.name}")
    return p.read_bytes()

def staged(p, data):
    fd, name = tempfile.mkstemp(prefix=".msds-choice-", dir=p.parent)
    q = Path(name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), stat.S_IMODE(p.stat().st_mode))
            os.fsync(f.fileno())
        return q
    except BaseException:
        q.unlink(missing_ok=True)
        raise

def run(root, apply):
    prod = root / "products"
    if prod.is_symlink() or not prod.is_dir():
        raise ValueError("Expected the real products directory")
    rows = {}
    for ident,(before,after,anchor,banner) in PATCH.items():
        p = prod / (ident + ".html")
        b = read(p)
        digest = sha(b)
        if digest == after:
            continue
        token = anchor.encode()
        if digest != before or b.count(token) != 1 or b"msds-document-choice" in b:
            raise ValueError(f"Unexpected page baseline: {p.name}")
        new = b.replace(token,banner.encode()+token,1)
        if sha(new) != after:
            raise ValueError(f"Unexpected patched bytes: {p.name}")
        rows[p] = (b,new)
    if not rows:
        print(f"ALREADY APPLIED: {len(PATCH)} detail pages.")
        return
    if not apply:
        print(f"DRY RUN: {len(rows)} detail pages, no files changed.")
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-document-choice-backup-"))
    temps = {}
    swapped = []
    try:
        for p,(old,new) in rows.items():
            (backup/p.name).write_bytes(old)
            temps[p] = staged(p,new)
        for p,(old,_) in rows.items():
            if read(p) != old:
                raise ValueError(f"Page changed during apply: {p.name}")
        for p,t in temps.items():
            os.replace(t,p)
            swapped.append(p)
        for p,(_,new) in rows.items():
            if read(p) != new:
                raise ValueError(f"Readback failed: {p.name}")
    except BaseException:
        for p in reversed(swapped):
            os.replace(staged(p,rows[p][0]),p)
        raise
    finally:
        for t in temps.values():
            t.unlink(missing_ok=True)
    print(f"Backup: {backup}")
    print(f"APPLIED: {len(rows)} detail pages updated; product URLs and sitemap unchanged.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    try:
        fd=os.open(a.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX)
            run(a.root,a.apply)
        finally:
            os.close(fd)
    except (OSError,ValueError) as e:
        p.exit(1,f"NOT APPLIED: {e}\n")

if __name__=="__main__":
    main()
