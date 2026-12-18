"""Quét mọi trang comment của từng Issue, in số trang, số comment và comment có dòng đầu bắt đầu bằng 'bac:'."""
import sys,json,subprocess
for n in sys.argv[1:]:
  trang=0;dem=0;bac=[]
  while True:
    trang+=1
    a=json.loads(subprocess.check_output(['gh','api',f'repos/ducthangho/tra-luat/issues/{n}/comments?per_page=100&page={trang}']))
    dem+=len(a)
    for c in a:
      d=(c.get('body') or '').split('\n',1)[0]
      if d.startswith('bac:'): bac.append(dict(url=c['html_url'],dong_dau=d))
    if len(a)<100: break
  print(json.dumps(dict(issue=int(n),so_trang=trang,so_comment=dem,bac=bac),ensure_ascii=False))
