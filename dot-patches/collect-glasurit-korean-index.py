from pathlib import Path
import json,re,html
origin='https://www.glasurit.com/en-int/safety-data-sheets?country=KR&lang=KO'
index={}
pages=[]
for p in sorted(Path('glasurit').glob('*.html'),key=lambda p:int(p.stem)):
 s=p.read_text(errors='replace')
 if 'table-row' not in s:continue
 n=0
 for tr in re.findall(r'<tr class="table-row">(.*?)</tr>',s,re.S):
  m=re.search(r'https://msds\.glasurit\.com/files/(\d+)_MSDS_KR_KO\.PDF',tr)
  if not m:continue
  vals=[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall('<td class="table-cell">(.*?)</td>',tr,re.S)]
  if len(vals)<6 or vals[4:6]!=['South Korea','KO'] or vals[1].lstrip('0')!=m[1]: continue
  row=[vals[0],vals[1],vals[2],vals[3],m[1],int(p.stem)]; n+=1
  if row[1] not in index:index[row[1]]=row
 pages.append([int(p.stem),n])
print(pages,'unique Korea/Korean candidate IDs:',len(index))
z={'state':'Candidate index metadata only; originals not verified except separate verification ledger.','origin':origin,'columns':['official SKU','full product number','product code','official product name','PDF number','zero-indexed results page'],'pages':pages,'candidates':list(index.values())}
Path('glasurit-compact.json').write_text(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n')
