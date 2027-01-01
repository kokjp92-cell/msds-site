"""Regression tests for the GEO pilot; no network or production writes."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main, mock
from html import escape
import hashlib
import sys

SPEC=importlib.util.spec_from_file_location('geo_focus',Path(__file__).with_name('apply-geo-product-focus.py'))
geo=importlib.util.module_from_spec(SPEC);sys.modules[SPEC.name]=geo;SPEC.loader.exec_module(geo)


def page(name,spec,extra=''):
    facts=''.join(f'<tr><th scope="row">식별 정보</th><td>{escape(x)}</td></tr>' for x in spec.required)
    return f'''<!doctype html><html lang="ko"><head><title>{escape(spec.old_heading)} | MSDS 모아</title><link rel="canonical" href="{geo.ORIGIN+name}"><meta name="description" content="기존 설명"><meta property="og:title" content="기존 제목"><meta property="og:description" content="기존 설명"></head><body><header><div class="wrap hero"><h1>{escape(spec.old_heading)}</h1>\n<p class="msds-document-quick-answer" data-summary-batch="20261223" style="max-width:none;color:#f0f7f6"><strong>기존 제품</strong> — 일반 안내</p></div></header><main><a class="action msds-source-control" href="{escape(spec.source,quote=True)}" target="_blank" rel="noopener noreferrer" data-msds-primary-source="1">MSDS 다운로드</a><table>{facts}</table><details><summary>MSDS 읽기</summary><p>기존 안전 안내</p></details>{extra}</main></body></html>'''


def write(root,name,content):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content,encoding='utf-8')


def snapshot(root):
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}


class PilotTests(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.root=Path(self.tmp.name)/'site';self.root.mkdir()
        for name,spec in geo.SPECS.items():
            extra=f'<ul><li><a href="/{geo.ALIAS}">Kixx RD HD · 46</a></li><li><a href="/products/other.html">Kixx 46 (P)</a></li></ul>' if name==geo.PREFERRED else ''
            write(self.root,name,page(name,spec,extra))
        write(self.root,geo.REVIEW,'<p>원문 대조 2026년 12월 14일 · 신나 402 (하) TTA157 / AA02666-0000003853</p>')
        self.other='manufacturer-kixx.html'
        write(self.root,self.other,f'<p><a href="/{geo.ALIAS}">상세</a><a href="https://example.com/{geo.ALIAS}">외부</a><a href="/{geo.ALIAS}#foo">특정 항목</a></p><script>const example=\'<a href="/{geo.ALIAS}">미변경</a>\';</script>')
        write(self.root,'index.html','<p>홈은 그대로 유지</p>')
        extras=['products/other.html','products/other2.html']
        for name in extras:
            write(self.root,name,'<a href="https://example.com/other.pdf" data-msds-primary-source="1">MSDS 다운로드</a>')
        write(self.root,'sitemap.xml','<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>'+geo.ORIGIN+'sitemap-products.xml</loc></sitemap></sitemapindex>')
        write(self.root,'sitemap-products.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+geo.ORIGIN+n+'</loc><lastmod>2026-12-14</lastmod></url>' for n in [*geo.SPECS,self.other,'index.html',geo.REVIEW,*extras])+'</urlset>')
    def tearDown(self):self.tmp.cleanup()

    def test_dry_run_apply_and_idempotent(self):
        before=snapshot(self.root);plan,report=geo.make_plan(self.root)
        self.assertEqual(snapshot(self.root),before)
        self.assertEqual(report['alias_sitemap_entries_removed'],1)
        self.assertEqual(report['updated_internal_links'],1)
        self.assertEqual(len(report['other_same_primary_url_candidates']),1)
        self.assertEqual(len(plan),6)
        backup=geo.apply_plan(self.root,plan)
        self.assertEqual(set(snapshot(backup)),set(plan))
        self.assertNotEqual(snapshot(self.root),before)
        self.assertEqual(snapshot(self.root)['index.html'],before['index.html'])
        self.assertEqual(snapshot(self.root)['products/other.html'],before['products/other.html'])
        alias=(self.root/geo.ALIAS).read_text();preferred=(self.root/geo.PREFERRED).read_text()
        self.assertEqual(geo.Page(alias).canonical,[geo.ORIGIN+geo.PREFERRED])
        self.assertEqual(geo.Page(alias).primary,[geo.KIXX_PDF])
        self.assertEqual(geo.Page(preferred).primary,[geo.KIXX_PDF])
        self.assertNotIn(geo.ALIAS,preferred)
        self.assertIn('대표 자료 페이지',alias)
        self.assertIn('LB2767',preferred)
        self.assertIn('<details>',preferred)
        self.assertIn('data-summary-batch="20261223"',preferred)
        self.assertEqual(geo.Page((self.root/geo.THINNER).read_text()).primary,[geo.CK_PDF])
        self.assertIn('AA02666-0000003853',(self.root/geo.THINNER).read_text())
        self.assertIn('Sikafloor E-Lining Part A',(self.root/geo.SIKA).read_text())
        other=(self.root/self.other).read_text()
        self.assertIn(f'href="/{geo.PREFERRED}"',other)
        self.assertIn(f'https://example.com/{geo.ALIAS}',other)
        self.assertIn(f'/{geo.ALIAS}#foo',other)
        self.assertIn(f'const example=\'<a href="/{geo.ALIAS}"',other)
        self.assertNotIn(geo.ORIGIN+geo.ALIAS,geo.locs((self.root/'sitemap-products.xml').read_text()))
        self.assertIn(geo.ORIGIN+geo.PREFERRED,geo.locs((self.root/'sitemap-products.xml').read_text()))
        plan2,report2=geo.make_plan(self.root)
        self.assertEqual(plan2,{})
        self.assertEqual(report2['alias_sitemap_entries_removed'],0)

    def test_changed_pdf_rejected(self):
        f=self.root/geo.ALIAS;f.write_text(f.read_text().replace(geo.KIXX_PDF,'https://example.com/wrong.pdf'))
        before=snapshot(self.root)
        with self.assertRaisesRegex(ValueError,'Primary source changed'):geo.make_plan(self.root)
        self.assertEqual(snapshot(self.root),before)

    def test_live_download_button_without_marker(self):
        f = self.root / geo.THINNER
        html = f.read_text().replace(' msds-source-control', '').replace(
            ' data-msds-primary-source="1"', ''
        ).replace('>MSDS 다운로드</a>', '>MSDS PDF 열기 ↗</a>')
        updated = geo.transform_product(html, geo.THINNER, geo.SPECS[geo.THINNER])
        self.assertEqual(geo.Page(updated).primary, [geo.CK_PDF])
        with self.assertRaisesRegex(ValueError, 'Primary source changed'):
            geo.transform_product(html.replace(geo.CK_PDF, 'https://example.com/other.pdf'),
                                  geo.THINNER, geo.SPECS[geo.THINNER])

    def test_noindex_rejected(self):
        f=self.root/geo.THINNER;f.write_text(f.read_text().replace('</head>','<meta name="robots" content="noindex"></head>'))
        with self.assertRaisesRegex(ValueError,'noindex'):geo.make_plan(self.root)

    def test_canonical_conflict_rejected(self):
        f=self.root/geo.ALIAS
        f.write_text(f.read_text().replace(geo.ORIGIN+geo.ALIAS,geo.ORIGIN+'products/unrelated.html'))
        with self.assertRaisesRegex(ValueError,'canonical'):geo.make_plan(self.root)

    def test_missing_preferred_sitemap_rejected(self):
        f=self.root/'sitemap-products.xml';f.write_text(f.read_text().replace(geo.ORIGIN+geo.PREFERRED,geo.ORIGIN+'products/wrong.html'))
        with self.assertRaisesRegex(ValueError,'Preferred product'):geo.make_plan(self.root)

    def test_missing_site_or_proof_rejected(self):
        (self.root/geo.REVIEW).write_text('<p>no verified evidence</p>')
        with self.assertRaisesRegex(ValueError,'source check'):geo.make_plan(self.root)

    def test_concurrent_edit_rejected(self):
        plan,_=geo.make_plan(self.root);f=self.root/geo.SIKA;f.write_text(f.read_text()+'<!-- other edit -->')
        before=snapshot(self.root)
        with self.assertRaisesRegex(RuntimeError,'Concurrent edit'):geo.apply_plan(self.root,plan)
        self.assertEqual(snapshot(self.root),before)

    def test_write_failure_rollback(self):
        plan,_=geo.make_plan(self.root);before=snapshot(self.root)
        actual=geo.atomic_write;calls=0
        def fail_once(path,data,restore_stat=None):
            nonlocal calls
            calls+=1
            if calls==2:raise OSError('simulated write failure')
            return actual(path,data,restore_stat)
        with mock.patch.object(geo,'atomic_write',side_effect=fail_once):
            with self.assertRaisesRegex(OSError,'simulated'):geo.apply_plan(self.root,plan)
        self.assertEqual(snapshot(self.root),before)

if __name__=='__main__':main()
