# Automotive bulk checkpoint

New public Korean supplier SDS index paths:
- https://sds.octoral.com/en/show_localization_products/KR-kr
- https://sds.sherwin-automotive.com/en/show_localization_products/KR-kr
- https://sds.de-beer.com/en/show_localization_products/KR-kr

Official searches by catalog terms yielded more than 600 distinct numeric/alphanumeric document IDs so far. These are candidates, NOT individually verified. Included pages are found through explicit pagination links, not guessed document IDs. Sample PDF confirmed actual Korean text, exact imported grade, supplier and revision. Dedupe by official PDF bytes and normalized supplier/product plus current homepage data and four lazy-loaded source datasets.

Verified durable baseline: 29 staged from previous batch, 1 independently verified Jotun and 16 uniquely verified automotive PDFs (pilot JSON at c5cf5d6598928310f4ba28a1d82879132c1a46cd). Total 46 verified; latest counts may be higher in subsequent files. HTTPS PDFs linked, not republished. No live deployment confirmed. Source runner files are automotive-sds-collect.py and automotive-sds-verify.py. The collector writes three candidate arrays under bulk-auto/ and follows explicit pagination. The verifier takes MSDS_LIVE_SNAPSHOT environment variable pointing to a snapshot root with four manufacturer JSON files and the active home-search asset. It appends statuses independently from candidates. Candidate JSON in this branch is an early snapshot, not the latest. Useful extra source: https://msds.deco.akzonobel.com/ offers public form selectors Dulux TW - Korea / Korea / Korean; check Search Documents result and original PDF before considering it. Nippon Paint Marine Korean page points customers to their representative for SDS; exclude from public bulk count.

Next: keep collecting and verifying; distinguish original PDF verification from mere official candidate links. Build a cumulative new release from verified-only data, preserving prior bundles, and hand off once before 18:00 KST. 
