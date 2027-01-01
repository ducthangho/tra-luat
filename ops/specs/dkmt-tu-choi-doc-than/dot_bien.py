"""Đột biến của đặc tả dkmt-tu-choi-doc-than, tiêu chí A3.

Cách dùng: dot_bien.py <thư mục rust đã áp bản vá> <thư mục làm việc trống>

Chạy không mạng, nên cần các crate đã tải sẵn (`cargo fetch --locked`). Dùng 6 luồng, mỗi luồng một target riêng
và cần khoảng 2 GB bộ nhớ trống.

Mỗi đột biến phải làm đúng ca nêu trong MONG đỏ với đúng lý do nêu ở đó. Ba kết luận:
GIET: ca ấy đỏ, lý do khớp, không có lỗi dựng cảnh. SONG: mọi ca đạt. KHONG_DO_DUOC: mọi trường hợp khác, gồm
không biên dịch, mở cổng hỏng, quá giờ, đỏ vì lý do khác. Log đầy đủ nằm ở <thư mục làm việc>/log/<tên>.log.
Thoát 0 chỉ khi bản vá đạt cả trước lẫn sau, mọi đột biến là GIET, và mọi đối chứng ra đúng kết luận của nó.
"""
import concurrent.futures, os, pathlib, re, shutil, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

NGUON, VIEC = (pathlib.Path(p).resolve() for p in sys.argv[1:3])
g = (NGUON / 'dkmt-hostd/src/http_server.rs').read_text(encoding='utf-8')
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
HOST='    if !is_allowed_host_header(header("host"), &cfg.allowed_hosts) {\n        return Some((403, "Forbidden host header"));\n    }\n'
ORIGIN='    if head.headers.contains_key("origin") {\n        return Some((403, "Cross-origin requests are forbidden"));\n    }\n'
KHOA='    if !cfg.secret.is_empty() && !timing_safe_equal_secret(header("x-dkmt-secret").unwrap_or(""), &cfg.secret) {\n        return Some((401, "Unauthorized"));\n    }\n'
C4='    if head.path == "/mcp" && !is_json_content_type(header("content-type")) {\n        return Some((415, "Unsupported Media Type: Content-Type must be application/json"));\n    }\n'
def doi_cho(a,b): return r(a+b,b+a)
M={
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
'D2_TE_rong':r('match (transfer_encoding, content_length) {','match (transfer_encoding.filter(|c| !c.is_empty()), content_length) {'),
'D2_khong_ro_1M':r('    match (transfer_encoding, content_length) {','    let (whole, max) = (max, max.min(1 << 20));\n    match (transfer_encoding, content_length) {').replace('n.min(max)','n.min(whole)'),
'D2_cho_goi_1M':r(CALL,CALL.replace('cfg.max_body_bytes','if coding.is_some() { cfg.max_body_bytes.min(1 << 20) } else { cfg.max_body_bytes }')),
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
'D5_C2_truoc_C1':doi_cho(HOST,ORIGIN),'D5_C3_truoc_C2':doi_cho(ORIGIN,KHOA),'D5_C4_truoc_C3':r(KHOA,C4+KHOA),
'D5_415_dang_khac':r('                415 => reply.refuse(reader.get_mut(), status, -32600, why),\n',''),
'D1_doc_truoc_khi_tra_loi':c5('let (coding, length) = (head.headers.get("transfer-encoding"), head.headers.get("content-length")); drain_refused(&mut reader, refused_body_len(coding, length, cfg.max_body_bytes)); return reply.refuse_plain(reader.get_mut(), status, why);'),
}
# han bat dau truoc khi doc phan dau
e=r('    while let Some(head) = read_head(&mut reader) {','    loop {\n        let begun = Instant::now();\n        let Some(head) = read_head(&mut reader) else { break };')
e=e.replace(CF,CF.replace('left: usize)','left: usize, begun: Instant)')).replace(DL,DL.replace('Instant::now()','begun')).replace(CALL,CALL.replace('cfg.max_body_bytes))','cfg.max_body_bytes), begun)')).replace('drain_refused(&mut reader, left);','drain_refused(&mut reader, left, Instant::now());')
M['D3_han_truoc_phan_dau']=e
assert len(set(M.values())) == len(M)

A1, A2, A6 = ('a_refusal_takes_the_late_body_before_closing', 'a_refusal_waits_no_longer_than_it_must',
              'a_refusal_reads_what_the_head_allows_and_no_more')
# Tên đột biến: (ca phải đỏ, lý do phải có, mẫu mọi dòng lý do của A1 và A2 phải khớp,
#                chuỗi phải có trong thông báo của ca ấy, chuỗi không được có).
DONG_SOM, GIU_LAU = r'(InParts|EndsEarly): not open: (Ok\(0\)|Err)', r'close: Ok\(0\) '
MOT_GIAY, QUA_LAU = GIU_LAU + r'1\.[01]', r'close: Err\(.*(WouldBlock|TimedOut)'
SO = r'assertion `left == right` failed: '


def tra_loi(cho, co=(), khong=()):
    return A1, rf'^C{cho} .*: answer: ', rf'^C{cho} .*: answer: ', co, khong


def so_byte(duoi, ca=A6):
    return ca, SO + duoi, None, (), ()


def qua_mang(ca, ly_do, chi=None):
    return ca, ly_do, chi, (), ()


MONG = {
    **{f'D1_C{k}': qua_mang(A1, rf'^C{k} .*{DONG_SOM}', rf'^C{k} ') for k in range(1, 6)},
    'D1_wants_close': qua_mang(A1, rf'close=true {DONG_SOM}', 'close=true'),
    'D1_khong_wants_close': qua_mang(A1, rf'close=false {DONG_SOM}', 'close=false'),
    'D1_doc_truoc_khi_tra_loi': qua_mang(A1, rf'^C5 .*{DONG_SOM}', '^C5 '),
    'D2_doc_mot_lan': so_byte('70000$'),
    'D2_bo_qua_bo_dem': qua_mang(A1, r'Together: ' + MOT_GIAY),
    'D2_thieu_mot_byte': so_byte('9$'),
    'D2_qua_tran_khoi_cuoi': so_byte('9$'),
    'D2_bo_max_khi_biet': so_byte('101$'),
    'D2_bo_max_khi_khong_ro': so_byte('chunked 0$'),
    'D2_hong_la_0': so_byte(r'9{23}$'),
    'D2_bo_TE': so_byte('chunked 0$'),
    'D2_chi_chunked': so_byte('gzip 0$'),
    'D2_uu_tien_CL': so_byte('chunked 0$'),
    'D2_ca_hai_bo_max': so_byte('chunked 0$'),
    'D2_ca_hai_16': so_byte('chunked 0$'),
    'D2_khong_khai_van_cho': qua_mang(A2, r'^C\d "" .*' + MOT_GIAY),
    'D2_0_van_cho': qua_mang(A2, r'^C\d "Content-Length: 0.*' + MOT_GIAY),
    'D2_TE_rong': so_byte(' 0$'),
    'D2_khong_ro_1M': so_byte('chunked 0$'),
    'D2_cho_goi_1M': qua_mang(A1, r'"Transfer-Encoding: chunked\\r\\n" .*Together: (send: |close: Err)', r'"Transfer-Encoding: chunked\\r\\n" '),
    'D2_tran_64K': so_byte('70000$'),
    'D2_tran_8M': qua_mang(A1, r'"Content-Length: 16777217.*Together: (send: |close: Err)', '16777217'),
    **{f'D3_{h}': qua_mang(A2, r'(Silent|Trickle): ' + GIU_LAU + so)
       for h, so in (('200', r'2\d\d\.'), ('900', r'9\d\d\.'), ('1200', r'1\.2'), ('1500', r'1\.[56]'))},
    'D3_10s': qua_mang(A2, r'Silent: ' + QUA_LAU),
    'D3_400_hong': qua_mang(A2, r'"Content-Length: \?.*Silent: ' + GIU_LAU + r'4\d\d\.', r'"Content-Length: \?'),
    'D3_han_moi_lan': qua_mang(A2, r'Trickle: ' + QUA_LAU, 'Trickle'),
    'D3_gui_them': qua_mang(A2, r'Trickle: close: Ok\(1\)'),
    'D3_han_truoc_phan_dau': qua_mang(A2, r'(Silent|Trickle): ' + GIU_LAU + r'[67]\d\d\.'),
    'D4_doi_EOF': qua_mang(A1, r'(Together|InParts): ' + MOT_GIAY),
    'D4_EOF_khong_dung': qua_mang(A1, r'EndsEarly: ' + MOT_GIAY, 'EndsEarly'),
    'D4_khong_khai_250': qua_mang(A2, r'^C\d "" .*' + GIU_LAU + r'2\d\d\.', '"" '),
    'D4_C5_giu_300': qua_mang(A1, r'^C5 .*' + GIU_LAU + r'3\d\d\.', '^C5 '),
    'D4_drain_briefly': qua_mang(A1, r'Together: ' + GIU_LAU + r'4\d\d\.'),
    'D5_C2_truoc_C1': tra_loi(1, ['Cross-origin']),
    'D5_C3_truoc_C2': tra_loi(2, ['401 Unauthorized']),
    'D5_C4_truoc_C3': tra_loi(3, ['415 Unsupported']),
    'D5_415_dang_khac': tra_loi(4, ['Unsupported Media Type: '], ['jsonrpc']),
    'D5_thong_bao': tra_loi(5, ['"Missing"']),
    'D5_keep_alive': tra_loi(5, ['Connection: keep-alive'], ['Connection: close']),
    'D5_gzip': tra_loi(5, ['X-DKMT-Proof'], ['Accept-Encoding']),
    'D5_proof': tra_loi(5, ['Accept-Encoding'], ['X-DKMT-Proof']),
}
assert set(MONG) == set(M), set(MONG) ^ set(M)

# Đối chứng của chính công cụ: không cái nào được tính là GIET.
CONG = 'let listener = &TcpListener::bind("127.0.0.1:0").unwrap();'
TAM = CONG.replace('&TcpListener', '&if early == 0 { Err(io::Error::from(io::ErrorKind::AddrInUse)) } else { TcpListener').replace('.unwrap()', ' }.unwrap()')
DC = {
    'DC_mo_cong_hong': (r(CONG, TAM), MONG['D3_900'], 'KHONG_DO_DUOC'),
    'DC_khong_bien_dich': (g + 'fn {', MONG['D1_C1'], 'KHONG_DO_DUOC'),
    'DC_sai_ly_do': (M['D1_C3'], MONG['D1_C1'], 'KHONG_DO_DUOC'),
    'DC_may_goi_cham': (r('let end = client.read(&mut byte);', 'if how == Together { thread::sleep(Duration::from_millis(250)); } let end = client.read(&mut byte);'),
                        MONG['D2_bo_qua_bo_dem'], 'KHONG_DO_DUOC'),
    'DC_ma_dung': (g + '// giong het ban va\n', MONG['D1_C1'], 'SONG'),
}
CHAY = {**{n: (M[n], MONG[n], 'GIET') for n in M}, **{n: v for n, v in DC.items()}}
LUONG = 6
IT_NHAT = 5  # Số tổ hợp của A1 hay A2 phải đỏ vì đúng lý do; máy bận hiếm khi làm hỏng nhiều tổ hợp, mỗi cái ba lần thử.


def mot_luot(luong, ten, ma, mong):
    """Trả (kết luận, một dòng bằng chứng)."""
    cho = VIEC / f'w{luong}'
    if not cho.exists():
        shutil.copytree(NGUON, cho / 'rust', ignore=shutil.ignore_patterns('target'))
    (cho / 'rust/dkmt-hostd/src/http_server.rs').write_text(ma, encoding='utf-8')
    lenh = ['cargo', '+1.83.0', 'test', '--locked', '--offline', '--config', 'profile.dev.debug=false', 'refusal']
    try:
        p = subprocess.run(lenh, cwd=cho / 'rust/dkmt-hostd', env={**os.environ, 'CARGO_TARGET_DIR': str(cho / 't')},
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        ra, rc = p.stdout.decode('utf-8', 'replace'), p.returncode
    except subprocess.TimeoutExpired as e:
        ra, rc = (e.stdout or b'').decode('utf-8', 'replace') + '\nQUA GIO', None
    (VIEC / 'log' / f'{ten}.log').write_text(f'rc={rc}\n{ra}', encoding='utf-8')
    dat = re.findall(r'^test http_server::tests::(\w+) \.\.\. ok$', ra, re.M)
    if rc == 0 and {A1, A2, A6} <= set(dat):
        return 'SONG', 'ba ca đạt'
    khoi = dict(re.findall(r'^---- http_server::tests::(\w+) stdout ----\n(.*?)(?=^---- |^failures:$)', ra, re.M | re.S))
    if rc != 101 or not khoi:
        return 'KHONG_DO_DUOC', f'rc={rc}, không có ca nào chạy rồi đỏ'
    hong = re.search(r'.*(called `\w+::\w+\(\)` on an?|scoped thread panicked).*', '\n'.join(khoi.values()))
    if hong:
        return 'KHONG_DO_DUOC', 'dựng cảnh hỏng: ' + hong[0][:120]
    ca, ly_do, chi, co, khong = mong
    than = khoi.get(ca, '')
    dong = [d for k in khoi.values() for d in k.splitlines() if re.match(r'C\d "', d)]
    lac = [d for d in dong if chi and not re.search(chi, d)]
    khop = [d for d in than.splitlines() if re.search(ly_do, d)]
    if len(khop) < (1 if ca == A6 else IT_NHAT) or 'panicked at' not in than or not all(c in than for c in co) or any(c in than for c in khong) or lac:
        return 'KHONG_DO_DUOC', f'đỏ vì lý do khác: {sorted(khoi)} {(lac or dong or [""])[0][:120]}'
    return 'GIET', f'{ca} x{len(khop)}: {khop[0][:110]}'


def main():
    (VIEC / 'log').mkdir(parents=True)
    hong = 0
    def in_ra(ten, kq, can):
        nonlocal hong
        hong += kq[0] != can
        print(f'{"  " if kq[0] == can else "X "}{ten}: {kq[0]} | {kq[1]}', flush=True)
    in_ra('ban_va_truoc', mot_luot(0, 'ban_va_truoc', g, MONG['D1_C1']), 'SONG')
    ds = list(CHAY)
    with concurrent.futures.ThreadPoolExecutor(LUONG) as x:
        viec = [x.submit(lambda w: [(n, mot_luot(w, n, *CHAY[n][:2])) for n in ds[w::LUONG]], w) for w in range(LUONG)]
        for v in viec:
            for n, kq in v.result():
                in_ra(n, kq, CHAY[n][2])
    in_ra('ban_va_sau', mot_luot(0, 'ban_va_sau', g, MONG['D1_C1']), 'SONG')
    print(f'dot_bien: {len(M)} đột biến, {len(DC)} đối chứng, {hong} kết luận sai')
    return 1 if hong else 0


if __name__ == '__main__':
    sys.exit(main())
