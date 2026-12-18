"""Đọc một Issue hay comment qua gh api: in id, url, tác giả, thời điểm, sha256 thân và thân+LF, lưu thân ra tệp."""
import sys,json,subprocess,hashlib
loai,so,ra=sys.argv[1],sys.argv[2],sys.argv[3]
p='repos/ducthangho/tra-luat/'+('issues/comments/' if loai=='c' else 'issues/')+so
j=json.loads(subprocess.check_output(['gh','api',p]))
b=(j.get('body') or '').encode('utf-8'); open(ra,'wb').write(b)
dau=b.decode().split('\n',1)[0]
print(json.dumps(dict(id=j['id'],html_url=j['html_url'],tac_gia=j['user']['login'],created_at=j['created_at'],updated_at=j['updated_at'],
 sha256_than=hashlib.sha256(b).hexdigest(),sha256_than_LF=hashlib.sha256(b+b'\n').hexdigest(),so_byte=len(b),dong_dau=dau,
 ghi_ho=('Quyết định chủ kho — ghi hộ' in dau)),ensure_ascii=False))
