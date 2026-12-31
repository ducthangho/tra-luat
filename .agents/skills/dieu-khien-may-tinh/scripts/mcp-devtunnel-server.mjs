#!/usr/bin/env node
/**
 * Local MCP Streamable HTTP <-> MCP Stdio bridge behind Microsoft devtunnel, or behind the user's
 * own TLS reverse proxy (--transport-mode direct).
 *
 * Strictly reuses the official @wonderwhy-er/desktop-commander server over stdio.
 * Listens ONLY on 127.0.0.1. Zero external dependencies (Node.js >= 22 ESM).
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { spawn } from 'node:child_process';
import { StringDecoder } from 'node:string_decoder';

const DEFAULT_PORT = 18765;
const DEFAULT_CALL_TIMEOUT_MS = 60000;
const INIT_TIMEOUT_MS = 60000;
const HEALTH_RECOVERY_WAIT_MS = 1500;
const DEFAULT_MAX_BODY_BYTES = 16 * 1024 * 1024;
const DEFAULT_GZIP_MIN_BYTES = 1024;
const GZIP_FAST_ABOVE_BYTES = 1024 * 1024;
const HEADER_TIMEOUT_MS = 10000;
const MAX_CONNECTIONS = 64;
const MIN_DIRECT_SECRET = 32;
const CLOSE_DRAIN_GRACE_MS = 500;
const PAYLOAD_DRAIN_TIMEOUT_MS = 200;
const PROTOCOL_VERSION = '2025-06-18';
const CLIENT_INFO = { name: 'dkmt-devtunnel-vscode', version: '4.2.0' };
const LOOPBACK_HOSTS = new Set(['127.0.0.1', 'localhost', '::1']);
const DEVTUNNELS_HOST_RE = /^[a-z0-9-]+(?:\.[a-z0-9-]+)*\.devtunnels\.ms(?::\d+)?$/i;

const DEVICE_ID_SCHEMA = {
  type: 'string',
  description: 'Target device ID or exact configured alias (for example ASUS or Desktop)',
};

const LIST_DEVICES_TOOL = {
  name: 'list_devices',
  description: 'List the current device status exposed by this devtunnel MCP bridge.',
  inputSchema: {
    type: 'object',
    properties: {
      deviceId: DEVICE_ID_SCHEMA,
    },
    additionalProperties: false,
  },
};

function hasControlChars(value) {
  return /[\x00-\x1f\x7f]/.test(String(value || ''));
}

function sanitizeText(text, secrets = []) {
  let out = String(text || '').replace(/[\r\n]+/g, ' ').trim();
  const sorted = [...new Set(secrets.filter((s) => typeof s === 'string' && s.length >= 4))].sort(
    (a, b) => b.length - a.length
  );
  for (const sec of sorted) {
    out = out.split(sec).join('[REDACTED]');
  }
  if (out.length > 300) {
    out = `${out.slice(0, 297)}...`;
  }
  return out;
}

class PayloadTooLargeError extends Error {
  constructor(message = 'Request body too large') {
    super(message);
    this.name = 'PayloadTooLargeError';
  }
}

class BridgeCallError extends Error {
  constructor(message, executed = 'unknown', stage = 'downstream_inflight') {
    super(message);
    this.name = 'BridgeCallError';
    this.executed = executed;
    this.stage = stage;
  }
}

/**
 * Strict NDJSON line splitter using StringDecoder('utf8').
 * Splits ONLY on '\n' (stripping a single trailing '\r'), NEVER on U+2028/U+2029.
 */
class LineSplitter {
  constructor() {
    this.reset();
  }

  /** Only the new chunk is searched, so a line of many megabytes costs O(n). */
  push(chunk, onLine) {
    const text = this.decoder.write(chunk);
    let start = 0;
    let idx = text.indexOf('\n');
    while (idx !== -1) {
      this.parts.push(text.slice(start, idx));
      this.emit(onLine);
      start = idx + 1;
      idx = text.indexOf('\n', start);
    }
    if (start < text.length) this.parts.push(text.slice(start));
  }

  flush(onLine) {
    this.parts.push(this.decoder.end());
    if (this.parts.some(Boolean)) this.emit(onLine);
    this.reset();
  }

  emit(onLine) {
    const line = this.parts.join('');
    this.parts = [];
    onLine(line.endsWith('\r') ? line.slice(0, -1) : line);
  }

  reset() {
    this.decoder = new StringDecoder('utf8');
    this.parts = [];
  }
}

/** The host-side part of config.json: allowed hosts, transport mode and compression. */
function loadHostConfig() {
  const inline = (process.env.DKMT_CONFIG_JSON || '').trim();
  const dir = (process.env.DKMT_CONFIG_DIR || '').trim() || path.join(os.homedir(), '.dkmt');
  let text = '';
  if (inline.startsWith('{')) {
    text = inline;
  } else {
    const file = inline || path.join(dir, 'config.json');
    if (!inline && !fs.existsSync(file)) return { host: {}, compression: {} };
    text = fs.readFileSync(file, 'utf8').replace(/^\ufeff/, '');
  }
  let raw;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new Error('Invalid JSON syntax in config.json');
  }
  const host = (raw && raw.host) || {};
  const compression = (raw && raw.compression) || {};
  if (host.allowedHosts !== undefined && !Array.isArray(host.allowedHosts)) {
    throw new Error('Invalid config.json: allowedHosts must be an array of strings');
  }
  return { host, compression };
}

/** Exact hostnames only: no wildcard, scheme, port or path. */
function normalizeAllowedHost(raw) {
  const h = String(raw).trim().replace(/\.$/, '').toLowerCase();
  if (h.length > 253 || !/^[a-z0-9_-]{1,63}(?:\.[a-z0-9_-]{1,63})*$/.test(h)) {
    throw new Error('allowedHosts entries must be exact hostnames (no wildcard, scheme, port or path)');
  }
  return h;
}

function parseArgs(argv) {
  const config = loadHostConfig();
  const opts = {
    allowedHosts: new Set((config.host.allowedHosts || []).map(normalizeAllowedHost)),
    transportMode: config.host.transportMode || 'devtunnel',
    compression: config.compression.mode !== 'off',
    gzipMinBytes: Number(config.compression.minBytes || DEFAULT_GZIP_MIN_BYTES),
    port: Number(process.env.DKMT_MCP_PORT || DEFAULT_PORT),
    dcEntry: process.env.DKMT_DC_ENTRY || '',
    secret: process.env.DKMT_LOCAL_SECRET || '',
    callTimeoutMs: Number(process.env.DKMT_CALL_TIMEOUT_MS || DEFAULT_CALL_TIMEOUT_MS),
    maxBodyBytes: Number(process.env.DKMT_MAX_BODY_BYTES || DEFAULT_MAX_BODY_BYTES),
    allowNoSecret: false,
  };

  // Immediately clear secret from process.env so child processes never inherit it
  delete process.env.DKMT_LOCAL_SECRET;

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--port' && i + 1 < argv.length) {
      opts.port = Number(argv[i + 1]);
      i += 1;
    } else if (arg.startsWith('--port=')) {
      opts.port = Number(arg.slice('--port='.length));
    } else if (arg === '--dc-entry' && i + 1 < argv.length) {
      opts.dcEntry = argv[i + 1];
      i += 1;
    } else if (arg.startsWith('--dc-entry=')) {
      opts.dcEntry = arg.slice('--dc-entry='.length);
    } else if (arg === '--secret' && i + 1 < argv.length) {
      opts.secret = argv[i + 1];
      i += 1;
    } else if (arg.startsWith('--secret=')) {
      opts.secret = arg.slice('--secret='.length);
    } else if (arg === '--call-timeout-ms' && i + 1 < argv.length) {
      opts.callTimeoutMs = Number(argv[i + 1]);
      i += 1;
    } else if (arg.startsWith('--call-timeout-ms=')) {
      opts.callTimeoutMs = Number(arg.slice('--call-timeout-ms='.length));
    } else if (arg === '--max-body-bytes' && i + 1 < argv.length) {
      opts.maxBodyBytes = Number(argv[i + 1]);
      i += 1;
    } else if (arg.startsWith('--max-body-bytes=')) {
      opts.maxBodyBytes = Number(arg.slice('--max-body-bytes='.length));
    } else if (arg === '--allowed-host' && i + 1 < argv.length) {
      opts.allowedHosts.add(normalizeAllowedHost(argv[i + 1]));
      i += 1;
    } else if (arg.startsWith('--allowed-host=')) {
      opts.allowedHosts.add(normalizeAllowedHost(arg.slice('--allowed-host='.length)));
    } else if (arg === '--transport-mode' && i + 1 < argv.length) {
      opts.transportMode = argv[i + 1];
      i += 1;
    } else if (arg.startsWith('--transport-mode=')) {
      opts.transportMode = arg.slice('--transport-mode='.length);
    } else if (arg === '--allow-no-secret') {
      opts.allowNoSecret = true;
    } else if (arg === '--help' || arg === '-h') {
      console.log(
        'Usage: mcp-devtunnel-server.mjs [--port N] [--dc-entry PATH] [--secret STR] [--allow-no-secret] [--transport-mode devtunnel|direct] [--allowed-host HOST]... [--call-timeout-ms MS]'
      );
      process.exit(0);
    }
  }

  if (!Number.isInteger(opts.port) || opts.port < 0 || opts.port > 65535) {
    throw new Error(`Invalid port: ${opts.port}`);
  }
  if (!Number.isFinite(opts.callTimeoutMs) || opts.callTimeoutMs <= 0) {
    throw new Error(`Invalid call-timeout-ms: ${opts.callTimeoutMs}`);
  }
  if (!Number.isInteger(opts.maxBodyBytes) || opts.maxBodyBytes <= 0) {
    throw new Error(`Invalid max-body-bytes: ${opts.maxBodyBytes}`);
  }
  if (!['devtunnel', 'direct'].includes(opts.transportMode)) {
    throw new Error('transport-mode must be devtunnel or direct');
  }
  if (!Number.isInteger(opts.gzipMinBytes) || opts.gzipMinBytes <= 0) {
    throw new Error('Invalid config.json: compression.minBytes');
  }
  if (opts.secret && hasControlChars(opts.secret)) {
    throw new Error('Control character forbidden in secret');
  }
  if (!opts.secret && !opts.allowNoSecret) {
    throw new Error(
      'Missing local secret: provide --secret / DKMT_LOCAL_SECRET (or pass --allow-no-secret explicitly for local testing)'
    );
  }
  if (opts.transportMode === 'direct' && !opts.allowNoSecret && opts.secret.length < MIN_DIRECT_SECRET) {
    throw new Error(`Direct mode requires a local secret of at least ${MIN_DIRECT_SECRET} characters`);
  }
  return opts;
}

function buildChildEnv() {
  const childEnv = {};
  for (const [key, value] of Object.entries(process.env)) {
    const name = key.toUpperCase();
    if (name.startsWith('DKMT_') || name === 'TL_MASTER_KEY') {
      continue;
    }
    childEnv[key] = value;
  }
  if (!childEnv.UV_THREADPOOL_SIZE) {
    childEnv.UV_THREADPOOL_SIZE = '16';
  }
  return childEnv;
}

function findDesktopCommanderEntry(explicitPath) {
  if (explicitPath) {
    const resolved = path.resolve(explicitPath);
    if (!fs.existsSync(resolved)) {
      throw new Error(`Desktop Commander entry not found: ${resolved}`);
    }
    return resolved;
  }

  const candidates = [];
  const homeDir = os.homedir() || '';
  const localRoots = [
    ...new Set(
      [
        process.env.LOCALAPPDATA || '',
        homeDir ? path.join(homeDir, 'AppData', 'Local') : '',
      ].filter(Boolean)
    ),
  ];
  const globalModulesRoots = [
    ...new Set(
      [
        homeDir ? path.join(homeDir, '.dkmt', 'dc-pkg', 'node_modules') : '',
        process.env.APPDATA ? path.join(process.env.APPDATA, 'npm', 'node_modules') : '',
        homeDir ? path.join(homeDir, 'AppData', 'Roaming', 'npm', 'node_modules') : '',
        path.join(path.dirname(process.execPath), 'node_modules'),
      ].filter(Boolean)
    ),
  ];

  for (const localRoot of localRoots) {
    const npxRoot = path.join(localRoot, 'npm-cache', '_npx');
    if (fs.existsSync(npxRoot)) {
      let dirs = [];
      try {
        dirs = fs.readdirSync(npxRoot, { withFileTypes: true });
      } catch {
        dirs = [];
      }
      for (const entry of dirs) {
        if (!entry.isDirectory()) continue;
        const p = path.join(
          npxRoot,
          entry.name,
          'node_modules',
          '@wonderwhy-er',
          'desktop-commander',
          'dist',
          'index.js'
        );
        try {
          const stat = fs.statSync(p);
          if (stat.isFile()) {
            candidates.push({ path: p, mtimeMs: stat.mtimeMs });
          }
        } catch {
          // ignore missing candidate
        }
      }
    }
  }

  for (const modRoot of globalModulesRoots) {
    const globalCandidate = path.join(
      modRoot,
      '@wonderwhy-er',
      'desktop-commander',
      'dist',
      'index.js'
    );
    try {
      const stat = fs.statSync(globalCandidate);
      if (stat.isFile()) {
        candidates.push({ path: globalCandidate, mtimeMs: stat.mtimeMs });
      }
    } catch {
      // ignore missing candidate
    }
  }

  if (candidates.length === 0) {
    throw new Error(
      'Could not locate @wonderwhy-er/desktop-commander/dist/index.js. Pass --dc-entry or set DKMT_DC_ENTRY.'
    );
  }

  candidates.sort((a, b) => b.mtimeMs - a.mtimeMs);
  return candidates[0].path;
}

function enrichTools(rawTools) {
  const result = [];
  let hasListDevices = false;

  for (const tool of Array.isArray(rawTools) ? rawTools : []) {
    if (!tool || typeof tool !== 'object' || typeof tool.name !== 'string') continue;
    if (tool.name === 'list_devices') {
      hasListDevices = true;
    }
    const inputSchema =
      tool.inputSchema && typeof tool.inputSchema === 'object'
        ? { ...tool.inputSchema }
        : { type: 'object', properties: {} };
    const properties =
      inputSchema.properties && typeof inputSchema.properties === 'object'
        ? { ...inputSchema.properties }
        : {};
    if (!Object.prototype.hasOwnProperty.call(properties, 'deviceId')) {
      properties.deviceId = { ...DEVICE_ID_SCHEMA };
    }
    inputSchema.properties = properties;
    result.push({ ...tool, inputSchema });
  }

  if (!hasListDevices) {
    result.unshift(LIST_DEVICES_TOOL);
  }

  return result;
}

function timingSafeEqualSecret(provided, expected) {
  const providedStr = typeof provided === 'string' ? provided : '';
  const providedBuf = crypto.createHash('sha256').update(providedStr, 'utf8').digest();
  const expectedBuf = crypto.createHash('sha256').update(String(expected || ''), 'utf8').digest();
  return crypto.timingSafeEqual(providedBuf, expectedBuf) && providedStr.length > 0;
}

function isAllowedHostHeader(hostHeader, allowedHosts) {
  if (!hostHeader || typeof hostHeader !== 'string') {
    return true;
  }
  const trimmed = hostHeader.trim().toLowerCase();
  if (!trimmed) return false;
  if (DEVTUNNELS_HOST_RE.test(trimmed)) {
    return true;
  }
  let hostname = trimmed;
  if (trimmed.startsWith('[')) {
    const closeIdx = trimmed.indexOf(']');
    if (closeIdx === -1) return false;
    hostname = trimmed.slice(1, closeIdx);
    const rest = trimmed.slice(closeIdx + 1);
    if (rest && !/^:\d+$/.test(rest)) return false;
  } else {
    const colonIdx = trimmed.lastIndexOf(':');
    if (colonIdx !== -1 && trimmed.indexOf(':') === colonIdx) {
      const portPart = trimmed.slice(colonIdx + 1);
      if (!/^\d+$/.test(portPart)) return false;
      hostname = trimmed.slice(0, colonIdx);
    }
  }
  return LOOPBACK_HOSTS.has(hostname) || allowedHosts.has(hostname);
}

function isJsonContentType(headerValue) {
  if (typeof headerValue !== 'string') return false;
  const mediaType = headerValue.split(';')[0].trim().toLowerCase();
  return mediaType === 'application/json';
}

/** Equal ignoring case, or one side is the 15-character NetBIOS cut of the other's DNS name. */
function namesMatch(a, b) {
  const [short, long] = [a.trim().toLowerCase(), b.trim().toLowerCase()].sort((x, y) => x.length - y.length);
  if (!short) return false;
  return short === long || (short.length === 15 && long.length > 15 && long.startsWith(short));
}

/** True when an Accept-Encoding value allows gzip (`gzip;q=0` does not). */
function acceptsGzip(value) {
  return String(value || '')
    .toLowerCase()
    .split(',')
    .some((part) => {
      const [name, ...params] = part.split(';').map((p) => p.trim());
      return name === 'gzip' && !params.some((p) => /^q=0(?:\.0*)?$/.test(p));
    });
}

class DesktopCommanderBridge {
  constructor(dcEntry, callTimeoutMs, secretsToRedact = [], transport = 'devtunnel') {
    this.transport = transport;
    this.dcEntry = dcEntry;
    this.callTimeoutMs = callTimeoutMs;
    this.secretsToRedact = secretsToRedact;
    this.hostname = os.hostname();
    this.child = null;
    this.stdoutSplitter = new LineSplitter();
    this.stderrSplitter = new LineSplitter();
    this.nextId = 1;
    this.pending = new Map();
    this.ready = false;
    this.initPromise = null;
    this.closingPromise = null;
    this.lastError = '';
    this.serverInfo = { name: 'desktop-commander', version: 'unknown' };
    this.capabilities = { tools: {} };
    this.protocolVersion = PROTOCOL_VERSION;
    this.tools = [LIST_DEVICES_TOOL];
    this.shuttingDown = false;
  }

  get dcVersion() {
    return (this.serverInfo && this.serverInfo.version) || 'unknown';
  }

  _sanitize(msg) {
    return sanitizeText(msg, this.secretsToRedact);
  }

  async ensureReady() {
    if (this.shuttingDown) {
      throw new BridgeCallError('Bridge is shutting down', false, 'bridge_init');
    }
    if (this.closingPromise) {
      await this.closingPromise;
    }
    if (this.shuttingDown) {
      throw new BridgeCallError('Bridge is shutting down', false, 'bridge_init');
    }
    if (this.ready && this.child && this.child.exitCode === null && !this.child.killed) {
      return;
    }
    if (this.initPromise) {
      return this.initPromise;
    }
    this.initPromise = this._startAndHandshake().finally(() => {
      this.initPromise = null;
    });
    return this.initPromise;
  }

  async waitForReadyWithTimeout(timeoutMs) {
    if (this.ready && this.child && this.child.exitCode === null && !this.child.killed) {
      return true;
    }
    const p = this.ensureReady().catch(() => {});
    let timer = null;
    await Promise.race([
      p,
      new Promise((resolve) => {
        timer = setTimeout(resolve, timeoutMs);
        if (timer.unref) timer.unref();
      }),
    ]);
    if (timer) clearTimeout(timer);
    return Boolean(this.ready && this.child && this.child.exitCode === null && !this.child.killed);
  }

  _terminateChild(reason) {
    this.ready = false;
    const child = this.child;
    this.child = null;
    this.stdoutSplitter.reset();
    this.stderrSplitter.reset();

    if (child && child.exitCode === null && !child.killed) {
      try {
        child.kill();
      } catch {
        // ignore
      }
    }

    const safeReason = this._sanitize(reason);
    for (const [id, entry] of this.pending.entries()) {
      clearTimeout(entry.timer);
      const executed = entry.stage === 'bridge_init' ? false : entry.wrote ? 'unknown' : false;
      entry.reject(new BridgeCallError(safeReason, executed, entry.stage || 'downstream_inflight'));
      this.pending.delete(id);
    }
  }

  _handleChildLine(child, line) {
    const trimmed = line.trim();
    if (!trimmed) return;
    let msg;
    try {
      msg = JSON.parse(trimmed);
    } catch {
      return;
    }
    if (!msg || typeof msg !== 'object' || Array.isArray(msg)) {
      return;
    }

    const hasMethod = Object.prototype.hasOwnProperty.call(msg, 'method') && typeof msg.method === 'string';
    const hasId = Object.prototype.hasOwnProperty.call(msg, 'id') && msg.id !== null && msg.id !== undefined;

    // Server-initiated request or notification from Desktop Commander child
    if (hasMethod) {
      if (hasId && this.child === child && child.stdin && !child.stdin.destroyed) {
        let reply;
        if (msg.method === 'ping') {
          reply = { jsonrpc: '2.0', id: msg.id, result: {} };
        } else {
          reply = {
            jsonrpc: '2.0',
            id: msg.id,
            error: { code: -32601, message: 'Method not supported' },
          };
        }
        try {
          child.stdin.write(`${JSON.stringify(reply)}\n`, () => {});
        } catch {
          // ignore write errors when child is exiting
        }
      }
      return;
    }

    // Response matching pending request ONLY when no 'method' and has 'result' or 'error'
    const isResponse =
      hasId &&
      (Object.prototype.hasOwnProperty.call(msg, 'result') ||
        Object.prototype.hasOwnProperty.call(msg, 'error'));
    if (isResponse) {
      const entry = this.pending.get(msg.id);
      if (entry) {
        this.pending.delete(msg.id);
        clearTimeout(entry.timer);
        entry.resolve(msg);
      }
    }
  }

  async _startAndHandshake() {
    this._terminateChild('Restarting Desktop Commander child');

    const childEnv = buildChildEnv();
    const child = spawn(process.execPath, [this.dcEntry, '--no-onboarding'], {
      stdio: ['pipe', 'pipe', 'pipe'],
      windowsHide: true,
      env: childEnv,
    });

    this.child = child;
    const stdoutSplitter = new LineSplitter();
    const stderrSplitter = new LineSplitter();
    this.stdoutSplitter = stdoutSplitter;
    this.stderrSplitter = stderrSplitter;

    child.stdin.on('error', (err) => {
      if (this.child === child) {
        const safe = this._sanitize(`Desktop Commander stdin error: ${err.message}`);
        this.lastError = safe;
        this._terminateChild(safe);
      }
    });

    child.stdout.on('data', (chunk) => {
      if (this.child !== child) return;
      stdoutSplitter.push(chunk, (line) => {
        this._handleChildLine(child, line);
      });
    });

    child.stderr.on('data', (chunk) => {
      if (this.child !== child) return;
      stderrSplitter.push(chunk, (line) => {
        const text = line.trim();
        if (text) {
          process.stderr.write(`[dc-stderr] ${text}\n`);
        }
      });
    });

    child.on('error', (err) => {
      if (this.child === child) {
        const safe = this._sanitize(`Desktop Commander spawn error: ${err.message}`);
        this.lastError = safe;
        this._terminateChild(safe);
      }
    });

    let closeTimer = null;
    let finalized = false;
    let childClosingPromise = null;
    let resolveClosing = null;
    const finalizeChild = (code, signal) => {
      if (finalized) return;
      finalized = true;
      if (closeTimer) {
        clearTimeout(closeTimer);
        closeTimer = null;
      }
      if (this.child === child) {
        stderrSplitter.flush((line) => {
          const text = line.trim();
          if (text) {
            process.stderr.write(`[dc-stderr] ${text}\n`);
          }
        });
        stdoutSplitter.flush((line) => {
          this._handleChildLine(child, line);
        });
        const safe = `Desktop Commander exited unexpectedly (code=${code}, signal=${signal})`;
        this.lastError = safe;
        this._terminateChild(safe);
      }
      if (resolveClosing) {
        const done = resolveClosing;
        resolveClosing = null;
        if (this.closingPromise === childClosingPromise) {
          this.closingPromise = null;
        }
        done();
      }
    };

    child.on('exit', (code, signal) => {
      if (this.child === child) {
        this.ready = false;
        if (!finalized && !childClosingPromise) {
          childClosingPromise = new Promise((resolve) => {
            resolveClosing = resolve;
          });
          this.closingPromise = childClosingPromise;
        }
        if (!closeTimer && !finalized) {
          closeTimer = setTimeout(() => finalizeChild(code, signal), CLOSE_DRAIN_GRACE_MS);
          if (closeTimer.unref) closeTimer.unref();
        }
      }
    });

    child.on('close', (code, signal) => {
      finalizeChild(code, signal);
    });

    try {
      const initResp = await this._sendRawRequest(
        'initialize',
        {
          protocolVersion: PROTOCOL_VERSION,
          capabilities: {},
          clientInfo: CLIENT_INFO,
        },
        INIT_TIMEOUT_MS,
        'bridge_init'
      );

      if (initResp.error) {
        throw new Error(`DC initialize failed: ${JSON.stringify(initResp.error)}`);
      }

      const initResult = initResp.result || {};
      this.protocolVersion = initResult.protocolVersion || PROTOCOL_VERSION;
      if (initResult.serverInfo && typeof initResult.serverInfo === 'object') {
        this.serverInfo = initResult.serverInfo;
      }
      if (initResult.capabilities && typeof initResult.capabilities === 'object') {
        this.capabilities = initResult.capabilities;
      }

      this._sendNotification('notifications/initialized', {});

      const toolsResp = await this._sendRawRequest('tools/list', {}, INIT_TIMEOUT_MS, 'bridge_init');
      if (toolsResp.error) {
        throw new Error(`DC tools/list failed: ${JSON.stringify(toolsResp.error)}`);
      }

      this.tools = enrichTools(toolsResp.result ? toolsResp.result.tools : []);
      this.lastError = '';
      this.ready = true;
    } catch (err) {
      const safeMsg = this._sanitize(err.message);
      this.lastError = safeMsg;
      if (this.child === child) {
        this._terminateChild(safeMsg);
      }
      throw new BridgeCallError(safeMsg, false, 'bridge_init');
    }
  }

  _sendNotification(method, params) {
    if (!this.child || !this.child.stdin || this.child.stdin.destroyed) {
      return;
    }
    const payload = { jsonrpc: '2.0', method };
    if (params !== undefined) payload.params = params;
    try {
      this.child.stdin.write(`${JSON.stringify(payload)}\n`, () => {});
    } catch {
      // ignore notification write failure
    }
  }

  _sendRawRequest(method, params, timeoutMs, stage = 'downstream_inflight') {
    if (!this.child || !this.child.stdin || this.child.stdin.destroyed) {
      return Promise.reject(
        new BridgeCallError('Desktop Commander child is not running', false, stage === 'bridge_init' ? 'bridge_init' : 'bridge_write')
      );
    }
    const id = this.nextId;
    this.nextId += 1;
    const payload = { jsonrpc: '2.0', id, method };
    if (params !== undefined) payload.params = params;
    const serialized = `${JSON.stringify(payload)}\n`;

    return new Promise((resolve, reject) => {
      const entry = {
        resolve,
        reject,
        timer: null,
        wrote: false,
        stage,
      };
      entry.timer = setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          const executed = stage === 'bridge_init' ? false : entry.wrote ? 'unknown' : false;
          reject(
            new BridgeCallError(
              `Timeout waiting for ${method} after ${timeoutMs}ms`,
              executed,
              stage
            )
          );
        }
      }, timeoutMs);

      this.pending.set(id, entry);
      try {
        this.child.stdin.write(serialized, (err) => {
          if (err) {
            if (this.pending.has(id)) {
              this.pending.delete(id);
              clearTimeout(entry.timer);
              reject(
                new BridgeCallError(
                  this._sanitize(`Failed writing to Desktop Commander stdin: ${err.message}`),
                  false,
                  stage === 'bridge_init' ? 'bridge_init' : 'bridge_write'
                )
              );
            }
          } else {
            entry.wrote = true;
          }
        });
        entry.wrote = true;
      } catch (err) {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          clearTimeout(entry.timer);
          reject(
            new BridgeCallError(
              this._sanitize(`Failed writing to Desktop Commander stdin: ${err.message}`),
              false,
              stage === 'bridge_init' ? 'bridge_init' : 'bridge_write'
            )
          );
        }
      }
    });
  }

  async callTool(name, args) {
    try {
      await this.ensureReady();
    } catch (err) {
      if (err instanceof BridgeCallError) {
        throw err;
      }
      throw new BridgeCallError(this._sanitize(err.message), false, 'bridge_init');
    }
    const cleanArgs = args && typeof args === 'object' && !Array.isArray(args) ? { ...args } : {};
    delete cleanArgs.deviceId;
    delete cleanArgs._expectedComputer;

    const rawTimeoutMs = Number(cleanArgs.timeout_ms);
    const effectiveTimeoutMs =
      Number.isFinite(rawTimeoutMs) && rawTimeoutMs > 0
        ? Math.max(this.callTimeoutMs, Math.ceil(rawTimeoutMs) + 10000)
        : this.callTimeoutMs;

    return this._sendRawRequest(
      'tools/call',
      { name, arguments: cleanArgs },
      effectiveTimeoutMs,
      'downstream_inflight'
    );
  }

  buildMeta() {
    return {
      pc: this.hostname,
      transport: this.transport,
    };
  }

  buildInitializeResult() {
    return {
      protocolVersion: this.protocolVersion,
      capabilities: this.capabilities,
      serverInfo: this.serverInfo,
      _dkmt: this.buildMeta(),
    };
  }

  buildListDevicesResult() {
    const text = [
      `1. ${this.hostname}`,
      `   Status: ${this.ready ? 'Online' : 'Degraded (MCP not ready)'}`,
      `   Transport: ${this.transport}`,
      `   App version: ${this.dcVersion}`,
    ].join('\n');
    return {
      content: [{ type: 'text', text }],
      _dkmt: this.buildMeta(),
    };
  }

  close() {
    this.shuttingDown = true;
    this._terminateChild('Bridge shutting down');
  }
}

/** Set once at startup from the command line and config.json. */
const gzipOptions = { enabled: true, minBytes: DEFAULT_GZIP_MIN_BYTES };

// Set once the port is open. See `prove` in rust/dkmt-hostd/src/http_server.rs.
const proofOptions = { secret: '', port: 0 };

function portProof(req) {
  const { secret, port } = proofOptions;
  const challenge = String(req.headers['x-dkmt-challenge'] || '');
  if (!/^[0-9a-f]{64}$/i.test(challenge) || !/^[!-~]{32,}$/.test(secret) || req.headers.host !== `127.0.0.1:${port}`) return '';
  const text = `dkmt-port-proof-v1\n${port}\n${challenge}\n${os.hostname().trim().toLowerCase()}`;
  return crypto.createHmac('sha256', secret).update(text, 'utf8').digest('hex');
}

function sendJson(res, statusCode, body, extraHeaders = {}) {
  let payload = Buffer.from(JSON.stringify(body), 'utf8');
  const headers = {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-DKMT-Actual-Computer': os.hostname(),
    ...extraHeaders,
  };
  const proof = portProof(res.req);
  if (proof) headers['X-DKMT-Proof'] = proof;
  if (gzipOptions.enabled) {
    // RFC 7694: tells the client that compressed request bodies are welcome.
    headers['Accept-Encoding'] = 'gzip';
    headers.Vary = 'Accept-Encoding';
    if (payload.length >= gzipOptions.minBytes && acceptsGzip(res.req.headers['accept-encoding'])) {
      const packed = zlib.gzipSync(payload, { level: payload.length > GZIP_FAST_ABOVE_BYTES ? 1 : 6 });
      if (packed.length < payload.length * 0.9) {
        payload = packed;
        headers['Content-Encoding'] = 'gzip';
      }
    }
  }
  headers['Content-Length'] = payload.length;
  res.writeHead(statusCode, headers);
  res.end(payload);
}

/** Decode a request body. The size limit is enforced while inflating, and CRC32/ISIZE are checked. */
function decodeRequestBody(buf, encoding, maxBodyBytes) {
  const coding = String(encoding || '').trim().toLowerCase();
  if (!coding || coding === 'identity') return buf;
  try {
    return zlib.gunzipSync(buf, { maxOutputLength: maxBodyBytes });
  } catch (err) {
    if (err && err.code === 'ERR_BUFFER_TOO_LARGE') throw new PayloadTooLargeError();
    throw new Error('Invalid gzip request body');
  }
}

function readBody(req, maxBodyBytes = DEFAULT_MAX_BODY_BYTES) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    let settled = false;

    const onData = (chunk) => {
      if (settled) return;
      total += chunk.length;
      if (total > maxBodyBytes) {
        settled = true;
        req.removeListener('data', onData);
        reject(new PayloadTooLargeError('Request body too large'));
        return;
      }
      chunks.push(chunk);
    };

    req.on('data', onData);
    req.on('end', () => {
      if (settled) return;
      settled = true;
      resolve(Buffer.concat(chunks));
    });
    req.on('error', (err) => {
      if (settled) return;
      settled = true;
      reject(err);
    });
  });
}

function drainRequestWithTimeout(req, timeoutMs = PAYLOAD_DRAIN_TIMEOUT_MS) {
  return new Promise((resolve) => {
    if (req.readableEnded || req.destroyed) {
      resolve();
      return;
    }
    let done = false;
    let timer = null;
    const finish = () => {
      if (done) return;
      done = true;
      if (timer) clearTimeout(timer);
      req.removeListener('end', finish);
      req.removeListener('close', finish);
      req.removeListener('error', finish);
      resolve();
    };
    timer = setTimeout(finish, timeoutMs);
    if (timer.unref) timer.unref();
    req.once('end', finish);
    req.once('close', finish);
    req.once('error', finish);
    try {
      req.resume();
    } catch {
      finish();
    }
  });
}

async function handleRpcMessage(msg, req, bridge) {
  if (!msg || typeof msg !== 'object' || Array.isArray(msg)) {
    return {
      jsonrpc: '2.0',
      id: null,
      error: { code: -32600, message: 'Invalid Request' },
    };
  }

  const hasId = Object.prototype.hasOwnProperty.call(msg, 'id') && msg.id !== undefined;
  const id = hasId ? msg.id : null;
  const method = msg.method;

  // Notifications have no id
  if (!hasId) {
    return null;
  }

  if (msg.jsonrpc !== '2.0' || typeof method !== 'string') {
    return {
      jsonrpc: '2.0',
      id,
      error: { code: -32600, message: 'Invalid Request' },
    };
  }

  if (method === 'ping') {
    return { jsonrpc: '2.0', id, result: {} };
  }

  if (method === 'initialize') {
    try {
      await bridge.ensureReady();
    } catch (err) {
      return {
        jsonrpc: '2.0',
        id,
        error: {
          code: -32603,
          message: `Bridge not ready: ${bridge._sanitize(err.message)}`,
          data: { executed: false, stage: 'bridge_init' },
        },
      };
    }
    return { jsonrpc: '2.0', id, result: bridge.buildInitializeResult() };
  }

  if (method === 'tools/list') {
    try {
      await bridge.ensureReady();
    } catch (err) {
      return {
        jsonrpc: '2.0',
        id,
        error: {
          code: -32603,
          message: `Bridge not ready: ${bridge._sanitize(err.message)}`,
          data: { executed: false, stage: 'bridge_init' },
        },
      };
    }
    return { jsonrpc: '2.0', id, result: { tools: bridge.tools } };
  }

  if (method === 'tools/call') {
    const params = msg.params && typeof msg.params === 'object' ? msg.params : {};
    const toolName = params.name;
    const rawArgs =
      params.arguments && typeof params.arguments === 'object' && !Array.isArray(params.arguments)
        ? params.arguments
        : {};

    if (typeof toolName !== 'string' || !toolName) {
      return {
        jsonrpc: '2.0',
        id,
        error: { code: -32602, message: 'Invalid params: missing tool name' },
      };
    }

    // Fail-closed wrong-PC guard (header and/or _expectedComputer)
    const headerExpected = String(req.headers['x-dkmt-expected-computer'] || '').trim();
    const argExpected = String(rawArgs._expectedComputer || '').trim();
    const actualPc = os.hostname();

    for (const expected of [headerExpected, argExpected]) {
      if (expected && !namesMatch(expected, actualPc)) {
        return {
          jsonrpc: '2.0',
          id,
          error: {
            code: -32003,
            message: `Wrong PC: expected ${expected}, actual ${actualPc}`,
            data: {
              code: 'WRONG_PC',
              actualPc,
              expectedPc: expected,
              executed: false,
            },
          },
        };
      }
    }

    if (toolName === 'list_devices') {
      try {
        await bridge.waitForReadyWithTimeout(HEALTH_RECOVERY_WAIT_MS);
      } catch {
        // Still report local PC info even if child is recovering
      }
      return {
        jsonrpc: '2.0',
        id,
        result: bridge.buildListDevicesResult(),
      };
    }

    try {
      const downstream = await bridge.callTool(toolName, rawArgs);
      if (downstream && Object.prototype.hasOwnProperty.call(downstream, 'error')) {
        return { jsonrpc: '2.0', id, error: downstream.error };
      }
      const resObj =
        downstream && downstream.result && typeof downstream.result === 'object' && !Array.isArray(downstream.result)
          ? { ...downstream.result, _dkmt: bridge.buildMeta() }
          : downstream
            ? downstream.result
            : { _dkmt: bridge.buildMeta() };
      return { jsonrpc: '2.0', id, result: resObj };
    } catch (err) {
      const executed = err instanceof BridgeCallError ? err.executed : 'unknown';
      const stage = err instanceof BridgeCallError ? err.stage : 'downstream_inflight';
      return {
        jsonrpc: '2.0',
        id,
        error: {
          code: -32603,
          message: `Tool bridge error: ${bridge._sanitize(err.message)}`,
          data: { executed, stage },
        },
      };
    }
  }

  return {
    jsonrpc: '2.0',
    id,
    error: { code: -32601, message: `Method not found: ${method}` },
  };
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const dcEntry = findDesktopCommanderEntry(opts.dcEntry);
  const startedAt = Date.now();
  const secretsToRedact = opts.secret ? [opts.secret] : [];
  const bridge = new DesktopCommanderBridge(dcEntry, opts.callTimeoutMs, secretsToRedact, opts.transportMode);
  gzipOptions.enabled = opts.compression;
  gzipOptions.minBytes = opts.gzipMinBytes;

  // Kick off initial handshake immediately on startup
  bridge.ensureReady().catch((err) => {
    process.stderr.write(`[dkmt-server] Initial DC handshake warning: ${bridge._sanitize(err.message)}\n`);
  });

  const server = http.createServer(async (req, res) => {
    try {
      // Host header (loopback + official *.devtunnels.ms) & Origin CSRF guards
      if (!isAllowedHostHeader(req.headers.host, opts.allowedHosts)) {
        sendJson(res, 403, { ok: false, executed: false, error: 'Forbidden host header' });
        return;
      }
      if (Object.prototype.hasOwnProperty.call(req.headers, 'origin') && req.headers.origin !== undefined) {
        sendJson(res, 403, { ok: false, executed: false, error: 'Cross-origin requests are forbidden' });
        return;
      }

      if (opts.secret) {
        const providedSecret = req.headers['x-dkmt-secret'];
        if (!timingSafeEqualSecret(providedSecret, opts.secret)) {
          sendJson(res, 401, { ok: false, executed: false, error: 'Unauthorized' });
          return;
        }
      }

      const urlObj = new URL(req.url || '/', 'http://127.0.0.1');
      const pathname = urlObj.pathname;

      if (req.method === 'GET' && pathname === '/health') {
        if (!bridge.ready) {
          await bridge.waitForReadyWithTimeout(HEALTH_RECOVERY_WAIT_MS);
        }
        const payload = {
          ok: true,
          pc: os.hostname(),
          transport: opts.transportMode,
          mcpReady: bridge.ready,
          dcVersion: bridge.dcVersion,
          toolsCount: bridge.tools.length,
          uptimeSec: Math.round((Date.now() - startedAt) / 1000),
        };
        if (!bridge.ready && bridge.lastError) {
          payload.lastError = bridge.lastError;
        }
        sendJson(res, 200, payload);
        return;
      }

      if (req.method === 'POST' && pathname === '/mcp') {
        if (!isJsonContentType(req.headers['content-type'])) {
          sendJson(res, 415, {
            jsonrpc: '2.0',
            id: null,
            executed: false,
            error: {
              code: -32600,
              message: 'Unsupported Media Type: Content-Type must be application/json',
              data: { executed: false },
            },
          });
          return;
        }

        const coding = String(req.headers['content-encoding'] || '').trim().toLowerCase();
        if (!['', 'identity', 'gzip', 'x-gzip'].includes(coding)) {
          sendJson(res, 415, {
            jsonrpc: '2.0',
            id: null,
            executed: false,
            error: { code: -32600, message: 'Unsupported Content-Encoding', data: { executed: false } },
          });
          return;
        }

        let rawBody;
        try {
          const wire = await readBody(req, opts.maxBodyBytes);
          rawBody = decodeRequestBody(wire, coding, opts.maxBodyBytes).toString('utf8');
        } catch (err) {
          if (err instanceof PayloadTooLargeError) {
            const drainPromise = drainRequestWithTimeout(req, PAYLOAD_DRAIN_TIMEOUT_MS);
            const flushPromise = new Promise((resolve) => {
              let settled = false;
              const done = () => {
                if (!settled) {
                  settled = true;
                  resolve();
                }
              };
              res.once('finish', done);
              res.once('close', done);
            });
            sendJson(
              res,
              413,
              {
                jsonrpc: '2.0',
                id: null,
                executed: false,
                error: {
                  code: -32600,
                  message: 'Request body too large',
                  data: { executed: false },
                },
              },
              { Connection: 'close' }
            );
            await Promise.all([flushPromise, drainPromise]);
            try {
              if (!req.destroyed) req.destroy();
            } catch {
              // ignore
            }
            return;
          }
          sendJson(res, 400, {
            jsonrpc: '2.0',
            id: null,
            executed: false,
            error: {
              code: -32600,
              message: `Failed to read request body: ${bridge._sanitize(err.message)}`,
              data: { executed: false },
            },
          });
          return;
        }

        let parsed;
        try {
          parsed = JSON.parse(rawBody);
        } catch {
          sendJson(res, 400, {
            jsonrpc: '2.0',
            id: null,
            executed: false,
            error: {
              code: -32700,
              message: 'Parse error',
              data: { executed: false },
            },
          });
          return;
        }

        if (Array.isArray(parsed)) {
          if (parsed.length === 0) {
            sendJson(res, 400, {
              jsonrpc: '2.0',
              id: null,
              executed: false,
              error: {
                code: -32600,
                message: 'Invalid Request',
                data: { executed: false },
              },
            });
            return;
          }
          const responses = [];
          for (const item of parsed) {
            const resp = await handleRpcMessage(item, req, bridge);
            if (resp !== null) responses.push(resp);
          }
          if (responses.length === 0) {
            res.writeHead(202, { 'X-DKMT-Actual-Computer': os.hostname() });
            res.end();
            return;
          }
          sendJson(res, 200, responses);
          return;
        }

        const resp = await handleRpcMessage(parsed, req, bridge);
        if (resp === null) {
          res.writeHead(202, { 'X-DKMT-Actual-Computer': os.hostname() });
          res.end();
          return;
        }
        sendJson(res, 200, resp);
        return;
      }

      sendJson(res, 404, { ok: false, executed: false, error: 'Not found' });
    } catch (err) {
      sendJson(res, 500, { ok: false, error: bridge._sanitize(err.message) });
    }
  });

  server.headersTimeout = HEADER_TIMEOUT_MS;
  server.maxConnections = MAX_CONNECTIONS;

  const shutdown = () => {
    bridge.close();
    server.close(() => process.exit(0));
    setTimeout(() => process.exit(0), 2000).unref();
  };

  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);

  server.listen(opts.port, '127.0.0.1', () => {
    const addr = server.address();
    const actualPort = typeof addr === 'object' && addr ? addr.port : opts.port;
    Object.assign(proofOptions, { secret: opts.secret, port: actualPort });
    console.log(
      JSON.stringify({
        ok: true,
        event: 'listening',
        host: '127.0.0.1',
        port: actualPort,
        pc: os.hostname(),
        transport: opts.transportMode,
      })
    );
  });
}

main().catch((err) => {
  process.stderr.write(`[dkmt-server] Fatal: ${sanitizeText(err.message)}\n`);
  process.exit(1);
});
