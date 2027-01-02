import subprocess,sys,shutil,re,os
from pathlib import Path
U,W,i,n=Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); src=(U/'ops/ban_giao.py').read_text()
LOOP_END="            if len(rows) < 100:\n                return observed\n"
MK="            require(mark_sent(rcpt, wire),\n                    'delivery_unknown: earlier delivery not visible on the Issue; check it before using a --receipt in a new directory')\n"
SVB="            if where is not None:\n                save_attempt(where, [exc.response])\n"
SV="            save_attempt(where, [posted])\n"
UNSENT="        if where is not None:\n"+MK
ONLY="wire, fact, resp = self._fetch(oid)\n"
L=[('DOI_CHUNG','import argparse','import argparse'),
('dau_khi_doc',ONLY,ONLY+"            if rcpt is not None: mark_sent(rcpt, wire)\n"),
('dau_khi_doc_truoc_POST',ONLY,ONLY+"            if rcpt is not None and known is None: mark_sent(rcpt, wire)\n"),
('dau_phan_hoi_POST',SV,SV+"            mark_sent(rcpt, posted.value['body'])\n"),
('dau_sau_POST',(UNSENT,SV),('',SV+"            mark_sent(rcpt, wire)\n")),
('dau_truoc_doc',"        found = self._reconcile(header['event_id'], wire, known, self.store, rcpt)\n        if found:\n","        if rcpt is not None: mark_sent(rcpt, wire)\n        found = self._reconcile(header['event_id'], wire, known, self.store, rcpt)\n        if found:\n"),
('dau_theo_ten',"return Path(receipt_path).parent / (envelope[:32] + '.delivery')","return Path(receipt_path).parent / (envelope[:32] + Path(receipt_path).name + '.delivery')"),
('dau_theo_su_kien',"digest(data)) / 'sent', data)","digest(unpack(wire)[0]['event_id'].encode())) / 'sent', data)"),
*[(f'dau_khi_tu_choi_{x}',ONLY,f"""try: wire, fact, resp = self._fetch(oid)
            except HandoffError:
                got = self.api(f'{{self.base}}/comments/{{oid}}').value['body']; head = unpack(got)[0]
                if rcpt is not None and head['{x}'] != self.{x}: mark_sent(rcpt, got)
                raise
""") for x in ('repo','issue')],
('dau_listing_noi_khac',"        for oid, listed in sorted(before.items()):\n            wire, fact, resp = self._fetch(oid)\n","        for oid, listed in sorted(before.items()):\n            if rcpt is not None and unpack(listed)[0]['repo'] != self.repo: mark_sent(rcpt, listed)\n            wire, fact, resp = self._fetch(oid)\n"),
('get_truoc_danh_sach_hai',"        before = self.scan(event)\n        require(before == self.scan(event)","        before = self.scan(event); [self._fetch(x) for x in before]\n        require(before == self.scan(event)"),
('so_moi_su_kien',"require(before == self.scan(event)","require((before, self.scan()) == (self.scan(event), self.scan())"),
('chan_listing_user',"                wire = row['body']\n","                wire = row['body']\n                if row.get('user', {}).get('login') not in self.actors: continue\n"),
('bo_kiem_issue_url',"\n                and obj.get('issue_url') == f'https://api.github.com/{self.base}/{self.issue}'",""),
('tra_byte_POST',"return found[1], [posted, found[2]]","return found[1], [posted, found[2]._replace(raw=posted.raw)]"),
('tra_at_POST',"return found[1], [posted, found[2]]","return found[1], [posted, found[2]._replace(at=posted.at)]"),
('at_2099','result.returncode, _utc_now())',"result.returncode, '2099-01-01T00:00:00Z')"),
('nam_2099',"isoformat().replace('+00:00', 'Z')","isoformat().replace('+00:00', 'Z').replace(str(datetime.now().year), '2099')"),
('raw_rong_mot_phan_hoi',"'responses': [_audit(r) for r in responses]","'responses': [_audit(r if len(responses) > 1 or r.method == 'POST' else r._replace(raw=b'')) for r in responses]"),
('raw_rong_reconcile',"        responses = [get_resp]\n","        responses = [get_resp._replace(raw=b'')]\n"),
('bo_luu_khi_da_co',"return found[1], [found[2]]","return found[1], []"),
('luu_truoc_dau_loi_nuot',SV,"            try: save_attempt(where, [posted])\n            except HandoffError: pass\n"),
('actor_dau','set(actors)','set(actors[:1])'),('actor_cuoi','set(actors)','set(actors[-1:])'),
('bo_luu_reconcile',"    save_attempt(delivery_dir(a.receipt, fact['sha256']), responses, fact)","    a.cmd == 'post' and save_attempt(delivery_dir(a.receipt, fact['sha256']), responses, fact)"),
('at_Z','result.returncode, _utc_now())',"result.returncode, 'Z')"),('at_co_dinh','result.returncode, _utc_now())',"result.returncode, '2026-01-01T00:00:00Z')"),('utcnow_Z',"return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')","return 'Z'"),('utcnow_co_dinh',"return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')","return '2026-01-01T00:00:00Z'"),
('utf8_thay','strict(got.raw.decode())',"strict(got.raw.decode(errors='replace'))"),
('raw_GET_rong2',"{**row, 'raw': resp.raw.decode()}","{**row, 'raw': resp.raw.decode() if resp.method == 'POST' else ''}"),
('bo_recursion','except (RecursionError, UnicodeEncodeError)','except UnicodeEncodeError'),('bo_unicode','except (RecursionError, UnicodeEncodeError)','except RecursionError'),('bo_encode','        wire.encode()\n        header','        header'),

('bo_rcpt_truoc_POST','wire, known, self.store, rcpt)','wire, known, self.store)'),
('dau_khong_nguyen_tu',"    return freeze(delivery_dir(receipt_path, digest(data)) / 'sent', data)","    p = delivery_dir(receipt_path, digest(data)) / 'sent'; new = not p.exists(); freeze(p, data); return new"),
('bo_dau_truoc_POST',UNSENT,''),('bo_luu_POST_hong',SVB,''),('bo_luu_POST',SV,'            pass\n'),
('bo_raw_hex',"{**row, 'raw': None, 'raw_hex': resp.raw.hex()}","{**row, 'raw': None}"),('raw_thay_the',"{**row, 'raw': None, 'raw_hex': resp.raw.hex()}","{**row, 'raw': resp.raw.decode(errors='replace')}"),
('rc_mat',"Response(verb, endpoint, None, result.stdout, result.returncode","Response(verb, endpoint, None, result.stdout, 0 if result.returncode == 0 else 9"),
('endpoint_rong','Response(verb, endpoint, None','Response(verb, "", None'),('endpoint_audit','row = resp._replace(value=None)',"row = resp._replace(value=None, endpoint='')"),
('at_rong','result.returncode, _utc_now())',"result.returncode, '')"),
('rc_loi_thuong',"raise BadResponse(f'delivery_unknown: gh api rc={got.rc}', got)","raise HandoffError(f'delivery_unknown: gh api rc={got.rc}')"),
('rong_loi_thuong',"raise BadResponse('delivery_unknown: empty gh api response', got)","raise HandoffError('delivery_unknown: empty gh api response')"),
('json_loi_thuong',"raise BadResponse(f'delivery_unknown: invalid JSON response: {exc}', got)","raise HandoffError(f'delivery_unknown: invalid JSON response: {exc}')"),
('msg_after','check it before using','check it after using'),('thu_muc_16','envelope[:32]','envelope[:16]'),('thu_muc_64','envelope[:32]','envelope'),
('tra_GET_cuoi',"        return found\n\n    def reconcile(","        return (*found[:2], resp) if found else None\n\n    def reconcile("),
('giu_GET_dau',"found = (wire, fact, resp)","found = (wire, fact, found[2] if found else resp)"),
('tra_at_GET_cuoi',"        return found\n\n    def reconcile(","        return (*found[:2], found[2]._replace(at=resp.at)) if found else None\n\n    def reconcile("),
('bo_gioi_han_receipt',"<= 2 * 150","<= 2 * 1500"),
('gioi_han_151',"<= 2 * 150","<= 2 * 151"),('gioi_han_149',"<= 2 * 150","<= 2 * 149"),
('chi_do_duong_go',"len(full.encode(","len(str(path).encode("),
('dem_ky_tu',"len(full.encode('utf-16-le', 'surrogatepass'))","2 * len(full)"),
('cho_dau_hoi',"'?' not in full and ",""),
('cho_hai_cham',"'..' not in re.split(r'[/\\\\:]' if os.name == 'nt' else '/', str(path)) and ",""),
('hai_cham_sau_rut_gon',"'..' not in re.split(r'[/\\\\:]' if os.name == 'nt' else '/', str(path))","'..' not in Path(full).parts"),
('cam_chuoi_hai_cham',"'..' not in re.split(r'[/\\\\:]' if os.name == 'nt' else '/', str(path))","'..' not in str(path)"),
('at_2099_khi_thanh_cong',"return got._replace(value=strict(got.raw.decode()))","return got._replace(value=strict(got.raw.decode()), at='2099-01-01T00:00:00Z')"),
('raw_sai_khi_thanh_cong',"return got._replace(value=strict(got.raw.decode()))","return got._replace(value=strict(got.raw.decode()), raw=canonical(strict(got.raw.decode())))"),
('ghi_do_van_di_tiep',"            tmp.unlink()\n            raise\n","            tmp.unlink()\n"),('ghi_do_de_lai_tep',"            tmp.unlink()\n            raise\n","            raise\n"),
('xoa_dau_khi_phan_hoi_hong',SVB,SVB+"                (where / 'sent').unlink()\n"),
('dung_duong_go',"    return Path(full)\n","    return Path(path)\n"),
('chi_chuan_hoa_post',"    if a.cmd != 'inbox':\n        a.receipt","    if a.cmd == 'post':\n        a.receipt"),
('chi_chuan_hoa_reconcile',"    if a.cmd != 'inbox':\n        a.receipt","    if a.cmd == 'reconcile':\n        a.receipt"),
('nuot_loi_doc_receipt',"    except FileNotFoundError:\n        return None\n\n\ndef mark_sent","    except OSError:\n        return None\n\n\ndef mark_sent"),
('bo_so_phong_bi',"            require(expected == found[0], 'conflict: expected event bytes differ')","            pass"),
('nuot_loi_POST',SVB+"            raise\n",SVB+"            return self._reconcile(header['event_id'], wire, None, self.store, rcpt)[1], [exc.response]\n"),
]
if not 0<=i<n or not L[i::n]: sys.exit('phan rong hay sai: khong do gi')
xau=[]
for nm,a,b in L[i::n]:
    t=src; aa,bb=((a,),(b,)) if isinstance(a,str) else (a,b)
    if any(t.count(x)!=1 for x in aa): print(nm,'=> NEO',[t.count(x) for x in aa]); xau.append(nm); continue
    for x,y in zip(aa,bb): t=t.replace(x,y)
    d=W/nm
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(U,d,symlinks=True); (d/'ops/ban_giao.py').write_text(t)
    r=subprocess.run([sys.executable,'-B','ops/ban_giao_test.py'],cwd=d,capture_output=True,text=True,timeout=60,env={**os.environ,'TMPDIR':'/dev/shm'})
    F=len(re.findall(r'^FAIL: ',r.stderr,re.M)); E=re.findall(r'^ERROR: .*',r.stderr,re.M)
    print(nm,'=>','SONG' if r.returncode==0 else f'CHET fail={F} error={len(E)}',E[:1],flush=True); shutil.rmtree(d)
    if (r.returncode!=0)==(nm=='DOI_CHUNG') or (nm!='DOI_CHUNG' and (not F or E)): xau.append(nm)
print('DAT' if not xau else f'HONG {xau}'); sys.exit(bool(xau))
