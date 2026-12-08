'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const {spawn} = require('node:child_process');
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

async function serve(j) {
  const server=http.createServer(async(req,res)=>{
    const body=[];
    for await(const part of req) body.push(part);
    try {
      const answer=await j.handle(JSON.parse(Buffer.concat(body)));
      res.end(JSON.stringify(answer));
    } catch {res.writeHead(503);res.end();}
  });
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  return server;
}

const exercise=String.raw`
import os, subprocess, sys, time
sys.path.insert(0, 'ops')
import ci_provenance_test as m
from registry_journal import Client, native_results
names=['A1_xoa_co_attempt','F05_sai_doi_so_mat_dong_dem']
m.CA={k:v for k,v in m.CA.items() if k.startswith('c01_')}
m.DOT_BIEN=[r for name in names for r in m.DOT_BIEN if r[0]==name]
m.DOT_BIEN_TEST=m.DOT_BIEN_DK=m.TU_KIEM=[]
assert len(m.CA)==1 and len(m.DOT_BIEN)==2
native=m._khoi_chay_con
def interrupt(argv,env):
    if 'db_'+names[-1]+'.py' in env['CI_PROVENANCE_MA']:
        p=subprocess.Popen(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        print("CUT_AFTER_NATIVE_LAUNCH",p.pid,flush=True)
        time.sleep(60)
    return native(argv,env)
if sys.argv[2]=='kill': m._khoi_chay_con=interrupt
journal=Client(sys.argv[1],'fixture')
ca,mut,_=native_results(m,'day_du',1,journal)
assert ca[0][1:2]==(0,) and [(r[0],r[1]) for r in mut]==[(n,'GIET') for n in names],(ca,mut)
print('NATIVE_OK',len(ca),len(mut))
`;

async function exerciseProcess(server, mode) {
  const child=spawn('python',['-B','-u','-c',exercise,String(server.address().port),mode],{
    detached: process.platform!=='win32', stdio:['ignore','pipe','pipe']});
  let output='';
  child.stdout.on('data',b=>{
    output+=b;
    if (mode==='kill' && output.includes('CUT_AFTER_NATIVE_LAUNCH')) {
      process.kill(-child.pid,'SIGKILL');
    }
  });
  child.stderr.on('data',b=>{output+=b;});
  const [rc,signal]=await once(child,'exit');
  return {rc,signal,output};
}

test('native child killed after remote START resumes only F05 under a new process and issuer', {skip:process.platform==='win32', timeout:45000},async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-test-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const a=pair(), b=pair(), store=new Store(dir);
  const j1=new Journal(store,scope,1,a.privateKey,null);
  await j1.prepare();
  const server1=await serve(j1);
  let first;
  try {first=await exerciseProcess(server1,'kill');} finally {server1.close();}
  assert.equal(first.signal,'SIGKILL',JSON.stringify(first));
  const stopped=await inspect(new Store(dir),scope,1,a.publicKey);
  assert.deepEqual(stopped.rows.map(r=>r.status),['passed','passed','unfinished']);
  assert.deepEqual(stopped.rows.map(r=>r.result?.rc??null),[0,3,null]);
  const j2=new Journal(new Store(dir),scope,2,b.privateKey,a.publicKey);
  await j2.prepare();
  const server2=await serve(j2);
  let again;
  try {again=await exerciseProcess(server2,'resume');} finally {server2.close();}
  assert.equal(again.rc,0,again.output);
  assert.equal((again.output.match(/WP1634_REUSE/g)||[]).length,2,again.output);
  assert.match(again.output,/NATIVE_OK 1 2/);
  const recovered=await inspect(store,scope,2,b.publicKey);
  assert.deepEqual(recovered.rows.map(r=>r.status),['reused','reused','passed']);
  assert.deepEqual(recovered.rows.map(r=>r.result.rc),[0,3,3]);
  console.log(JSON.stringify({previous:stopped.rows.map(r=>[r.unit.name,r.status,r.result?.rc??null]),resume:recovered.rows.map(r=>[r.unit.name,r.status,r.result.rc])}));
});

test('red, skip, closed C91 without a nonce, untrusted signer, expired record, new input and duplicate delivery',async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-replay-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const store=new Store(dir), a=pair(), b=pair();
  const units=['green','red','skip','c91_ma_tran_danh_gia','expired','tamper'].map(n=>unit(n));
  const j1=new Journal(store,scope,1,a.privateKey,null);
  await j1.prepare();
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
  const j2=new Journal(store,scope,2,b.privateKey,a.publicKey);
  await j2.prepare();
  const next=[...units,changed,unit('new')];
  await submit(j2,{op:'plan',kind:'native',units:next});
  for(const u of next) {
    const replay=await submit(j2,{op:'begin',unit:u});
    assert.equal(Boolean(replay.reuse),u===units[0]);
  }
  assert.equal(await new Journal(store,scope,2,b.privateKey,b.publicKey).read(units[0]),null);
  assert.equal(await new Journal(store,sha('Windows'),2,b.privateKey,a.publicKey).read(units[0]),null);
  assert.equal(isGreen(units[3],{grade:'group_marker'}),false);
  assert.equal(isGreen(unit('self','TU_KIEM','TIN_DUNG_GIA'),withNative(unit('self'),{...positive,rc:4,grade:'TIN_DUNG_GIA'})),true);
  assert.equal(isGreen(unit('self','TU_KIEM','SONG_SOT'),withNative(unit('self'),{...positive,grade:'SONG_SOT'})),true);
});

test('Results v2 acknowledges immutable identical bytes after a lost finalize response; rejects a prefix match',async t=>{
  const before=global.fetch; t.after(()=>{global.fetch=before;});
  let data, saved=false, foreign=false;
  global.fetch=async(url,opts={})=>{
    const p=new URL(url).pathname;
    if (p==='/blob' && opts.method==='PUT') {data=opts.body; return new Response(null,{status:201});}
    if (p==='/blob') return new Response(data);
    const reply=x=>Response.json(x);
    if (p.endsWith('/CreateCacheEntry')) return reply({ok:!saved,signed_upload_url:'https://objects.example/blob'});
    if (p.endsWith('/FinalizeCacheEntryUpload')) {saved=true;throw Error('lost network response');}
    if (p.endsWith('/GetCacheEntryDownloadURL')) return reply({ok:saved,matched_key:foreign?'wrong':'exact',signed_download_url:'https://objects.example/blob'});
    throw Error('unexpected request');
  };
  const cache=new Cache('https://results-receiver.actions.githubusercontent.com','fixture');
  await cache.put('exact','one'); await cache.put('exact','one'); assert.equal(saved,true);
  foreign=true; await assert.rejects(cache.get('exact'),/matched cache key/);
  assert.throws(()=>new Cache('https://foreign.example','fixture'));
});

test('previous signer comes from exactly the selected matrix job, attempt and action step',async t=>{
  const before=global.fetch; t.after(()=>{global.fetch=before;});
  const key=pair().publicKey.export({type:'spki',format:'der'}).toString('base64');
  const env={GITHUB_RUN_ATTEMPT:'2',GITHUB_RUN_ID:'99',GITHUB_API_URL:'https://api.github.com',INPUT_TOKEN:'fixture'};
  const ctx={reusable:true,fork:false,repository:'owner/project',repository_id:'6',event:'pull_request',head:'abc',matrix:'windows-latest'};
  const run={id:99,run_attempt:1,repository:{id:6},head_repository:{id:6},event:'pull_request',head_sha:'abc',path:'.github/workflows/ci.yml'};
  const job={id:8,name:'gate-registry (windows-latest)',run_attempt:1,run_id:99,head_sha:'abc',steps:[{name:'Registry journal',conclusion:'success'}]};
  const stamp='2026-12-07T01:02:03.000Z ', step=stamp+'##[group]Run ./.github/actions/registry-journal\n';
  const next=stamp+'##[group]Run python runner.py\n', marker=stamp+'WP1634_ISSUER '+scope+' 1 '+key+'\n';
  let log=step+marker+next, jobs=[job];
  global.fetch=async url=>{const p=new URL(url).pathname;
    if(p.endsWith('/logs')) return new Response(log);
    return Response.json(p.endsWith('/jobs')?{total_count:jobs.length,jobs}:run);};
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
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-three-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const store=new Store(dir), a=pair(), b=pair(), c=pair(), u=unit('unvisited');
  const j1=new Journal(store,scope,1,a.privateKey,null); await j1.prepare();
  await submit(j1,{op:'plan',kind:'native',units:[u]});
  await submit(j1,{op:'begin',unit:u}); await submit(j1,{op:'end',unit:u,result:positive});
  const j2=new Journal(store,scope,2,b.privateKey,a.publicKey); await j2.prepare();
  // Attempt 2 stopped before publishing this plan or visiting its only unit.
  const j3=new Journal(store,scope,3,c.privateKey,b.publicKey); await j3.prepare();
  await submit(j3,{op:'plan',kind:'native',units:[u]});
  const replay=await submit(j3,{op:'begin',unit:u}); assert.equal(replay.source_attempt,1);
  // Simulate a contradictory but authentic red from the immediately preceding signer.
  await j2.event(2,u,'end',withNative(u,{...positive,grade:'failed',rc:3}),null);
  const j4=new Journal(store,scope,4,c.privateKey,b.publicKey); await j4.prepare(2);
  assert.equal(await j4.read(u),null);
});

test('all native engines grade fresh mutations using a reused baseline with unavailable stdout', {timeout:60000},async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-engines-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const a=pair(), b=pair(), store=new Store(dir);
  const script=String.raw`
import sys
sys.path.insert(0, 'ops')
import ci_provenance_test as m
from registry_journal import Client, native_results, observed_skip
m.DOT_BIEN=m.DOT_BIEN[:1]
m.DOT_BIEN_TEST=m.DOT_BIEN_TEST[:1]
m.DOT_BIEN_DK=m.DOT_BIEN_DK[:1]
prefix={row[3] for rows in [m.DOT_BIEN,m.DOT_BIEN_TEST,m.DOT_BIEN_DK,m.TU_KIEM] for row in rows}
m.CA={name:fn for name,fn in m.CA.items() if name.split('_')[0] in prefix}
first=sys.argv[2]=='first'
if first: m.DOT_BIEN=m.DOT_BIEN_TEST=m.DOT_BIEN_DK=m.TU_KIEM=[]
ca,db,controls=native_results(m,'day_du',2,Client(sys.argv[1],'fixture'))
assert all(rc==0 for _,rc,_,_,_ in ca)
if not first:
    assert [r[1] for r in db]==['GIET']*3 and [r[1] for r in controls]==['TIN_DUNG_GIA','SONG_SOT']
    for _,_,stdout,_,_ in ca:
        try: stdout.strip()
        except RuntimeError: pass
        else: raise AssertionError('reused stdout silently accepted')
assert observed_skip('BO QUA c72 symlink', 'c72_fixture') and not observed_skip('SKIP: illustrative diagnostic', 'c72_fixture')
assert observed_skip('OK (skipped=2)') and not observed_skip('printed an example: 3 skipped in old logs')
for suite,marker in [('.claude/hooks/pretooluse_guard_test.py','TONG: CA 8/8 dat · DOT BIEN 7 muc KHONG DO TREN WINDOWS — do tren ubuntu-latest'),
                     ('ops/canh_tuoi_audit_test.py','HOP_DONG_B1A: hinh 120/120 · ngu nghia 118/118 · ghim 2/2 · khoi_ma khong_co_trong_cay'),
                     ('ops/cloud_agent_creds_test.py','[BO QUA a4_qua_han_giet_ca_nhom: đồ giả là script POSIX / nhóm tiến trình POSIX]'),
                     ('ops/gate_output_doi_chieu_test.py','BO QUA chi-POSIX: mutant_one, mutant_two'),
                     ('ops/danh_gia_gate_test.py','A.c17: CHƯA ĐO ĐƯỢC (hoãn sang C.c15)')]:
    assert observed_skip(marker,suite=suite) and not observed_skip(marker,suite='other.py') and not observed_skip('example: '+marker,suite=suite)
`;
  for(const [mode,j] of [['first',new Journal(store,scope,1,a.privateKey,null)],['resume',new Journal(store,scope,2,b.privateKey,a.publicKey)]]) {
    await j.prepare();const server=await serve(j);
    const p=spawn('python',['-B','-c',script,String(server.address().port),mode],{stdio:['ignore','pipe','pipe']});
    let output='';p.stderr.on('data',v=>{output+=v;});p.stdout.on('data',v=>{output+=v;});
    let rc;try {[rc]=await once(p,'exit');}finally {server.close();}assert.equal(rc,0,output);
  }
  const result=await inspect(store,scope,2,b.publicKey);
  assert.equal(result.rows.filter(r=>r.unit.kind==='CA'&&r.status==='reused'&&r.source_attempt===1).length,5);
  assert.deepEqual(result.rows.filter(r=>r.unit.kind!=='CA').map(r=>[r.unit.kind,r.status,r.result.rc]),[
    ['DOT_BIEN','passed',3],['DOT_BIEN_TEST','passed',3],['DOT_BIEN_DK','passed',3],['TU_KIEM','passed',4],['TU_KIEM','passed',0]]);
});

test('registry --chay verdict stays in the command step; replay, expiry and remote failure have distinct evidence', {timeout:30000},async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-journal-outer-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const store=new Store(dir), a=pair(), b=pair();
  const outer=String.raw`
import sys,runpy,time,contextlib,io
sys.path.insert(0,'ops')
from registry_journal import Client
from danh_gia_gate import danh_gia
r=runpy.run_path('.claude/dev/ci_dang_ky_test.py')
journal=Client(sys.argv[1],'fixture')
mode=sys.argv[2]; calls=[]; timing={}
def one(path):
    calls.append(path)
    if path=='two.py' and mode=='first': return 3,'failure\n'
    return 0,'OK 1\n'
lines=io.StringIO()
with contextlib.redirect_stdout(lines):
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
  for(const [mode,j] of [['first',new Journal(store,scope,1,a.privateKey,null)],['again',new Journal(store,scope,2,b.privateKey,a.publicKey)]]) {
    await j.prepare();const server=await serve(j);
    const p=spawn('python',['-B','-c',outer,String(server.address().port),mode],{stdio:['ignore','pipe','pipe']});
    let out='';p.stdout.on('data',b=>{out+=b;});p.stderr.on('data',b=>{out+=b;});
    let rc;try {[rc]=await once(p,'exit');}finally {server.close();}assert.equal(rc,0,out);console.log(out.trim());
  }
  const j=new Journal(store,scope,3,a.privateKey,b.publicKey); await j.prepare();
  const u=unit('unacknowledged');await submit(j,{op:'plan',kind:'native',units:[u]});
  await submit(j,{op:'begin',unit:u});store.put=async()=>{throw Error('provider unavailable');};
  await assert.rejects(submit(j,{op:'end',unit:u,result:positive}),/provider unavailable/);
  const report=await inspect(store,scope,3,a.publicKey);assert.equal(report.rows[0].status,'unfinished');
});

test('a revised prerequisite revokes the dry-plan key before any mutant can run',async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'registry-dependency-keys-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const j=new Journal(new Store(dir),scope,1,pair().privateKey,null);
  const p=unit('mutant','DOT_BIEN','GIET'), revised={...p,key:sha('skipped-baseline'),inputs:sha('changed-baseline')};
  await j.prepare();await submit(j,{op:'plan',kind:'native',units:[p]});
  await submit(j,{op:'plan',kind:'adjustments',units:[revised]});
  await assert.rejects(submit(j,{op:'begin',unit:p}),/outside submitted inventory/);
  assert.deepEqual(await submit(j,{op:'begin',unit:revised}),{reuse:null});
});
