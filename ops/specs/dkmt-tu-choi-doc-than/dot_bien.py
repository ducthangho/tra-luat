import subprocess,shutil,os,sys,concurrent.futures as c,pathlib,re
# Cách dùng: dot_bien.py <thư mục rust đã áp bản vá> <thư mục làm việc trống>
# Mỗi luồng một bản sao của cây và một target riêng. In (tên, mã thoát, các ca FAILED, thông báo).
N,B=map(pathlib.Path,sys.argv[1:3]); g=(N/'dkmt-hostd/src/http_server.rs').read_text()
def r(a,b):
    assert g.count(a)==1,(a,g.count(a)); return g.replace(a,b)
CALL='return drain_refused(&mut reader, refused_body_len(coding, length, cfg.max_body_bytes));'
DL='let deadline = Instant::now() + REFUSED_BODY_LIMIT;\n    let mut rest'
CF='reader: &mut BufReader<TcpStream>, left: usize) {\n'
LP='while rest.limit() > 0 && arm(rest.get_ref(), deadline).is_ok() && matches!(rest.read(&mut sink), Ok(1..)) {}'
RP='            match status {\n                415 =>'
def o(why,x): return r(CALL,'if why == "%s" { %s }\n            '%(why,x)+CALL)
def c5(x): return r(RP,'            if status == 404 { %s }\n'%x+RP)
def lim(x): return r(DL,'let deadline = Instant::now() + %s;\n    let mut rest'%x)
def left(x): return r(CF,CF+'    let left = %s;\n'%x)
TE='        (Some(_), _) => max,\n'; CL='(None, Some(n)) => n.parse().map_or(max, |n: usize| n.min(max)),'; NO='(None, None) => 0,'
CUT='match (transfer_encoding, content_length) {\n'
M={'goc_ban_va':g,
'D1_C1':o('Forbidden host header','return;'),'D1_C2':o('Cross-origin requests are forbidden','return;'),'D1_C3':o('Unauthorized','return;'),'D1_C4':o('Unsupported Media Type: Content-Type must be application/json','return;'),'D1_C5':o('Not found','return;'),
'D1_wants_close':r(CALL,'if wants_close { return; }\n            '+CALL),
'D1_khong_wants_close':r(CALL,'if !wants_close { return; }\n            '+CALL),
'D2_doc_mot_lan':r(LP,LP.replace('while','if')),
'D2_bo_qua_bo_dem':r(LP,'let mut left = left; while left > 0 && arm(rest.get_ref(), deadline).is_ok() { let n = left.min(sink.len()); match rest.get_mut().get_mut().read(&mut sink[..n]) { Ok(n @ 1..) => left -= n, _ => break } }'),
'D2_thieu_mot_byte':left('left.saturating_sub(1)'),
'D2_qua_tran_khoi_cuoi':r(LP,'let mut left = left; while left > 0 && arm(rest.get_ref(), deadline).is_ok() { match rest.get_mut().read(&mut sink) { Ok(n @ 1..) => left = left.saturating_sub(n), _ => break } }'),
'D2_bo_max_khi_biet':r(CL,CL.replace('n.min(max)','n')),
'D2_bo_max_khi_khong_ro':r(CL,CL.replace('map_or(max','map_or(usize::MAX')).replace(TE,TE.replace('max','usize::MAX')),
'D2_hong_la_0':r(CL,CL.replace('map_or(max','map_or(0')),
'D2_bo_TE':r(TE,'').replace('(None, Some(n))','(_, Some(n))').replace('(None, None) =>','(_, None) =>'),
'D2_chi_chunked':r(TE,'        (Some(c), _) if c.contains("chunked") => max,\n').replace('(None, Some(n))','(_, Some(n))').replace('(None, None) =>','(_, None) =>'),
'D2_uu_tien_CL':r(TE,'        (Some(_), None) => max,\n').replace('(None, Some(n))','(_, Some(n))'),
'D2_ca_hai_bo_max':r(TE,'        (Some(_), Some(_)) => usize::MAX,\n'+TE),
'D2_ca_hai_16':r(TE,'        (Some(_), Some(_)) => 16,\n'+TE),
'D2_khong_khai_van_cho':r(NO,'(None, None) => max,'),
'D2_0_van_cho':r(CL,CL.replace('n.min(max)','if n == 0 { max } else { n.min(max) }')),
'D2_tran_64K':left('left.min(64 << 10)'),'D2_tran_8M':left('left.min(8 << 20)'),
'D3_200':lim('Duration::from_millis(200)'),'D3_900':lim('Duration::from_millis(900)'),'D3_1200':lim('Duration::from_millis(1200)'),'D3_1500':lim('Duration::from_millis(1500)'),'D3_10s':lim('Duration::from_secs(10)'),
'D3_400_hong':r(CALL,'if length.is_some_and(|v| v.parse::<usize>().is_err()) { let _ = reader.get_ref().set_read_timeout(Some(Duration::from_millis(400))); let _ = reader.read(&mut [0u8; 200_000]); return; }\n            '+CALL),
'D3_han_moi_lan':r('arm(rest.get_ref(), deadline)','arm(rest.get_ref(), Instant::now() + REFUSED_BODY_LIMIT)').replace('let deadline = Instant::now() + REFUSED_BODY_LIMIT;\n    let mut rest','let mut rest'),
'D3_gui_them':r(LP,LP.replace('{}','{ if left < 200_000 && rest.limit() % 100 == 80 { thread::sleep(Duration::from_millis(100)); let _ = rest.get_mut().get_mut().write_all(b"x"); thread::sleep(Duration::from_millis(800)); } }')),
'D4_doi_EOF':r(LP,LP+' while arm(reader, deadline).is_ok() && matches!(reader.read(&mut sink), Ok(1..)) {}'),
'D4_EOF_khong_dung':r(LP,'while rest.limit() > 0 && arm(rest.get_ref(), deadline).is_ok() { let _ = rest.read(&mut sink); }'),
'D4_khong_khai_250':r(NO,'(None, None) => { thread::sleep(Duration::from_millis(250)); 0 }'),
'D4_C5_giu_300':o('Not found','drain_refused(&mut reader, refused_body_len(coding, length, cfg.max_body_bytes)); thread::sleep(Duration::from_millis(300)); return;'),
'D4_drain_briefly':r(CALL,'let _ = (coding, length); return drain_briefly(&mut reader);'),
'D5_thong_bao':r('_ => Some((404, "Not found"))','_ => Some((404, "Missing"))'),
'D5_keep_alive':c5('reply.close = false;'),'D5_gzip':c5('reply.advertise_gzip = false;'),'D5_proof':c5('reply.proof = None;'),
'D5_415_dang_khac':r('                415 => reply.refuse(reader.get_mut(), status, -32600, why),\n',''),
'X_doc_truoc':c5('let (coding, length) = (head.headers.get("transfer-encoding"), head.headers.get("content-length")); drain_refused(&mut reader, refused_body_len(coding, length, cfg.max_body_bytes)); return reply.refuse_plain(reader.get_mut(), status, why);'),
}
# han bat dau truoc khi doc phan dau
e=r('    while let Some(head) = read_head(&mut reader) {','    loop {\n        let begun = Instant::now();\n        let Some(head) = read_head(&mut reader) else { break };')
e=e.replace(CF,CF.replace('left: usize)','left: usize, begun: Instant)')).replace(DL,DL.replace('Instant::now()','begun')).replace(CALL,CALL.replace('cfg.max_body_bytes))','cfg.max_body_bytes), begun)')).replace('drain_refused(&mut reader, left);','drain_refused(&mut reader, left, Instant::now());')
M['D3_han_truoc_phan_dau']=e
assert len(set(M.values()))==len(M)
q=list(M); W=8
def lam(w):
    d=B/f'v{w}'
    if not d.exists(): shutil.copytree(N,d/'rust',ignore=shutil.ignore_patterns('target'))
    out=[]
    for n in q[w::W]:
        (d/'rust/dkmt-hostd/src/http_server.rs').write_text(M[n])
        e={**os.environ,'CARGO_TARGET_DIR':str(d/'t')}
        p=subprocess.run(['/root/.cargo/bin/cargo','+1.83.0','test','--locked','--offline','--config','profile.dev.debug=false','refusal'],cwd=d/'rust/dkmt-hostd',env=e,capture_output=True,text=True,timeout=100)
        o=p.stdout+p.stderr
        do=re.findall(r'test http_server::tests::(\S+) \.\.\. FAILED',o); ly=[l.strip()[:230] for l in o.splitlines() if re.match(r'^(\[\(|no body|whole|more|silent|\d.*s$|assertion|error)',l.strip())]
        out.append((n,p.returncode,do,ly[:3]))
    return out
with c.ThreadPoolExecutor(W) as x:
    for o in x.map(lam,range(W)):
        for l in o: print(l,flush=True)
