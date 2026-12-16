#!/usr/bin/env python3
"""Read-only (for the site) diagnostics for the reviewed MSDS rollout."""
import argparse, ast, base64, collections, concurrent.futures, hashlib, json, lzma, os, pathlib, re, shutil, socket, sys, tempfile, time, urllib.error, urllib.parse
EXPECTED="cf195d87b1b89b597f512e58181a3827dd54ac735b577591e9fe67f6f3ab5d2e"
def save(path,data):
 fd,name=tempfile.mkstemp(dir=path.parent,prefix='.msds-check-')
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2)
  os.replace(name,path)
 finally:
  pathlib.Path(name).unlink(missing_ok=True)
def load_verified(path):
 b=path.read_bytes()
 if hashlib.sha256(b).hexdigest()!=EXPECTED:raise ValueError('Installer checksum differs. Use the original v2 installer.')
 parsed=ast.parse(b)
 safe=[n for n in parsed.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef)) or (isinstance(n,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='DATA' for k in n.targets))]
 g={'__name__':'msds_v2_verify_only'}
 exec(compile(ast.Module(body=safe,type_ignores=[]),str(path),'exec'),g)
 z=json.loads(lzma.decompress(base64.b85decode(''.join(g['DATA'].splitlines()))))
 return g['verify'],z,hashlib.sha256(g['DATA'].encode()).hexdigest()
def identify(e):
 if isinstance(e,urllib.error.HTTPError):return 'HTTP_'+str(e.code),e.code in (429,500,502,503,504)
 if isinstance(e,urllib.error.URLError):e=e.reason
 if isinstance(e,(TimeoutError,socket.timeout)) or 'timed out' in str(e).casefold():return 'TIMEOUT',True
 return ' '.join(str(e).split())[:160].encode('ascii','backslashreplace').decode(),False
def describe(i,r,why):
 raw=r.get('document_id') or r.get('code') or ''
 if isinstance(raw,list):raw='/'.join(map(str,raw))
 raw=str(raw).encode('ascii','backslashreplace').decode()[:70]
 host=urllib.parse.urlsplit(r['pdf']).hostname
 return f'{i+1:03d} {host} {raw} {why}'.strip()
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('installer',type=pathlib.Path);p.add_argument('--pack-only',action='store_true',help=argparse.SUPPRESS);a=p.parse_args(argv)
 verify,z,bid=load_verified(a.installer)
 items=z['pending']
 if len(items)!=145:raise ValueError('Unexpected pending set')
 if a.pack_only:print('LOCAL PACKAGE OK: 145 original PDFs');return 0
 if os.geteuid()==0:raise ValueError('Run the diagnostics without sudo')
 if not shutil.which('pdftotext'):raise ValueError('pdftotext is unavailable')
 folder=a.installer.parent.resolve(); checkpoint=folder/'source-checkpoint.json'; report=folder/'source-report.json'; bad=[];first=time.time(); ok={}
 try:
  state=json.loads(checkpoint.read_text())
  if state.get('bundle')==bid and 0<=first-state.get('utc',0)<3600:
   first=state['utc']
   ok={int(i):h for i,h in state.get('verified',{}).items() if i.isdigit() and 0<=int(i)<len(items) and re.fullmatch(r'[0-9a-f]{64}',h)}
 except (OSError,ValueError,TypeError):pass
 def run(i):
  for attempt in range(2):
   try:return i,verify(items[i]),None
   except Exception as e:
    reason,retry=identify(e)
    if not retry or attempt: return i,None,reason
    time.sleep(1.5)
 def snapshot():
  save(checkpoint,{'bundle':bid,'utc':first,'verified':ok})
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  futures=[pool.submit(run,i) for i in range(len(items)) if i not in ok]
  for f in concurrent.futures.as_completed(futures):
   i,h,why=f.result()
   if h:ok[i]=h
   else:bad.append((i,why))
   if len(ok)%12==0:snapshot()
 snapshot()
 bad.sort()
 save(report,{'total':len(items),'verified':len(ok),'held':[{'index':i+1,'host':urllib.parse.urlsplit(items[i]['pdf']).hostname,'code':items[i].get('document_id') or items[i].get('code'),'reason':why} for i,why in bad]})
 print(f'SOURCE CHECK: {len(ok)}/{len(items)}; HELD: {len(bad)}; SITE UNCHANGED')
 if bad:
  print('--- HELD BEGIN ---')
  for i,why in bad:print(describe(i,items[i],why))
  print('--- HELD END ---')
  return 2
 proof=folder/'proof.json'
 if proof.exists():raise ValueError('Proof already exists; no site changes')
 save(proof,{'bundle':bid,'utc':first,'pdfs':[(row['name'],ok[i]) for i,row in enumerate(items)]})
 print('CHECK OK: '+str(folder))
 return 0
if __name__=='__main__':
 try:sys.exit(main())
 except (OSError,ValueError) as e:sys.exit('CHECK STOPPED: '+str(e))
