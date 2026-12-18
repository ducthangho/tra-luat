"""Quét mọi trang comment: dòng đầu 'bac:', mọi dòng 'thu_hoi_uy_quyen:', và comment của chủ kho sau một mốc (để đọc rút/thu hẹp)."""
import sys,json,subprocess
moc=sys.argv[1]; dsach_moc=set(sys.argv[2].split(',')); issues=sys.argv[3:]
for n in issues:
  trang=0;dem=0;bac=[];thu=[];sau=[]
  while True:
    trang+=1
    a=json.loads(subprocess.check_output(['gh','api',f'repos/ducthangho/tra-luat/issues/{n}/comments?per_page=100&page={trang}']))
    dem+=len(a)
    for c in a:
      b=c.get('body') or ''; d=b.split('\n',1)[0]
      if d.startswith('bac:'): bac.append(dict(url=c['html_url'],dong=d))
      for l in b.split('\n'):
        if l.startswith('thu_hoi_uy_quyen:'): thu.append(dict(url=c['html_url'],dong=l))
      if n in dsach_moc and c['user']['login']=='ducthangho' and (c['created_at']>moc or c['updated_at']>moc):
        sau.append(dict(id=c['id'],created_at=c['created_at'],updated_at=c['updated_at'],dong_dau=d[:100]))
    if len(a)<100: break
  print(json.dumps(dict(issue=int(n),so_trang=trang,so_comment=dem,bac=bac,thu_hoi_uy_quyen=thu,sau_moc_7831365612=sau if n in dsach_moc else None),ensure_ascii=False))
