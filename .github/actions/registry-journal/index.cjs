'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const {execFileSync, fork} = require('node:child_process');
const {once} = require('node:events');
const {setTimeout: delay} = require('node:timers/promises');

const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const ver = sha('registry-receipt.v1/ed25519/json');
const hex = /^[a-f0-9]{64}$/;
const maxReceipt = 16384;
const maxInventory = 1024 * 1024;
const noWork = Symbol("authenticated attempt without registry execution");

async function limited(stream, limit) {
  const parts = [];
  let size = 0;
  for await (const part of stream) {
    size += part.length;
    if (size > limit) throw Error('response too large');
    parts.push(Buffer.from(part));
  }
  return Buffer.concat(parts);
}

function secureURL(url) {
  const value = new URL(url);
  if (value.protocol !== 'https:' || value.username || value.password) throw Error('invalid HTTPS endpoint');
  return value;
}

async function request(url, options = {}) {
  const res = await fetch(secureURL(url), {redirect: 'error', signal: AbortSignal.timeout(30000), ...options});
  if (!res.ok) throw Error('HTTP ' + res.status); // URLs may contain signed query parameters.
  return res;
}

// Same wire fields and authenticated Results v2 endpoint as @actions/cache. Receipt blobs
// have their own version and are never extracted as archives.
class Cache {
  constructor(url, token) {
    this.url = secureURL(url);
    if (!this.url.hostname.endsWith('.actions.githubusercontent.com')) throw Error('unexpected Results host');
    this.token = token;
  }
  async rpc(method, fields) {
    const url = new URL('/twirp/github.actions.results.api.v1.CacheService/' + method, this.url);
    const res = await request(url, {method:'POST', headers:{authorization:'Bearer ' + this.token, 'content-type':'application/json'}, body:JSON.stringify(fields)});
    return JSON.parse(await limited(res.body, 16384));
  }
  async get(key, limit = maxReceipt) {
    const r = await this.rpc('GetCacheEntryDownloadURL', {key, version:ver});
    if (!r.ok) return null;
    if ((r.matched_key ?? r.matchedKey) !== key) throw Error('unexpected matched cache key');
    const res = await request(r.signed_download_url ?? r.signedDownloadUrl);
    return (await limited(res.body, limit)).toString('utf8');
  }
  async put(key, bytes) {
    let lastError;
    for (let n = 0; n < 4; n++) {
      try {
        const r = await this.rpc('CreateCacheEntry', {key, version:ver});
        if (r.ok) {
          await request(r.signed_upload_url ?? r.signedUploadUrl, {method:'PUT', headers:{'x-ms-blob-type':'BlockBlob'}, body:bytes});
          const ack = await this.rpc('FinalizeCacheEntryUpload', {key, version:ver, size_bytes:String(Buffer.byteLength(bytes))});
          if (ack.ok && Number(ack.entry_id ?? ack.entryId) > 0) return;
        }
        if (await this.get(key, Math.max(maxReceipt, Buffer.byteLength(bytes))) === bytes) return; // lost ACK or exact concurrent delivery
        lastError = Error('no matching durable ACK');
      } catch (err) {
        lastError = err;
        try { if (await this.get(key, Math.max(maxReceipt, Buffer.byteLength(bytes))) === bytes) return; } catch { /* retry the same bytes */ }
      }
      if (n < 3) await delay(500 * 2 ** n);
    }
    throw lastError;
  }
}

async function previousIssuer(env, scope, ctx, previous = Number(env.GITHUB_RUN_ATTEMPT) - 1, allowNoWork = false) {
  if (!previous || !ctx.reusable || ctx.fork) return null;
  const api = secureURL(env.GITHUB_API_URL);
  if (api.hostname !== 'api.github.com') return null;
  const root = new URL('/repos/' + ctx.repository + '/actions/', api);
  const headers = {authorization:'Bearer ' + env.INPUT_TOKEN, accept:'application/vnd.github+json', 'user-agent':'registry-journal'};
  const json = async name => JSON.parse(await limited((await request(new URL(name, root), {headers})).body, 2**20));
  try {
    const name = 'runs/' + env.GITHUB_RUN_ID + '/attempts/' + previous;
    const run = await json(name);
    if (String(run.repository?.id) !== ctx.repository_id || String(run.head_repository?.id) !== ctx.repository_id ||
        String(run.id) !== env.GITHUB_RUN_ID || run.run_attempt !== previous || run.event !== ctx.event ||
        run.head_sha !== ctx.head || run.path !== '.github/workflows/ci.yml') return null;
    const list = await json(name + '/jobs?per_page=100');
    if (list.total_count !== list.jobs.length) return null;
    const jobs = list.jobs.filter(j => j.name === 'gate-registry (' + ctx.matrix + ')');
    if (!jobs.length) return allowNoWork ? noWork : null;
    if (jobs.length !== 1 || jobs[0].run_attempt !== previous || String(jobs[0].run_id) !== env.GITHUB_RUN_ID ||
        jobs[0].head_sha !== run.head_sha || !Array.isArray(jobs[0].steps)) return null;
    const prep = jobs[0].steps.filter(s => s.name === 'Registry journal');
    const gate = jobs[0].steps.filter(s => s.name.startsWith('test registry ('));
    if (prep.length !== 1 || prep[0].conclusion !== 'success') {
      if (allowNoWork && jobs[0].status === 'completed' && gate.length === 1 &&
          gate[0].conclusion === 'skipped' && prep.length === 1 && ['skipped','cancelled','failure'].includes(prep[0].conclusion))
        return noWork;
      return null;
    }
    const resp = await fetch(new URL('jobs/' + jobs[0].id + '/logs', root), {headers, redirect:'manual', signal:AbortSignal.timeout(20000)});
    const redirected = resp.status === 302 ? await request(resp.headers.get('location')) : resp;
    if (!redirected.ok) return null;
    const log = (await limited(redirected.body, 64 * 1024 * 1024)).toString('utf8');
    const re = new RegExp('^\\d{4}-\\d\\d-\\d\\dT[0-9:.]+Z WP1634_ISSUER ' + scope + ' ' + previous + ' ([A-Za-z0-9+/=]+)\\r?$', 'gm');
    const opening = /^\d{4}-[^ ]+ ##\[group\]Run \.\/\.github\/actions\/registry-journal\r?$/gm;
    const blocks = [...log.matchAll(opening)];
    if (blocks.length !== 1) return null;
    const step = log.slice(blocks[0].index + blocks[0][0].length);
    const next = step.search(/^\d{4}-[^ ]+ ##\[group\]Run /m);
    const matches = [...(next < 0 ? step : step.slice(0, next)).matchAll(re)];
    if (matches.length !== 1) return null;
    const key = crypto.createPublicKey({key:Buffer.from(matches[0][1], 'base64'), type:'spki', format:'der'});
    return key.asymmetricKeyType === 'ed25519' ? key : null;
  } catch { return null; } // missing/expired or ambiguous issuer cannot grant a pass
}

function nativeSidecar(r) {
  if (typeof r.native !== 'string' || r.native.length > 768 || sha(r.native) !== r.sidecar_sha256) return null;
  try {
    const d=JSON.parse(r.native), fields=['schema','phien','ten','rc','trang_thai_thuc_thi','quan_sat_ca'];
    if (Object.keys(d).join() !== fields.join() || d.schema !== 'ket_qua_ca.v1' || !/^[a-f0-9]{32}$/.test(d.phien) ||
        !/^[a-zA-Z0-9_]{1,180}$/.test(d.ten) || ![0,3,4].includes(d.rc) || d.rc !== r.rc ||
        d.trang_thai_thuc_thi !== 'hoan_tat' || d.quan_sat_ca !== (d.rc === 0 ? 'passed' : 'failed')) return null;
    // The native writer emits precisely these ASCII JSON fields, separators and order.
    const exact='{'+fields.map(k=>JSON.stringify(k)+': '+JSON.stringify(d[k])).join(', ')+'}';
    return exact===r.native ? d : null;
  } catch {return null;}
}
function safeResult(r) {
  const fields = ['rc','state','grade','skip','ms','stdout_sha256','sidecar_sha256','native'];
  return r && typeof r === 'object' && Object.keys(r).sort().join() === fields.sort().join() &&
    (r.rc === null || Number.isSafeInteger(r.rc)) && Number.isSafeInteger(r.ms) && r.ms >= 0 &&
    typeof r.skip === 'boolean' && hex.test(r.stdout_sha256) &&
    ((r.sidecar_sha256 === null && r.native === null) || Boolean(nativeSidecar(r))) &&
    ['hoan_tat','timed_out','infrastructure_error','not_run'].includes(r.state) &&
    ['passed','failed','GIET','SONG_SOT','TIN_DUNG_GIA','HONG','skipped','quarantined'].includes(r.grade);
}

function isGreen(unit, r) {
  if (!safeResult(r) || r.state !== 'hoan_tat' || r.skip || r.grade !== unit.expected) return false;
  if (unit.kind === 'suite') return r.rc === 0;
  if (!unit.variant || nativeSidecar(r)?.ten !== unit.target) return false;
  return r.grade === 'GIET' ? r.rc === 3 : r.grade === 'TIN_DUNG_GIA' ? [3,4].includes(r.rc) : r.rc === 0;
}

function validUnit(unit) {
  return unit && Object.keys(unit).sort().join() === 'expected,inputs,key,kind,name,target,variant' && hex.test(unit.key) && hex.test(unit.inputs) && (unit.variant === null || hex.test(unit.variant)) &&
    ['suite','CA','DOT_BIEN','DOT_BIEN_DK','DOT_BIEN_TEST','TU_KIEM'].includes(unit.kind) &&
    (unit.kind === 'suite' ? unit.target === null : /^[a-zA-Z0-9_]{1,180}$/.test(unit.target)) &&
    (unit.kind !== 'CA' || unit.target === unit.name) &&
    ['passed','GIET','TIN_DUNG_GIA','SONG_SOT'].includes(unit.expected) &&
    /^[a-zA-Z0-9_./-]{1,180}$/.test(unit.name);
}

class Journal {
  constructor(cache, scope, attempt, signing, previous) {
    Object.assign(this,{cache,scope,attempt,signing,previous});
    this.active = new Map();
    this.requests = new Map();
    this.timestamps = new Map();
    this.finished = new Map();
    this.planning = new Set();
    this.plans = new Map();
  }
  key(a, unit, phase) { return 'wp1634-v1-' + this.scope + '-' + a + '-' + unit.key + '-' + phase; }
  async write(key, record) {
    // A retry after a lost ACK must produce identical signed bytes for the immutable key.
    if (!this.timestamps.has(key)) this.timestamps.set(key,new Date().toISOString());
    const body=JSON.stringify({...record,at:this.timestamps.get(key)});
    const sig=crypto.sign(null,Buffer.from(body),this.signing).toString('base64');
    await this.cache.put(key,JSON.stringify({body,sig}));
  }
  event(a, unit, phase, result, inherited) {
    return this.write(this.key(a,unit,phase),{scope:this.scope,attempt:a,unit,phase,result,inherited});
  }
  async read(unit) {
    if (unit.kind === 'suite' && unit.name === 'ops/ci_provenance_test.py') return null;
    const entry = this.carry?.get(unit.key);
    return entry && JSON.stringify(entry.unit) === JSON.stringify(unit) ? entry : null;
  }
  async prepare(producerAttempt = this.attempt - 1) {
    const carry = new Map();
    if (this.previous) {
      const root='wp1634-v1-'+this.scope+'-'+producerAttempt+'-';
      const load=(key,limit)=>recordState(this.cache,root+key,this.previous,this.scope,producerAttempt,limit);
      const older=await load('carry',maxInventory);
      const plans=await Promise.all(['suite','native','adjustments'].map(k=>load(k,maxInventory)));
      const candidates=new Map();
      if (older.doc?.kind === 'carry' && Array.isArray(older.doc.inventory)) {
        for (const entry of older.doc.inventory) {
          if (entry && validUnit(entry.unit) && isGreen(entry.unit,entry.result) &&
              Number.isSafeInteger(entry.source) && entry.source>0 && entry.source<producerAttempt)
            candidates.set(entry.unit.key,{unit:entry.unit,prior:entry});
        }
      }
      const declared=new Map();
      for (const p of plans) {
        if (Array.isArray(p.doc?.inventory)) for (const u of p.doc.inventory) {
          if (validUnit(u)) {
            declared.set(u.kind+'/'+u.name,u.key);
            candidates.set(u.key,{unit:u,prior:candidates.get(u.key)?.prior});
          }
        }
      }
      const queue=[...candidates.values()];
      // Bounded network fan-out. A carry is signed and ACKed BEFORE executing any unit:
      // an unvisited carried green can never have been legitimately executed fresh.
      await Promise.all(Array.from({length:8},async()=>{
        for (let item; (item=queue.pop());) {
          const {unit,prior}=item;
          const activeKey=declared.get(unit.kind+'/'+unit.name);
          if ((activeKey && activeKey !== unit.key) || (unit.kind === 'suite' && unit.name === 'ops/ci_provenance_test.py')) continue;
          const end=await load(unit.key+'-end');
          if (end.doc?.phase==='end' && JSON.stringify(end.doc.unit)===JSON.stringify(unit) && isGreen(unit,end.doc.result)) {
            carry.set(unit.key,{unit,result:end.doc.result,source:end.doc.inherited || producerAttempt});
          } else if (end.absent && prior && JSON.stringify(prior.unit)===JSON.stringify(unit)) {
            const start=await load(unit.key+'-start');
            if (start.absent) carry.set(unit.key,prior);
          }
        }
      }));
    }
    await this.manifest('carry',[...carry.values()].sort((x,y)=>x.unit.key.localeCompare(y.unit.key)));
    this.carry=carry;
  }
  manifest(kind, inventory) {
    const key='wp1634-v1-' + this.scope + '-' + this.attempt + '-' + kind;
    return this.write(key,{scope:this.scope,attempt:this.attempt,kind,inventory});
  }
  handle(data) {
    const id = data.request_id;
    if (!/^[a-f0-9]{32}$/.test(id)) throw Error('invalid request id');
    const digest = sha(JSON.stringify(data));
    const request = this.requests.get(id) || {digest};
    if (request.digest !== digest) throw Error('request collision');
    if (!request.promise) {
      request.promise=this.process(data).catch(error=>{request.promise=null; throw error;});
      this.requests.set(id,request);
    }
    return request.promise;
  }
  async process({op,unit,result,kind,units}) {
    if (!this.carry) throw Error('remote carry not confirmed');
    if (op === 'plan') {
      if (!['native','suite','adjustments'].includes(kind) || this.planning.has(kind) || !Array.isArray(units) ||
          !units.length || units.length>2048 || !units.every(u=>validUnit(u) && (u.kind === 'suite') === (kind === 'suite')) ||
          new Set(units.map(u=>u.key)).size !== units.length) throw Error('invalid plan');
      if (kind === 'adjustments') {
        const catalog=this.plans.get('native');
        const names=new Set(catalog && [...catalog.values()].map(v=>{const u=JSON.parse(v);return u.kind+'/'+u.name;}));
        if (units.some(u=>u.kind==='CA' || !names.has(u.kind+'/'+u.name))) throw Error('unknown mutation dependency');
      }
      this.planning.add(kind);
      try { await this.manifest(kind, units); }
      catch (error) { this.planning.delete(kind); throw error; }
      if (kind === 'adjustments') {
        const superseded=new Set(units.map(u=>u.kind+'/'+u.name));
        for (const [key,raw] of this.plans.get('native')) {
          const u=JSON.parse(raw);
          if (superseded.has(u.kind+'/'+u.name)) this.plans.get('native').delete(key);
        }
      }
      this.plans.set(kind, new Map(units.map(u=>[u.key,JSON.stringify(u)])));
      return {acked:true};
    }
    if (!validUnit(unit) || (this.plans.get('adjustments')?.get(unit.key) ??
        this.plans.get(unit.kind === 'suite' ? 'suite' : 'native')?.get(unit.key)) !== JSON.stringify(unit))
      throw Error('unit outside submitted inventory');
    if (op === 'begin') {
      if (this.active.has(unit.key) || this.finished.has(unit.key)) throw Error('unit has already been dispatched');
      this.active.set(unit.key,null);
      try {
        const prior = await this.read(unit);
        if (prior) {
          await this.event(this.attempt,unit,'end',prior.result,prior.source);
          this.finished.set(unit.key,true);
          this.active.delete(unit.key);
          return {reuse:prior.result,source_attempt:prior.source};
        }
        await this.event(this.attempt,unit,'start',null,null);
        this.active.set(unit.key,JSON.stringify(unit));
        return {reuse:null};
      } catch (error) { this.active.delete(unit.key); throw error; }
    }
    // Auxiliary evidence can be discarded only for a declared non-green with both fields present.
    if (op === 'end' && result && typeof result==='object' && result.grade!==unit.expected &&
        Object.hasOwn(result,'native') && Object.hasOwn(result,'sidecar_sha256') &&
        (result.native!==null || result.sidecar_sha256!==null) && !safeResult(result)) {
      result={...result,native:null,sidecar_sha256:null};
    }
    if (op !== 'end' || this.active.get(unit.key) !== JSON.stringify(unit) || !safeResult(result)) throw Error('invalid terminal event');
    await this.event(this.attempt,unit,'end',result,null);
    this.finished.set(unit.key,true);
    this.active.delete(unit.key);
    return {acked:true};
  }
}

async function recordState(cache, key, publicKey, scope, attempt, limit = maxReceipt) {
  try {
    const raw = await cache.get(key,limit);
    if (raw === null) return {absent:true};
    const {body,sig} = JSON.parse(raw);
    if (!crypto.verify(null, Buffer.from(body), publicKey, Buffer.from(sig,'base64'))) return {};
    const doc=JSON.parse(body);
    return doc.scope === scope && doc.attempt === attempt ? {doc} : {};
  } catch { return {}; }
}
async function signedRecord(...args) { return (await recordState(...args)).doc ?? null; }

// An independent reader can run inside an authorized recovery job with a Results token.
// Absent receipts are unknown. A successful, ungraded marker cannot supply a native rc.
async function inspect(cache, scope, attempt, issuer) {
  const root='wp1634-v1-'+scope+'-'+attempt+'-';
  const manifests={}, rows=[];
  for (const kind of ['identity','suite','native','adjustments','carry']) {
    const doc=await signedRecord(cache,root+kind,issuer,scope,attempt,maxInventory);
    manifests[kind]=doc?.kind === kind ? doc.inventory : null;
  }
  const declared=new Map(), replaced=new Map(), carried=new Map();
  for (const entry of (manifests.carry||[])) {
    if (entry && validUnit(entry.unit) && isGreen(entry.unit,entry.result) &&
        Number.isSafeInteger(entry.source) && entry.source>0 && entry.source<attempt) {
      carried.set(entry.unit.key,entry);
    }
  }
  for (const u of [...(manifests.suite || []), ...(manifests.native || []), ...(manifests.adjustments || [])]) {
    if (!validUnit(u)) throw Error('invalid unit in signed inventory');
    const name=u.kind+'/'+u.name;
    const old=declared.get(name);
    if (old && old.key!==u.key) replaced.set(old.key,old);
    declared.set(name,u);
  }
  for (const {unit} of carried.values()) {
    const name=unit.kind+'/'+unit.name, current=declared.get(name);
    if (!current) declared.set(name,unit);
    else if (current.key!==unit.key) replaced.set(unit.key,unit);
  }
  for (const u of declared.values()) {
    const endState=await recordState(cache,root+u.key+'-end',issuer,scope,attempt);
    const startState=await recordState(cache,root+u.key+'-start',issuer,scope,attempt);
    const end=endState.doc,start=startState.doc;
    const entry=carried.get(u.key);
    if (entry && JSON.stringify(entry.unit)===JSON.stringify(u) && endState.absent && startState.absent) {
      rows.push({unit:u,status:'carried',result:null,start:null,end:null,source_attempt:entry.source});
      continue;
    }
    const same = (r,phase) => r?.phase === phase && JSON.stringify(r.unit) === JSON.stringify(u);
    const result=same(end,'end') && safeResult(end.result) ? end.result : null;
    const status=result ? (isGreen(u,result) ? (end.inherited ? 'reused' : 'passed') :
      result.skip ? 'skipped' : result.state !== 'hoan_tat' ? result.state : result.grade === 'quarantined' ? 'quarantined' : 'failed') : same(start,'start') ? 'unfinished' : 'unknown';
    rows.push({unit:u, status, result, start:same(start,'start')?start.at:null, end:result?end.at:null,
      source_attempt:result?end.inherited:null});
  }
  for (const u of replaced.values()) rows.push({unit:u,status:'superseded',result:null,start:null,end:null,source_attempt:null});
  return {scope,attempt,manifests:{identity:manifests.identity,suite:manifests.suite?.length??null,native:manifests.native?.length??null,adjustments:manifests.adjustments?.length??null,carry:manifests.carry?.length??null},rows};
}

async function serve() {
  const e=process.env;
  const ctx=JSON.parse(execFileSync('python',['-B','ops/registry_journal.py','identity'],{encoding:'utf8'}));
  ctx.node = process.version;
  const scope=sha(JSON.stringify(ctx)), attempt=Number(e.GITHUB_RUN_ATTEMPT);
  const pair=crypto.generateKeyPairSync('ed25519');
  let producer=attempt-1, previous=null;
  while (producer>0) {
    previous=await previousIssuer(e,scope,ctx,producer,true);
    if (previous !== noWork) break;
    previous=null; producer--;
  }
  const journal=new Journal(new Cache(e.ACTIONS_RESULTS_URL,e.ACTIONS_RUNTIME_TOKEN),scope,attempt,pair.privateKey,previous);
  await journal.manifest('identity', ctx);
  await journal.prepare(producer);
  const secret=crypto.randomBytes(32).toString('hex');
  const server=http.createServer(async (req,res) => {
    try {
      if (req.method !== 'POST' || req.url !== '/' || req.headers.authorization !== 'Bearer '+secret) throw Error('forbidden');
      const data=JSON.parse(await limited(req,maxInventory));
      const response=await journal.handle(data);
      res.writeHead(200,{'content-type':'application/json'}); res.end(JSON.stringify(response));
    } catch { res.writeHead(503); res.end('journal unavailable'); }
  });
  server.listen(0,'127.0.0.1'); await once(server,'listening');
  process.send({port:server.address().port,secret,scope,attempt,publicKey:pair.publicKey.export({type:'spki',format:'der'}).toString('base64')});
  process.disconnect();
}

async function main() {
  if (process.argv[2] === '--serve') return serve();
  if (process.argv[2] === '--inspect') {
    const [scope,num,matrix]=process.argv.slice(3), attempt=Number(num), env=process.env;
    if (!hex.test(scope) || !Number.isSafeInteger(attempt) || attempt < 1 || attempt >= Number(env.GITHUB_RUN_ATTEMPT))
      throw Error('expected scope and earlier attempt');
    const ctx=JSON.parse(execFileSync('python',['-B','ops/registry_journal.py','identity'],{encoding:'utf8'}));
    if (matrix && !['ubuntu-latest','windows-latest'].includes(matrix)) throw Error('invalid target OS');
    ctx.matrix=matrix || ctx.matrix;
    ctx.reusable=true; // inspection only; never grants execution credit
    const pub=await previousIssuer(env,scope,ctx,attempt);
    if (!pub) throw Error('producer identity unavailable');
    console.log(JSON.stringify(await inspect(new Cache(env.ACTIONS_RESULTS_URL,env.ACTIONS_RUNTIME_TOKEN),scope,attempt,pub)));
    return;
  }
  const child=fork(__filename,['--serve'],{detached:true,stdio:['ignore','ignore','ignore','ipc']});
  const info=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{child.kill(); reject(Error('journal startup timed out'));},600000);
    child.once('message',m=>{clearTimeout(timer);resolve(m);});
    child.once('exit',()=>{clearTimeout(timer);reject(Error('journal startup failed'));});
    child.once('error',reject);
  });
  child.unref();
  console.log('::add-mask::'+info.secret);
  console.log('WP1634_ISSUER '+info.scope+' '+info.attempt+' '+info.publicKey);
  fs.appendFileSync(process.env.GITHUB_OUTPUT,'endpoint='+info.port+'\nsession='+info.secret+'\n');
}
if (require.main === module) main().catch(() => {console.error('Registry journal startup failed'); process.exitCode=1;});
module.exports={Cache, Journal, previousIssuer, isGreen, safeResult, inspect, ver};
