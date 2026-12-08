// Canary evidence contains timing, public signing keys and hashes only.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const classes = new Set(['CreateCacheEntry','FinalizeCacheEntryUpload','GetCacheEntryDownloadURL']);
function operationFor(url, opts = {}, logLinks = new Set()) {
  const target = new URL(url);
  if (logLinks.has(target.href)) return 'JobLog';
  if (target.hostname === 'api.github.com') return /\/jobs\/\d+\/logs$/.test(target.pathname) ? 'JobLogApi' : 'Api';
  const name = target.pathname.split('/').pop();
  if (classes.has(name)) return name;
  if (opts.method === 'PUT') return 'BlobPut';
  return (!opts.method || opts.method === 'GET') ? 'BlobGet' : 'Other';
}

function monitor(fetchOriginal, emit) {
  const logLinks = new Set();
  let pending = null;
  return async (url, opts = {}) => {
    const operation = operationFor(url, opts, logLinks);
    const start = performance.now();
    const elapsed = () => Math.round(10 * (performance.now() - start)) / 10;
    let response;
    try { response = await fetchOriginal(url, opts); }
    catch (error) {
      emit({operation, ms:elapsed(), error:error.name});
      throw error;
    }
    emit({operation, ms:elapsed(), status:response.status});
    if (operation === 'JobLogApi' && response.status === 302) logLinks.add(response.headers.get('location'));
    if (!response.ok || pending?.confirmed) return response;
    const href = new URL(url).href;
    if (operation === 'CreateCacheEntry') {
      const data = await response.clone().json();
      const key = sha(JSON.parse(opts.body).key);
      if (pending?.injected && pending.key === key) throw Error('create repeated before lost ACK readback');
      if (!pending && data.ok) pending = {key, upload:data.signed_upload_url ?? data.signedUploadUrl};
    } else if (operation === 'BlobPut' && pending?.upload === href) {
      pending.bytes = sha(opts.body);
    } else if (operation === 'FinalizeCacheEntryUpload' && pending?.key === sha(JSON.parse(opts.body).key)) {
      if (pending.injected) throw Error('finalize repeated before lost ACK readback');
      const data = await response.clone().json();
      if (pending.bytes && data.ok && Number(data.entry_id ?? data.entryId) > 0) {
        pending.injected = true;
        emit({event:'lost_finalize_ack',key_sha256:pending.key,bytes_sha256:pending.bytes});
        throw Error('canary withheld one finalization response');
      }
    } else if (operation === 'GetCacheEntryDownloadURL' && pending?.injected) {
      const data = await response.clone().json();
      if (data.ok && pending.key === sha(JSON.parse(opts.body).key) && pending.key === sha(data.matched_key ?? data.matchedKey))
        pending.download = data.signed_download_url ?? data.signedDownloadUrl;
    } else if (operation === 'BlobGet' && pending?.download === href) {
      const bytes = sha(Buffer.from(await response.clone().arrayBuffer()));
      if (bytes !== pending.bytes) throw Error('lost ACK readback content differs');
      pending.confirmed = true;
      emit({event:'readback_confirmed',key_sha256:pending.key,bytes_sha256:bytes});
    }
    return response;
  };
}
if (process.argv.includes('--serve')) {
  const temp = process.env.RUNNER_TEMP;
  const out = path.join(temp, 'wp1634-canary-latency.jsonl');
  global.fetch = monitor(global.fetch, row => fs.appendFileSync(out, JSON.stringify(row) + '\n'));
  const send = process.send.bind(process);
  process.send = (info, ...rest) => {
    const {scope,attempt,publicKey} = info;
    fs.writeFileSync(path.join(temp,'wp1634-canary-public.json'), JSON.stringify({scope,attempt,publicKey}), {flag:'wx'});
    return send(info, ...rest);
  };
}
module.exports = {operationFor, monitor};
