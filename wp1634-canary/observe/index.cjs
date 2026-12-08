'use strict';
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {previousIssuer, Cache, inspect} = require('../../.github/actions/registry-journal/index.cjs');
const priorAttempt = 1;

function markerScope(log) {
  const groups = [...log.matchAll(/^\d{4}-[^ ]+ ##\[group\]Run \.\/\.github\/actions\/registry-journal\r?$/gm)];
  if (groups.length !== 1) return null;
  const step = log.slice(groups[0].index + groups[0][0].length).split(/^\d{4}-[^ ]+ ##\[group\]Run /m)[0];
  const matches = [...step.matchAll(/^\d{4}-[^ ]+ WP1634_ISSUER ([a-f0-9]{64}) 1 [A-Za-z0-9+/=]+\r?$/gm)];
  return matches.length === 1 ? matches[0][1] : null;
}

// Diagnostic only. Re-run the product's provenance verifier before reporting a different scope.
async function diagnoseDrift(ctx, env, current) {
  const base = new URL(env.GITHUB_API_URL);
  if (base.origin !== 'https://api.github.com') return;
  const root = new URL('/repos/' + ctx.repository + '/actions/', base);
  const headers = {authorization:'Bearer ' + env.INPUT_TOKEN, accept:'application/vnd.github+json'};
  const read = (url, h={}) => fetch(url, {headers:h, redirect:'manual', signal:AbortSignal.timeout(20000)});
  const response = await read(new URL('runs/' + env.GITHUB_RUN_ID + '/attempts/1/jobs?per_page=100', root), headers);
  if (!response.ok) return;
  const list = await response.json();
  const jobs = list.jobs.filter(j => j.name === 'gate-registry (' + ctx.matrix + ')');
  if (list.total_count !== list.jobs.length || jobs.length !== 1 || !Number.isSafeInteger(jobs[0].id)) return;
  const target = await read(new URL('jobs/' + jobs[0].id + '/logs', root), headers);
  const location = target.headers.get('location');
  const log = target.status === 302 && location && new URL(location).protocol === 'https:' ? await read(location) : target;
  if (!log.ok) return;
  const chunks = [];
  let length = 0;
  for await (const chunk of log.body) {
    length += chunk.length;
    if (length > 64 * 1024 * 1024) return;
    chunks.push(chunk);
  }
  const prior = markerScope(Buffer.concat(chunks).toString('utf8'));
  if (prior && prior !== current && await previousIssuer(env, prior, ctx, priorAttempt)) {
    throw Error('environment scope changed between attempts: previous=' + prior + ' current=' + current);
  }
}

async function requireBothJobs(env, ctx) {
  if (new URL(env.GITHUB_API_URL).origin !== 'https://api.github.com') throw Error('unexpected Actions API');
  const root = new URL('/repos/' + ctx.repository + '/actions/runs/' + env.GITHUB_RUN_ID + '/attempts/2/jobs?per_page=100', env.GITHUB_API_URL);
  const response = await fetch(root,{headers:{authorization:'Bearer ' + env.INPUT_TOKEN,accept:'application/vnd.github+json'},
    redirect:'error',signal:AbortSignal.timeout(20000)});
  if (!response.ok) throw Error('cannot verify second-attempt matrix');
  const list = await response.json();
  const ids = new Set();
  for (const matrix of ['ubuntu-latest','windows-latest']) {
    const jobs = list.jobs.filter(j => j.name === 'gate-registry (' + matrix + ')');
    if (list.total_count !== list.jobs.length || jobs.length !== 1 || jobs[0].run_attempt !== 2 ||
        String(jobs[0].run_id) !== env.GITHUB_RUN_ID || jobs[0].head_sha !== ctx.head ||
        !Number.isSafeInteger(jobs[0].id)) throw Error('Re-run all required');
    ids.add(jobs[0].id);
  }
  if (ids.size !== 2) throw Error('Re-run all required');
}

async function main() {
  const env = process.env;
  const ctx = JSON.parse(execFileSync('python', ['-B','ops/registry_journal.py','identity'], {encoding:'utf8'}));
  ctx.node = process.version;
  const scope = crypto.createHash('sha256').update(JSON.stringify(ctx)).digest('hex');
  if (env.GITHUB_RUN_ATTEMPT !== '2') throw Error('expected attempt 2');
  await requireBothJobs(env,ctx);
  const issuer = await previousIssuer(env, scope, ctx, priorAttempt);
  if (!issuer) {
    await diagnoseDrift(ctx, env, scope);
    throw Error('previous authenticated producer unavailable');
  }
  const cache = new Cache(env.ACTIONS_RESULTS_URL,env.ACTIONS_RUNTIME_TOKEN);
  const report = await inspect(cache,scope,priorAttempt,issuer);
  const expected = [
    ['c01_cli_du_co','passed',0], ['A1_xoa_co_attempt','passed',3],
    ['F05_sai_doi_so_mat_dong_dem',ctx.matrix === 'windows-latest' ? 'unfinished' : 'passed',ctx.matrix === 'windows-latest' ? null : 3],
  ];
  const measured = report.rows.map(r => [r.unit.name,r.status,r.result?.rc ?? null]);
  if (JSON.stringify(measured) !== JSON.stringify(expected)) throw Error('prior-attempt evidence differs');
  console.log('VERIFIED_PREVIOUS', ctx.matrix, JSON.stringify(measured));
  const local = JSON.parse(fs.readFileSync(path.join(env.RUNNER_TEMP,'wp1634-canary-public.json'),'utf8'));
  if (local.scope !== scope || local.attempt !== 2) throw Error('current producer identity differs');
  const key = crypto.createPublicKey({key:Buffer.from(local.publicKey,'base64'),type:'spki',format:'der'});
  if (key.asymmetricKeyType !== 'ed25519') throw Error('current producer key type differs');
  const current = await inspect(cache,scope,2,key);
  const expectedCurrent = expected.map(([unit,prior],i) => [unit,prior === 'passed' ? 'reused' : 'passed',i ? 3 : 0,prior === 'passed' ? 1 : null]);
  const seen = current.rows.map(r => [r.unit.name,r.status,r.result?.rc ?? null,r.source_attempt]);
  if (JSON.stringify(seen) !== JSON.stringify(expectedCurrent)) throw Error('second-attempt evidence differs');
  console.log('VERIFIED_CURRENT', ctx.matrix, JSON.stringify(seen));
}
if (require.main === module) main().catch(err => {console.error(err.message); process.exitCode=1;});
module.exports = {markerScope};
