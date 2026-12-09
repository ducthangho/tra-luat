'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const execFile = require('node:util').promisify(require('node:child_process').execFile);
const {once} = require('node:events');
const {Cache, Journal, inspect, isGreen, previousIssuer} = require('./index.cjs');

const sha = v => crypto.createHash('sha256').update(v).digest('hex');
const scope = sha('test-run-linux-and-a-specific-tested-tree');
const pair = () => crypto.generateKeyPairSync('ed25519');
const fresh = () => crypto.randomBytes(16).toString('hex');
const unit = (name, kind='CA', expected='passed') => ({expected,inputs:sha(name),key:sha(kind+name),kind,name,target:name,variant:sha(name+'variant')});
const positive = {rc:0,state:'hoan_tat',grade:'passed',skip:false,ms:31,stdout_sha256:sha('stdout'),sidecar_sha256:sha('verified-native-sidecar'),native:null};
function withNative(u,r) {
  if (r.sidecar_sha256 === null) return {...r,native:null};
  const fields={schema:'ket_qua_ca.v1',phien:'1'.repeat(32),ten:u.target,rc:r.rc,trang_thai_thuc_thi:'hoan_tat',quan_sat_ca:r.rc===0?'passed':'failed'};
  const native='{'+Object.entries(fields).map(([k,v])=>JSON.stringify(k)+': '+JSON.stringify(v)).join(', ')+'}';
  return {...r,sidecar_sha256:sha(native),native};
}
const submit = (j, fields) => j.handle({...fields,...(fields.result ? {result:withNative(fields.unit,fields.result)} : {}),request_id:fresh()});

class Store {
  constructor(dir) { this.dir=dir; }
  async get(key) {
    try { return fs.readFileSync(path.join(this.dir,key),'utf8'); }
    catch (e) { if(e.code==='ENOENT') return null; throw e; }
  }
  async put(key,bytes) {
    const f=path.join(this.dir,key);
    try { fs.writeFileSync(f,bytes,{flag:'wx'}); }
    catch(e) { if(e.code!=='EEXIST' || await this.get(key)!==bytes) throw e; }
  }
}

function fixture(t) {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const store=new Store(dir), keys=[null,pair(),pair(),pair(),pair()];
  async function attempt(n, previous=n-1) {
    const j=new Journal(new Store(dir),scope,n,keys[n].privateKey,keys[previous]?.publicKey);
    await j.prepare(previous);
    return j;
  }
  return {dir,store,keys,attempt,report:n=>inspect(store,scope,n,keys[n].publicKey)};
}

async function serving(j,run) {
  const server=http.createServer(async(req,res)=>{
    try {
      const answer=await j.handle(await require('node:stream/consumers').json(req));
      res.end(JSON.stringify(answer));
    } catch {res.writeHead(503);res.end();}
  });
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  try { return await run(server.address().port); } finally { server.close(); }
}
const runScript=(journal,script,...args)=>serving(journal,port=>execFile('python',['-B','-X','utf8','-c',script,String(port),...args],{maxBuffer:4*1024*1024}));

const registrySetup=String.raw`import sys
sys.path.insert(0, 'ops')
from registry_journal import Client, native_results, observed_skip
journal=Client(sys.argv[1], 'fixture')
`;
const exercise=registrySetup+String.raw`
import os, subprocess, time
import ci_provenance_test as m
names=['A1_xoa_co_attempt','F05_sai_doi_so_mat_dong_dem']
m.CA={k:v for k,v in m.CA.items() if k.startswith('c01_')}
m.DOT_BIEN=[r for name in names for r in m.DOT_BIEN if r[0]==name]
m.DOT_BIEN_TEST=m.DOT_BIEN_DK=m.TU_KIEM=[]
assert len(m.CA)==1 and len(m.DOT_BIEN)==2
native=m._khoi_chay_con
def interrupt(argv,env):
    if 'db_'+names[-1]+'.py' in env['CI_PROVENANCE_MA']:
        p=subprocess.Popen(argv,env=env)
        print("CUT_AFTER_NATIVE_LAUNCH",p.pid,flush=True)
        time.sleep(60)
    return native(argv,env)
if sys.argv[2]=='kill': m._khoi_chay_con=interrupt
ca,mut,_=native_results(m,'day_du',1,journal)
assert ca[0][1:2]==(0,) and [(r[0],r[1]) for r in mut]==[(n,'GIET') for n in names],(ca,mut)
print('NATIVE_OK',len(ca),len(mut))
`;

test('native child killed after remote START resumes only F05 under a new process and issuer', {skip:process.platform==='win32', timeout:45000},async t=>{
  const {attempt,report}=fixture(t);
  await serving(await attempt(1),async port=>{
    const child=require('node:child_process').spawn('python',['-B','-u','-c',exercise,String(port),'kill'],{detached:true});
    const marker='CUT_AFTER_NATIVE_LAUNCH';
    let tail='', diagnostic='';
    child.stderr.setEncoding('utf8').on('data',chunk=>{ diagnostic=(diagnostic+chunk).slice(-4096); });
    child.stdout.setEncoding('utf8').on('data',chunk=>{
      if (tail===null) return;
      const text=tail+chunk;
      tail=text.includes(marker) ? null : text.slice(1-marker.length);
      if (tail===null) process.kill(-child.pid,'SIGKILL');
    });
    const status=await once(child,'close');
    assert.deepEqual([tail===null,...status],[true,null,'SIGKILL'],diagnostic);
  });
  const stopped=await report(1);
  const outcomes=report=>report.rows.map(row=>[row.status,row.result?.rc??null]);
  assert.deepEqual(outcomes(stopped),[['passed',0],['passed',3],['unfinished',null]]);
  const {stdout}=await runScript(await attempt(2),exercise,'resume');
  assert.equal((stdout.match(/WP1634_REUSE/g)||[]).length,2,stdout);
  assert.match(stdout,/NATIVE_OK 1 2/);
  const recovered=await report(2);
  assert.deepEqual(outcomes(recovered),[['reused',0],['reused',3],['passed',3]]);
  console.log(JSON.stringify({previous:stopped.rows.map(r=>[r.unit.name,r.status,r.result?.rc??null]),resume:recovered.rows.map(r=>[r.unit.name,r.status,r.result.rc])}));
});

test('red, skip, closed C91 without a nonce, untrusted signer, expired record, new input and duplicate delivery',async t=>{
  const {dir,store,keys,attempt}=fixture(t);
  const units=['green','red','skip','c91_ma_tran_danh_gia','expired','tamper'].map(n=>unit(n));
  const j1=await attempt(1);
  await submit(j1,{op:'plan',kind:'native',units});
  const outcomes=[positive,{...positive,grade:'failed',rc:3},{...positive,skip:true},
    {...positive,sidecar_sha256:null},positive,positive];
  for(let i=0;i<units.length;i++) {
    await submit(j1,{op:'begin',unit:units[i]});
    const e={op:'end',unit:units[i],result:withNative(units[i],outcomes[i]),request_id:fresh()};
    const ack=await Promise.all([j1.handle(e),j1.handle(e)]);
    assert.deepEqual(ack,[{acked:true},{acked:true}]);
    assert.throws(()=>j1.handle({...e,result:{...positive,ms:9}}),/collision/);
  }
  fs.unlinkSync(path.join(dir,j1.key(1,units[4],'end')));
  const f=path.join(dir,j1.key(1,units[5],'end'));
  fs.writeFileSync(f,fs.readFileSync(f,'utf8').replace('hoan_tat','hoan_txx'));
  const changed={...units[0],key:sha('changed input')};
  const j2=await attempt(2);
  const next=[...units,changed,unit('new')];
  await submit(j2,{op:'plan',kind:'native',units:next});
  for(const u of next) {
    const replay=await submit(j2,{op:'begin',unit:u});
    assert.equal(Boolean(replay.reuse),u===units[0]);
  }
  assert.equal(await new Journal(store,scope,2,keys[2].privateKey,keys[2].publicKey).read(units[0]),null);
  assert.equal(await new Journal(store,sha('Windows'),2,keys[2].privateKey,keys[1].publicKey).read(units[0]),null);
  assert.equal(isGreen(units[3],{grade:'group_marker'}),false);
  assert.equal(isGreen(unit('self','TU_KIEM','TIN_DUNG_GIA'),withNative(unit('self'),{...positive,rc:4,grade:'TIN_DUNG_GIA'})),true);
  assert.equal(isGreen(unit('self','TU_KIEM','SONG_SOT'),withNative(unit('self'),{...positive,grade:'SONG_SOT'})),true);
});

test('Results v2 acknowledges immutable identical bytes after a lost finalize response; rejects a prefix match',async t=>{
  let data, saved=false, foreign=false;
  t.mock.method(global,'fetch',async(url,opts={})=>{
    const p=new URL(url).pathname;
    if (p==='/blob' && opts.method==='PUT') {data=opts.body; return new Response(null,{status:201});}
    if (p==='/blob') return new Response(data);
    if (p.endsWith('/CreateCacheEntry')) return Response.json({ok:!saved,signed_upload_url:'https://objects.example/blob'});
    if (p.endsWith('/FinalizeCacheEntryUpload')) {saved=true;throw Error('lost network response');}
    if (p.endsWith('/GetCacheEntryDownloadURL')) return Response.json({ok:saved,matched_key:foreign?'wrong':'exact',signed_download_url:'https://objects.example/blob'});
    throw Error('unexpected request');
  });
  const cache=new Cache('https://results-receiver.actions.githubusercontent.com','fixture');
  await cache.put('exact','one'); await cache.put('exact','one'); assert.equal(saved,true);
  foreign=true; await assert.rejects(cache.get('exact'),/matched cache key/);
  assert.throws(()=>new Cache('https://foreign.example','fixture'));
});

test('previous signer comes from exactly the selected matrix job, attempt and action step',async t=>{
  const key=pair().publicKey.export({type:'spki',format:'der'}).toString('base64');
  const env={GITHUB_RUN_ATTEMPT:'2',GITHUB_RUN_ID:'99',GITHUB_API_URL:'https://api.github.com',INPUT_TOKEN:'fixture'};
  const ctx={reusable:true,fork:false,repository:'owner/project',repository_id:'6',event:'pull_request',head:'abc',matrix:'windows-latest'};
  const run={id:99,run_attempt:1,repository:{id:6},head_repository:{id:6},event:'pull_request',head_sha:'abc',path:'.github/workflows/ci.yml'};
  const job={id:8,name:'gate-registry (windows-latest)',run_attempt:1,run_id:99,head_sha:'abc',steps:[{name:'Registry journal',conclusion:'success'}]};
  const stamp='2026-12-07T01:02:03.000Z ', step=stamp+'##[group]Run ./.github/actions/registry-journal\n';
  const next=stamp+'##[group]Run python runner.py\n', marker=stamp+'WP1634_ISSUER '+scope+' 1 '+key+'\n';
  let log=step+marker+next, jobs=[job];
  t.mock.method(global,'fetch',async url=>{const p=new URL(url).pathname;
    if(p.endsWith('/logs')) return new Response(log);
    return Response.json(p.endsWith('/jobs')?{total_count:jobs.length,jobs}:run);});
  assert.equal((await previousIssuer(env,scope,ctx)).asymmetricKeyType,'ed25519');
  log=step+next+marker; assert.equal(await previousIssuer(env,scope,ctx),null);
  log=step+marker+marker; assert.equal(await previousIssuer(env,scope,ctx),null);
  log=step+marker; jobs=[{...job,name:'gate-registry (ubuntu-latest)'}]; assert.equal(await previousIssuer(env,scope,ctx),null);
  assert.equal(await previousIssuer(env,scope,{...ctx,fork:true}),null);
  jobs=[{...job,status:'completed',steps:[{name:'Registry journal',conclusion:'skipped'},{name:'test registry (registry)',conclusion:'skipped'}]}];
  assert.equal(typeof await previousIssuer(env,scope,ctx,1,true),'symbol');
  jobs=[{...job,status:'completed',steps:[{name:'test registry (registry)',conclusion:'success'}]}];
  assert.equal(await previousIssuer(env,scope,ctx,1,true),null);
});

test('a third attempt retains an unvisited green from attempt one and a newer red blocks it',async t=>{
  const {attempt}=fixture(t), u=unit('unvisited');
  const j1=await attempt(1);
  await submit(j1,{op:'plan',kind:'native',units:[u]});
  await submit(j1,{op:'begin',unit:u}); await submit(j1,{op:'end',unit:u,result:positive});
  const j2=await attempt(2);
  // Attempt 2 stopped before publishing this plan or visiting its only unit.
  const j3=await attempt(3);
  await submit(j3,{op:'plan',kind:'native',units:[u]});
  const replay=await submit(j3,{op:'begin',unit:u}); assert.equal(replay.source_attempt,1);
  // Simulate a contradictory but authentic red from the immediately preceding signer.
  await j2.event(2,u,'end',withNative(u,{...positive,grade:'failed',rc:3}),null);
  const j4=await attempt(4,2);
  assert.equal(await j4.read(u),null);
});

test('all native engines grade fresh mutations using a reused baseline with unavailable stdout', {timeout:60000},async t=>{
  const {attempt,report}=fixture(t);
  const script=registrySetup+String.raw`
import ci_provenance_test as m
from unittest import TestCase
m.DOT_BIEN=m.DOT_BIEN[:1]
m.DOT_BIEN_TEST=m.DOT_BIEN_TEST[:1]
m.DOT_BIEN_DK=m.DOT_BIEN_DK[:1]
prefix={row[3] for rows in [m.DOT_BIEN,m.DOT_BIEN_TEST,m.DOT_BIEN_DK,m.TU_KIEM] for row in rows}
m.CA={name:fn for name,fn in m.CA.items() if name.split('_')[0] in prefix}
first=sys.argv[2]=='first'
if first: m.DOT_BIEN=m.DOT_BIEN_TEST=m.DOT_BIEN_DK=m.TU_KIEM=[]
ca,db,controls=native_results(m,'day_du',2,journal)
assert all(rc==0 for _,rc,_,_,_ in ca)
if not first:
    assert [r[1] for r in db]==['GIET']*3 and [r[1] for r in controls]==['TIN_DUNG_GIA','SONG_SOT']
    for _,_,stdout,_,_ in ca:
        with TestCase().assertRaises(RuntimeError): stdout.strip()
assert observed_skip('BO QUA c72 symlink', 'c72_fixture') and not observed_skip('SKIP: illustrative diagnostic', 'c72_fixture')
assert observed_skip('OK (skipped=2)') and not observed_skip('printed an example: 3 skipped in old logs')
for suite,marker in [('.claude/hooks/pretooluse_guard_test.py','TONG: CA 8/8 dat · DOT BIEN 7 muc KHONG DO TREN WINDOWS — do tren ubuntu-latest'),
                     ('ops/danh_gia_gate_test.py','A.c17: CHƯA ĐO ĐƯỢC (hoãn sang C.c15)')]:
    assert observed_skip(marker,suite=suite) and not observed_skip(marker,suite='other.py') and not observed_skip('example: '+marker,suite=suite)
`;
  await runScript(await attempt(1),script,'first');
  await runScript(await attempt(2),script,'resume');
  const result=await report(2);
  assert.equal(result.rows.length,10);
  assert.equal(result.rows.filter(r=>r.unit.kind==='CA'&&r.status==='reused'&&r.source_attempt===1).length,5);
  assert.deepEqual(result.rows.filter(r=>r.unit.kind!=='CA').map(r=>[r.unit.kind,r.status,r.result.rc]),[
    ['DOT_BIEN','passed',3],['DOT_BIEN_TEST','passed',3],['DOT_BIEN_DK','passed',3],['TU_KIEM','passed',4],['TU_KIEM','passed',0]]);
});

test('registry --chay verdict stays in the command step; replay, expiry and remote failure have distinct evidence', {timeout:30000},async t=>{
  const {attempt,report}=fixture(t);
  const outer=registrySetup+String.raw`
import runpy,time,contextlib,io
from danh_gia_gate import danh_gia
r=runpy.run_path('.claude/dev/ci_dang_ky_test.py')
mode=sys.argv[2]; calls=[]; timing={}
def one(path):
    calls.append(path)
    return (3,'failure\n') if path=='two.py' and mode=='first' else (0,'OK 1\n')
with contextlib.redirect_stdout(io.StringIO()) as lines:
    red=r['chay_moi'](moi={'one.py':r'OK (\d+)','two.py':r'OK (\d+)'},cach_ly={},chay_mot=one,so_worker=2,journal=journal,bao_cao=timing)
    print('TỔNG:', 'ĐỎ' if red else 'ĐẠT')
out=lines.getvalue().splitlines()
assert not r['loi_json_thoi_gian'](timing,{'one.py':None,'two.py':None})
if mode!='first':
    inherited,fresh=timing['bo']
    assert inherited['ke_thua_attempt']==1 and inherited['giay'] is None and fresh['giay']>=0
    assert any('KẾ THỪA attempt 1' in line for line in out)
    inherited['giay']=0
    assert r['loi_json_thoi_gian'](timing,{'one.py':None,'two.py':None})
step={'lenh':['python .claude/dev/ci_dang_ky_test.py --chay'],'ra':out}
status=danh_gia('gate-registry (ubuntu-latest)',[step])[0]
assert (sorted(calls),red,status)==((['one.py','two.py'],1,'not_measured') if mode=='first' else (['two.py'],0,'passed')),(out,calls,red,status)
assert danh_gia('gate-registry (ubuntu-latest)',[dict(step,ra=[]),{'lenh':['helper'],'ra':out}])[0]=='not_measured'
print('OUTER',mode,calls,red,status)
`;
  for (const [n,mode] of [[1,'first'],[2,'again']]) console.log((await runScript(await attempt(n),outer,mode)).stdout.trim());
  const j=await attempt(3);
  const u=unit('unacknowledged');await submit(j,{op:'plan',kind:'native',units:[u]});
  await submit(j,{op:'begin',unit:u});j.cache.put=async()=>{throw Error('provider unavailable');};
  await assert.rejects(submit(j,{op:'end',unit:u,result:positive}),/provider unavailable/);
  assert.deepEqual((await report(3)).rows.filter(r=>r.unit.key===u.key).map(r=>[r.status,r.result]),[['unfinished',null]]);
});

test('registry retries suite-specific Windows skips and reuses complete signed receipts',{timeout:120000},async t=>{
  const canh='ops/canh_tuoi_audit_test.py', cloud='ops/cloud_agent_creds_test.py', gate='ops/gate_output_doi_chieu_test.py';
  const pins='HOP_DONG_B1A: hinh 120/120 · ngu nghia 118/118 · ghim ';
  const markers=[[canh,pins+'2/2 · khoi_ma khong_co_trong_cay'],[gate,'BO QUA chi-POSIX: mutant_one, mutant_two']];
  for (const id of ['a4_qua_han_giet_ca_nhom','a9_loi_gui_tin_hieu_khong_bao_da_dung','a11_subreaper_va_esrch','b2_sha512_lech_khong_ghi',
                    'b34_dung_ban_khong_tai_lech_hoac_hong_thi_thay','b10_version_treo_giet_ca_nhom','b7_khong_goi_agy_install','h2_khoi_song_sot_set_e',
                    'h4_cong_cu_ban_ke_thu_lai_apt_mot_lan','p3c1_nap_ghi_xoa_dau','p3s2_stop_chay_that'])
    markers.push([cloud,'[BO QUA '+id+': đồ giả là script POSIX / nhóm tiến trình POSIX]']);
  const complete=[[canh,pins+'3/3'],[cloud,'CA: 66/66 dat'],[gate,'WAVE C: ID 14 · CA 14/14 · DOT BIEN 15/15'],
                  [cloud,'[BO QUA a11_missing_reason: ]'],[gate,'BO QUA chi-POSIX: '],[cloud,'']];
  for (const [suite,line] of new Map(markers)) complete.push([suite,'example: '+line],[suite===gate?cloud:gate,line]);
  const script=registrySetup+String.raw`
import json, runpy
r=runpy.run_path('.claude/dev/ci_dang_ky_test.py')
suite,line,partial,attempt=json.loads(sys.argv[2])
assert observed_skip(line,suite=suite)==partial, (suite,line)
calls=[]
def measure(path):
    calls.append(path)
    totals={'ops/canh_tuoi_audit_test.py': (514,352,5), 'ops/gate_output_doi_chieu_test.py': (82,247,2)}
    cases,mutants,checks=totals.get(path, (55,108,9) if partial else (66,144,9))
    return 0,f'{line}\nCA: {cases}/{cases} dat\nDOT BIEN: {mutants}/{mutants} bi giet dung ly do\nTU KIEM PHAN HANG: DAT ({checks} dot bien)\nTONG: DAT\n'
red=r['chay_moi'](moi={suite:r['MOI'][suite]},cach_ly={},chay_mot=measure,journal=journal)
assert red==0 and calls==([suite] if attempt==1 or partial else []), (suite,line,attempt,red,calls)
`;
  for (const [suite,line,partial=false] of [...markers.map(([s,m])=>[s,m,true]),...complete]) {
    const {attempt,report}=fixture(t);
    for (const n of [1,2]) {
      await runScript(await attempt(n),script,JSON.stringify([suite,line,partial,n]));
      const rows=(await report(n)).rows.map(r=>[r.unit.name,r.status,r.result.state,r.result.rc,r.result.grade,r.result.skip,r.source_attempt]);
      const status=partial ? 'skipped' : n===2 ? 'reused' : 'passed';
      assert.deepEqual(rows,[[suite,status,'hoan_tat',0,'passed',partial,n===2 && !partial ? 1 : null]],line);
    }
  }
});

test('a revised prerequisite revokes the dry-plan key before any mutant can run',async t=>{
  const j=await fixture(t).attempt(1);
  const p=unit('mutant','DOT_BIEN','GIET'), revised={...p,key:sha('skipped-baseline'),inputs:sha('changed-baseline')};
  await submit(j,{op:'plan',kind:'native',units:[p]});
  await submit(j,{op:'plan',kind:'adjustments',units:[revised]});
  await assert.rejects(submit(j,{op:'begin',unit:p}),/outside submitted inventory/);
  assert.deepEqual(await submit(j,{op:'begin',unit:revised}),{reuse:null});
});
