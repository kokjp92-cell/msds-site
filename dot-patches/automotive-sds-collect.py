import html, urllib.parse as u,urllib.request as r, concurrent.futures as t, time, json,re, pathlib
domains={
 'octoral':('sds.octoral.com', ['Octobase','Octocryl','Octocoat','Eco','hardener','activator','thinner','degreaser','cleaner','primer','surfacer','clear','additive','basecoat','putty','toner','sealer','white','black','red','yellow','blue','green','metallic']),
 'sherwin':('sds.sherwin-automotive.com',['Ultra','premium','hardener','thinner','activator','degreaser','primer','surfacer','clear','additive','basecoat','putty','toner','sealer','white','black','red','yellow','blue','green','metallic']),
 'debeer':('sds.de-beer.com',['Berobase','Beromix','WaterBase','BeroBase','hardener','activator','thinner','degreaser','primer','surfacer','clear','additive','basecoat','putty','toner','sealer','white','black','red','yellow','blue','green','metallic']),
}
def fetch(uri):
 with r.urlopen(r.Request(uri,headers={'User-Agent':'MSDS Moa public document catalog verification'}),timeout=14) as res:
  return res.read(4000000).decode('utf8','replace')
def scan(x):
 b,(domain,terms)=x; base='https://'+domain
 rows={}; statuses={}
 Path=pathlib.Path; Path('bulk-auto').mkdir(exist_ok=True)
 if '/en/search_localization_products/KR-kr' not in fetch(base+'/en/show_localization_products/KR-kr'):
  return b,rows,{'skip':'Korean locale search form not verified'}
 for word in terms:
  first=base+'/en/search_localization_products/KR-kr?'+u.urlencode({'keywords':word})
  todo=[first]; seen=set(); found=set()
  while todo and len(seen)<12:
   uri=todo.pop(0)
   if uri in seen:continue
   seen.add(uri)
   try:s=fetch(uri)
   except Exception as e:
    statuses[word]=str(e)
    if '429' in str(e):
     return b,rows,statuses
    break
   for id,name in re.findall(r'<a[^>]*href="/en/download_document/KR-kr/([^"/]+)/file\.pdf"[^>]*>(.*?)</a>',s,re.I|re.S):
    found.add(id); rows[id]=dict(brand=b,id=id,title=html.unescape(re.sub(r'<[^>]+>','',name)).strip(),url=base+'/en/download_document/KR-kr/'+id+'/file.pdf',origin=uri)
   for href in re.findall(r'href="(/en/show_localization_products/KR-kr\?[^"]+)"',s):
    href=html.unescape(href); qs=u.parse_qs(u.urlsplit(href).query)
    if qs.get('keywords')==[word] and 'page' in qs:
     nexturi=u.urljoin(base,href)
     if nexturi not in seen and nexturi not in todo:todo.append(nexturi)
   time.sleep(.5)
  if word not in statuses:statuses[word]=len(found)
  (Path('bulk-auto')/(b+'.json')).write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=2)+'\n')
  (Path('bulk-auto')/(b+'-status.json')).write_text(json.dumps(statuses,ensure_ascii=False,indent=2)+'\n')
  print(b,word,len(found),len(rows),flush=True)
 return b,rows,statuses
with t.ThreadPoolExecutor(max_workers=3) as pool:
 for z in pool.map(scan,domains.items()):
  print('DONE',z[0],len(z[1]),z[2],flush=True)
