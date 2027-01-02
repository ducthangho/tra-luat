# Dot bien packet hep: python -B dh.py <thu muc chua ops/ .claude> <tam>
import sys,re,subprocess,shutil,concurrent.futures as cf
from pathlib import Path
R,T=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(); src=(R/'ops/ban_giao.py').read_text(encoding='utf-8')
M=[l for l in {
'id_bo_khop_toan':("return isinstance(value, str) and pattern.fullmatch(value) is not None","return isinstance(value, str) and pattern.match(value) is not None"),
'id_bo_kieu':("isinstance(value, str) and pattern","pattern"),
'positive_nhan_bool':("type(value) is int and","isinstance(value, int) and"),'positive_nhan_0':("value > 0","value >= 0"),
'freeze_bo_ghi_tiep':("            while left:\n                left = left[os.write(fd, left):]","            os.write(fd, left)"),
'freeze_bo_fsync':("            os.fsync(fd)\n        finally:\n            os.close(fd)\n        try:","        finally:\n            os.close(fd)\n        try:"),
'freeze_replace':("            os.link(name, path)","            os.replace(name, path); open(name,'w').close()"),
'freeze_kiem_truoc':("            os.link(name, path)","            if path.exists(): raise FileExistsError\n            os.replace(name, path); open(name,'w').close()"),
'freeze_bo_so_byte':("require(path.read_bytes() == data, 'conflict: immutable record differs')","pass"),
'freeze_de_lai_tam':("        os.unlink(name)","        pass"),
'freeze_don_chi_khi_ok':("    finally:\n        os.unlink(name)","    except ZeroDivisionError:\n        pass\n    else:\n        os.unlink(name)"),
'freeze_bo_sync_tep':("        _fsync_path(full)\n",""),'freeze_bo_sync_thu_muc':("            _fsync_path(directory)","            pass"),
'freeze_sync_mot_cap':("for directory in full.parents:","for directory in full.parents[:1]:"),
'pack_bo_khoa':("require(set(header) == {'repo', 'issue', 'event_id', 'to', 'work_id'}, 'invalid envelope header')","pass"),
'pack_bo_repo':("_matches(REPO, header['repo']) and positive","positive"),'pack_bo_issue':("_matches(REPO, header['repo']) and positive(header['issue'])","_matches(REPO, header['repo'])"),
'pack_bo_role':("header['to'] in ROLES and ",""),'pack_bo_event':("_matches(ID, header['event_id']) and ",""),'pack_bo_work':(" and _matches(ID, header['work_id'])",""),
'id_dai':("{0,127}","{0,128}"),
'unpack_bo_marker':("first.startswith(MARKER) and first","first"),'unpack_bo_sep':("require(sep and ","require("),'unpack_bo_duoi':(" and first.endswith(' -->')",""),
'unpack_bo_so':("same = wire == pack(header, body)","pack(header, body); same = True"),'unpack_bo_encode':("        wire.encode()\n        header","        header"),
'unpack_bo_recursion':("(RecursionError, TypeError, ValueError)","(TypeError, ValueError)"),'unpack_bo_type':("(RecursionError, TypeError, ValueError)","(RecursionError, ValueError)"),
'mo_ta_bam_than':("digest(wire.encode())}","digest(unpack(wire)[1].encode())}"),
'persist_khoa_bo_repo':("[info['repo'], info['issue'], info['event_id']]","[info['issue'], info['event_id']]"),
'persist_khoa_them_to':("info['event_id']]))","info['event_id'], info['to']]))"),
'persist_bo_bang_chung':("        freeze(path.with_suffix('.conflict.' + info['sha256']), data)\n","        raise\n"),
'persist_bo_kiem_cu':("    require(not any(path.parent.glob(path.name + '.conflict.*')), 'conflict: this event already has two envelopes')\n",""),
'gh_bo_rc':("    require(result.returncode == 0, f'cannot read the Issue: gh api rc={result.returncode}')\n",""),'gh_bo_han':(", timeout=60",""),
'doc_bo_cau_hinh':("    require(_matches(REPO, repo) and positive(issue) and actors, 'invalid Issue configuration')\n",""),'doc_bo_actors':(" and positive(issue) and actors,"," and positive(issue),"),
'doc_mot_trang':("len(rows) == 100:","False:"),'doc_99':("len(rows) == 100","len(rows) > 100"),
'doc_bo_listing':("        require(isinstance(rows, list), 'cannot read the Issue: invalid listing')\n",""),
'doc_bo_actor':("actor not in actors or not wire","not wire"),'doc_bo_marker':("actor not in actors or not wire.startswith(MARKER)","actor not in actors"),
'doc_marker_trong':("not wire.startswith(MARKER)","MARKER not in wire"),
'doc_user_none':("(row['user'] or {}).get('login')","row['user']['login']"),'doc_body_none':("row['body'] or ''","row['body']"),
'doc_bo_id':("positive(row['id']) and ",""),'doc_bo_issue_url':(" and row['issue_url'] == f'https://api.github.com/repos/{repo}/issues/{issue}'",""),
'doc_bo_sua':("            require(row['created_at'] == row['updated_at'], f'conflict: comment {row[\"id\"]} was edited')\n",""),
'doc_bo_dia_chi':("if (info['repo'], info['issue']) == (repo, issue):","if True:"),'doc_bo_dia_chi_repo':("if (info['repo'], info['issue']) == (repo, issue):","if info['issue'] == issue:"),
'hop_bo_luu':("            persist(store, wire)\n","            pass\n"),'hop_dung_som':("            conflict = conflict or exc","            raise"),'hop_nuot':("    if conflict:\n        raise conflict\n",""),
'hop_lay_sau':("events.setdefault(fact['event_id'], fact)","events[fact['event_id']] = fact"),'hop_khong_gop':("return [f for f in events.values() if","return [f for _, f in read_issue(repo, issue, actors, api) if"),
'hop_bo_role':("f['to'] == role and ",""),'hop_bo_work':(" and work in (None, f['work_id'])",""),'hop_luu_dan':("in list(read_issue(repo, issue, actors, api)):","in read_issue(repo, issue, actors, api):"),
'cli_bo_luu':("return {**persist(a.inbox, Path(a.envelope).read_bytes().decode()), 'status'","return {**describe(Path(a.envelope).read_bytes().decode()), 'status'"),
'cli_doc_text':("Path(a.body).read_bytes().decode()","Path(a.body).read_text(encoding='utf-8')"),'cli_bo_work':("a.to, a.work_id)","a.to)"),'cli_rc0':("sys.exit(f'handoff: {exc}')","print(f'handoff: {exc}')"),
}.items()]
def chay(x):
    n,(a,b)=x
    if src.count(a)!=1: return n,'MO_NEO %d'%src.count(a)
    d=T/n; shutil.rmtree(d,ignore_errors=True); (d/'ops').mkdir(parents=True); (d/'.claude/skills/work-packet').mkdir(parents=True)
    shutil.copy(R/'ops/ban_giao_test.py',d/'ops'); shutil.copy(R/'.claude/skills/work-packet/SKILL.md',d/'.claude/skills/work-packet'); (d/'ops/ban_giao.py').write_text(src.replace(a,b),encoding='utf-8')
    try: p=subprocess.run([sys.executable,'-B','ops/ban_giao_test.py'],cwd=d,capture_output=True,timeout=50)
    except subprocess.TimeoutExpired: return n,'TREO'
    e=p.stderr.decode(errors='replace'); f=len(re.findall('^FAIL: ',e,re.M)); r=len(re.findall('^ERROR: ',e,re.M))
    return n,'giet' if f else ('CHI_ERROR %d'%r if p.returncode else 'SONG')
with cf.ThreadPoolExecutor(4) as ex: K=list(ex.map(chay,[('DOI_CHUNG',("import argparse","import argparse"))]+M))
for n,k in K:
    if k!='giet': print(n,k)
g=sum(k=='giet' for _,k in K); dat=g==len(M) and K[0][1]=='SONG'; print(g,'/',len(M),'DAT' if dat else 'HONG'); sys.exit(not dat)
