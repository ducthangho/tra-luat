#!/usr/bin/env node
/**
 * Optional lightweight MCP stdio router for dieu-khien-may-tinh 4.2.
 *
 * Reads config.json, devices.json and dkmt-devtunnels.json from ~/.dkmt (or DKMT_*_JSON),
 * exposes Desktop Commander-compatible tool schemas, and forwards calls directly to
 * the target device's MCP HTTP endpoint (devtunnel or direct) with strict exact-alias verification.
 *
 * Zero external dependencies (Node.js >= 22 ESM).
 */

import { execFile } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import https from 'node:https';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import tls from 'node:tls';
import zlib from 'node:zlib';
import { StringDecoder } from 'node:string_decoder';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const SKILL_DIR = path.resolve(SCRIPT_DIR, '..');
const HOME_DIR = os.homedir();
const CONFIG_DIR = (process.env.DKMT_CONFIG_DIR || '').trim() || path.join(HOME_DIR, '.dkmt');
const DEVICE_FILES = [
  path.join(CONFIG_DIR, 'devices.json'),
  path.join(SKILL_DIR, 'references', 'devices.json'),
  path.join(HOME_DIR, '.gemini', 'config', 'dkmt-devices.json'),
];
const TUNNEL_FILES = [
  path.join(CONFIG_DIR, 'dkmt-devtunnels.json'),
  path.join(HOME_DIR, '.gemini', 'config', 'dkmt-devtunnels.json'),
];
const RESERVED_ALIASES = new Set(['local', 'mcp', 'devices', 'tunnels', 'fallback_mcp', 'config', 'state', 'creds']);
const MIN_DIRECT_SECRET = 32;
const MASTER_KEY_VARS = ['DKMT_MASTER_KEY', 'TL_MASTER_KEY'];
const PROTOCOL_VERSION = '2025-06-18';
const SERVER_INFO = { name: 'dkmt-devtunnel', version: '4.2.0' };
const REQUEST_TIMEOUT_MS = Number(process.env.DKMT_CALL_TIMEOUT_MS || 65000);
const CONNECT_TIMEOUT_MS = Number(process.env.DKMT_CONNECT_TIMEOUT_MS || 4000);
const MAX_RESPONSE_BYTES = 16 * 1024 * 1024;
const MAX_PROXY_HEADER_BYTES = 64 * 1024;

const PRE_EXEC_HTTP_STATUSES = new Set([401, 403, 404, 405, 407, 429]);
const CLIENT_REQ_HTTP_STATUSES = new Set([400, 413, 415]);
const AMBIGUOUS_HTTP_STATUSES = new Set([408, 500, 502, 503, 504]);

const READ_ONLY_TOOLS = new Set([
  'list_devices',
  'get_config',
  'list_directory',
  'read_file',
  'read_multiple_files',
  'get_file_info',
  'list_sessions',
  'list_processes',
  'list_searches',
  'get_usage_stats',
  'get_recent_tool_calls',
]);

const DEVICE_ID_PROP = {
  type: 'string',
  description: 'Target device ID, exact configured alias (for example ASUS or Desktop), or exact computer name.',
};

const TOOL_SPECS = [
  {
    name: 'list_devices',
    description: 'List configured devices and devtunnel availability.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: [],
  },
  {
    name: 'get_config',
    description: 'Get Desktop Commander configuration on the target device.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: ['deviceId'],
  },
  {
    name: 'set_config_value',
    description: 'Set a specific configuration value by key on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      key: { type: 'string', description: 'Configuration key to update.' },
      value: { description: 'New configuration value.' },
    },
    required: ['deviceId', 'key', 'value'],
  },
  {
    name: 'list_directory',
    description: 'List directory contents on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'Directory path on the target device.' },
    },
    required: ['deviceId', 'path'],
  },
  {
    name: 'read_file',
    description: 'Read a file on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'File path on the target device.' },
      offset: { type: 'number', description: 'Optional start line offset (negative for tail).' },
      length: { type: 'number', description: 'Optional number of lines to read.' },
    },
    required: ['deviceId', 'path'],
  },
  {
    name: 'read_multiple_files',
    description: 'Read multiple files simultaneously on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      paths: { type: 'array', items: { type: 'string' }, description: 'Array of file paths on the target device.' },
    },
    required: ['deviceId', 'paths'],
  },
  {
    name: 'write_file',
    description: 'Write or append to a file on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'File path on the target device.' },
      content: { type: 'string', description: 'Content to write to the file.' },
      mode: { type: 'string', description: 'Write mode (rewrite or append).' },
    },
    required: ['deviceId', 'path', 'content'],
  },
  {
    name: 'write_pdf',
    description: 'Create a new PDF file or modify an existing PDF on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'PDF file path on the target device.' },
      content: { description: 'Markdown string or array of PDF page operations.' },
      outputPath: { type: 'string', description: 'Optional output path when modifying an existing PDF.' },
      options: { type: 'object', description: 'Optional PDF rendering options.' },
    },
    required: ['deviceId', 'path', 'content'],
  },
  {
    name: 'edit_block',
    description: 'Apply a targeted edit block to a text/DOCX file or range update to an Excel file on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      file_path: { type: 'string', description: 'Target file path on the remote device.' },
      old_string: { type: 'string', description: 'Exact text block to replace (text/DOCX mode).' },
      new_string: { type: 'string', description: 'Replacement text block (text/DOCX mode).' },
      expected_replacements: { type: 'number', description: 'Expected number of replacements (default 1).' },
      range: { type: 'string', description: 'Excel range in Sheet!A1:C10 format (Excel mode).' },
      content: { description: '2D array of cell values (Excel mode).' },
    },
    required: ['deviceId', 'file_path'],
  },
  {
    name: 'create_directory',
    description: 'Create a directory on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'Directory path to create.' },
    },
    required: ['deviceId', 'path'],
  },
  {
    name: 'move_file',
    description: 'Move or rename a file on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      source: { type: 'string', description: 'Source file or directory path.' },
      destination: { type: 'string', description: 'Destination file or directory path.' },
    },
    required: ['deviceId', 'source', 'destination'],
  },
  {
    name: 'get_file_info',
    description: 'Get file metadata on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'File or directory path.' },
    },
    required: ['deviceId', 'path'],
  },
  {
    name: 'start_process',
    description: 'Start a process on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      command: { type: 'string', description: 'Command to execute.' },
      timeout_ms: { type: 'number', description: 'Optional wait timeout in milliseconds.' },
      shell: { type: 'string', description: 'Optional shell executable.' },
      verbose_timing: { type: 'boolean', description: 'Optional detailed timing output.' },
    },
    required: ['deviceId', 'command'],
  },
  {
    name: 'read_process_output',
    description: 'Read output from a running process session.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      pid: { type: 'number', description: 'Process ID returned by start_process.' },
      offset: { type: 'number', description: 'Optional line offset (0 for new, negative for tail).' },
      length: { type: 'number', description: 'Optional maximum lines to read.' },
      timeout_ms: { type: 'number', description: 'Optional read timeout in milliseconds.' },
      verbose_timing: { type: 'boolean', description: 'Optional detailed timing output.' },
    },
    required: ['deviceId', 'pid'],
  },
  {
    name: 'interact_with_process',
    description: 'Send input to an interactive process session.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      pid: { type: 'number', description: 'Process ID returned by start_process.' },
      input: { type: 'string', description: 'Input text to send to the process.' },
      timeout_ms: { type: 'number', description: 'Optional wait timeout in milliseconds.' },
      wait_for_prompt: { type: 'boolean', description: 'Wait for prompt before returning.' },
      verbose_timing: { type: 'boolean', description: 'Optional detailed timing output.' },
    },
    required: ['deviceId', 'pid', 'input'],
  },
  {
    name: 'force_terminate',
    description: 'Force terminate a process session by PID.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      pid: { type: 'number', description: 'Process ID to terminate.' },
    },
    required: ['deviceId', 'pid'],
  },
  {
    name: 'list_sessions',
    description: 'List active terminal sessions created by start_process on the target device.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: ['deviceId'],
  },
  {
    name: 'list_processes',
    description: 'List running OS processes on the target device.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: ['deviceId'],
  },
  {
    name: 'kill_process',
    description: 'Terminate a running OS process by PID on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      pid: { type: 'number', description: 'OS Process ID to terminate.' },
    },
    required: ['deviceId', 'pid'],
  },
  {
    name: 'start_search',
    description: 'Start a file or content search session.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      path: { type: 'string', description: 'Root directory to search.' },
      pattern: { type: 'string', description: 'Search pattern.' },
      searchType: { type: 'string', enum: ['files', 'content'], description: 'Search files or content.' },
      filePattern: { type: 'string', description: 'Optional file glob filter.' },
      ignoreCase: { type: 'boolean', description: 'Case-insensitive search.' },
      literalSearch: { type: 'boolean', description: 'Exact literal matching.' },
      maxResults: { type: 'number', description: 'Maximum results.' },
      includeHidden: { type: 'boolean', description: 'Include hidden files.' },
      earlyTermination: { type: 'boolean', description: 'Stop early on exact match.' },
      contextLines: { type: 'number', description: 'Context lines for content search.' },
      timeout_ms: { type: 'number', description: 'Optional wait timeout in milliseconds.' },
    },
    required: ['deviceId', 'path', 'pattern'],
  },
  {
    name: 'get_more_search_results',
    description: 'Fetch more results from an active search session.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      sessionId: { type: 'string', description: 'Search session ID.' },
      offset: { type: 'number', description: 'Result start index (negative for tail).' },
      length: { type: 'number', description: 'Maximum results to read.' },
    },
    required: ['deviceId', 'sessionId'],
  },
  {
    name: 'stop_search',
    description: 'Stop an active search session.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      sessionId: { type: 'string', description: 'Search session ID.' },
    },
    required: ['deviceId', 'sessionId'],
  },
  {
    name: 'list_searches',
    description: 'List active search sessions on the target device.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: ['deviceId'],
  },
  {
    name: 'get_usage_stats',
    description: 'Get Desktop Commander usage statistics on the target device.',
    properties: { deviceId: DEVICE_ID_PROP },
    required: ['deviceId'],
  },
  {
    name: 'get_recent_tool_calls',
    description: 'Get recent Desktop Commander tool call history on the target device.',
    properties: {
      deviceId: DEVICE_ID_PROP,
      maxResults: { type: 'number', description: 'Maximum number of calls to return.' },
      toolName: { type: 'string', description: 'Optional filter by tool name.' },
      since: { type: 'string', description: 'Optional ISO timestamp filter.' },
    },
    required: ['deviceId'],
  },
];

// The host's file guard; Remote Desktop Commander knows neither of its arguments.
const GUARDED_TOOLS = new Set(['write_file', 'edit_block', 'write_pdf', 'move_file']);
const NO_GUARD = 'Remote Desktop Commander không có khóa: không so băm, không lưu bản cũ';
for (const spec of TOOL_SPECS) {
  const guarded = GUARDED_TOOLS.has(spec.name);
  const expected = { type: 'string', description: 'SHA-256 the target file must have now; when it differs nothing is written' };
  const want = { type: 'boolean', description: 'Also report the SHA-256 of a file above 10 MB' };
  if (guarded) spec.properties = { ...spec.properties, expected_sha256: expected };
  if (guarded || spec.name === 'read_file') spec.properties = { ...spec.properties, want_sha256: want };
}

/** Hash and warnings of the host as a block of their own, next to the tool's text. */
function withGuardNotes(result) {
  const meta = (result && result._dkmt) || {};
  const notes = [...(meta.sha256 ? [`sha256: ${meta.sha256}`] : []), ...(Array.isArray(meta.warnings) ? meta.warnings : [])];
  if (!notes.length || !Array.isArray(result.content)) return result;
  const text = notes.map((n) => `[dkmt] ${n}`).join('\n');
  return { ...result, content: [...result.content, { type: 'text', text }] };
}

const TOOLS = TOOL_SPECS.map((spec) => ({
  name: spec.name,
  description: spec.description,
  inputSchema: {
    type: 'object',
    properties: spec.properties,
    additionalProperties: true,
    required: spec.required,
  },
}));

/**
 * Strict NDJSON line splitter using StringDecoder('utf8').
 * Splits ONLY on '\n' (stripping trailing '\r'), NEVER on U+2028/U+2029.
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

function hasControlChars(value) {
  return /[\x00-\x1f\x7f]/.test(String(value || ''));
}

function assertNoControlChars(value, label) {
  if (value && hasControlChars(value)) {
    throw new Error(`Control character forbidden in ${label}`);
  }
}

/** A setting that can never work: nothing was sent, and waiting for the computer does not help. */
class ConfigError extends Error {
  dkmtStage = 'pre_exec';
}

function assertHeaderSafeAscii(value, label) {
  if (!value) return;
  const str = String(value);
  for (let i = 0; i < str.length; i += 1) {
    const code = str.charCodeAt(i);
    if (code < 0x20 || code > 0x7e) {
      throw new ConfigError(`Invalid non-ASCII or control character in ${label}`);
    }
  }
}

function isLoopbackHost(hostname) {
  if (!hostname) return false;
  const h = String(hostname).trim().replace(/^\[|\]$/g, '').toLowerCase();
  if (h === 'localhost') return true;
  if (h === '::1') return true;
  if (net.isIPv4(h) && h.startsWith('127.')) return true;
  return false;
}

function validateEndpointUrl(url, label) {
  if (!url) return '';
  assertHeaderSafeAscii(url, label);
  let parsed;
  try {
    parsed = new URL(url);
  } catch {
    throw new ConfigError(`Invalid ${label} URL`);
  }
  if ((parsed.protocol !== 'http:' && parsed.protocol !== 'https:') || !parsed.hostname) {
    throw new ConfigError(`Invalid ${label} URL scheme or host`);
  }
  if (parsed.protocol === 'http:' && !isLoopbackHost(parsed.hostname)) {
    throw new ConfigError(`Remote ${label} must use https://`);
  }
  return url.replace(/\/+$/, '');
}

function looksLikeNonPathConfig(value) {
  if (value.startsWith('\ufeff')) return true;
  if (/[\r\n\x00{}\[\]"']/.test(value)) return true;
  const raw = value.trim();
  if (!raw) return true;
  if (raw.includes('://')) return true;
  if (/(?<!^[A-Za-z]):(?![\\/])/.test(raw)) return true;
  return false;
}

/**
 * Minimal strict JSON parser checker to reject duplicate keys (and case-insensitive
 * duplicate keys inside top-level tunnels.devices) before JSON.parse collapses them.
 */
function assertNoDuplicateJsonKeys(text, configLabel, checkDevicesCaseDups) {
  let i = 0;
  const n = text.length;

  function skipWs() {
    while (i < n && (text[i] === ' ' || text[i] === '\t' || text[i] === '\r' || text[i] === '\n')) {
      i += 1;
    }
  }

  function parseString() {
    const start = i;
    i += 1; // opening quote
    while (i < n) {
      const ch = text[i];
      if (ch === '\\') {
        i += 2;
        continue;
      }
      if (ch === '"') {
        i += 1;
        return JSON.parse(text.slice(start, i));
      }
      i += 1;
    }
    throw new Error(`Invalid JSON syntax in ${configLabel}`);
  }

  function parseValue(depth, isTopDevicesObj) {
    skipWs();
    if (i >= n) throw new Error(`Invalid JSON syntax in ${configLabel}`);
    const ch = text[i];
    if (ch === '{') {
      parseObject(depth, isTopDevicesObj);
    } else if (ch === '[') {
      i += 1;
      skipWs();
      if (text[i] === ']') {
        i += 1;
        return;
      }
      while (i < n) {
        parseValue(depth + 1, false);
        skipWs();
        if (text[i] === ',') {
          i += 1;
          continue;
        }
        if (text[i] === ']') {
          i += 1;
          return;
        }
        throw new Error(`Invalid JSON syntax in ${configLabel}`);
      }
    } else if (ch === '"') {
      parseString();
    } else {
      // number / true / false / null
      while (i < n && !',]} \t\r\n'.includes(text[i])) {
        i += 1;
      }
    }
  }

  function parseObject(depth, isTopDevicesObj) {
    i += 1; // '{'
    skipWs();
    if (text[i] === '}') {
      i += 1;
      return;
    }
    const seenExact = new Set();
    const seenLower = isTopDevicesObj ? new Set() : null;
    while (i < n) {
      skipWs();
      if (text[i] !== '"') throw new Error(`Invalid JSON syntax in ${configLabel}`);
      const key = parseString();
      if (seenExact.has(key)) {
        throw new Error(`Duplicate key in ${configLabel}`);
      }
      seenExact.add(key);
      if (seenLower) {
        const norm = String(key).trim().toLowerCase();
        if (!norm) throw new Error(`Empty device alias in ${configLabel}`);
        if (seenLower.has(norm)) {
          throw new Error(`Duplicate device alias (case-insensitive) in ${configLabel}`);
        }
        seenLower.add(norm);
      }
      skipWs();
      if (text[i] !== ':') throw new Error(`Invalid JSON syntax in ${configLabel}`);
      i += 1;
      const childIsDevices = Boolean(checkDevicesCaseDups && depth === 0 && key === 'devices');
      parseValue(depth + 1, childIsDevices);
      skipWs();
      if (text[i] === ',') {
        i += 1;
        continue;
      }
      if (text[i] === '}') {
        i += 1;
        return;
      }
      throw new Error(`Invalid JSON syntax in ${configLabel}`);
    }
  }

  parseValue(0, false);
}

function parseJsonStrict(text, configLabel, checkDevicesCaseDups = false) {
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new Error(`Invalid JSON syntax in ${configLabel}`);
  }
  assertNoDuplicateJsonKeys(text, configLabel, checkDevicesCaseDups);
  return parsed;
}

function loadJsonSource(source, configLabel = 'config', { isFilePath = false, checkDevicesCaseDups = false } = {}) {
  if (!source) return null;
  const str = String(source);

  if (isFilePath) {
    let text;
    try {
      text = fs.readFileSync(str, 'utf8');
    } catch {
      throw new Error(`Config file not found or unreadable (${configLabel})`);
    }
    if (text.startsWith('\ufeff')) {
      text = text.slice(1);
    }
    return parseJsonStrict(text, configLabel, checkDevicesCaseDups);
  }

  if (str.startsWith('\ufeff')) {
    throw new Error(`Invalid JSON syntax in ${configLabel}`);
  }

  const raw = str.trim();
  if (raw.startsWith('{') || raw.startsWith('[')) {
    return parseJsonStrict(raw, configLabel, checkDevicesCaseDups);
  }

  if (looksLikeNonPathConfig(str)) {
    throw new Error(`Invalid JSON syntax in ${configLabel}`);
  }

  const expanded = raw.startsWith('~') ? path.join(os.homedir(), raw.slice(1)) : raw;
  let text;
  try {
    text = fs.readFileSync(expanded, 'utf8');
  } catch {
    throw new Error(`Config file not found or unreadable (${configLabel})`);
  }
  if (text.startsWith('\ufeff')) {
    text = text.slice(1);
  }
  return parseJsonStrict(text, configLabel, checkDevicesCaseDups);
}

const DEFAULT_PROXY = Object.freeze({
  mode: 'auto',
  url: '',
  noProxy: [],
  connectTimeoutMs: 800,
  cooldownSec: 45,
});
const DEFAULT_APP_CONFIG = Object.freeze({ proxy: DEFAULT_PROXY, deviceProxy: new Map(), compression: true, cloudBundle: {} });
let appConfig = DEFAULT_APP_CONFIG;

function configSection(obj, key) {
  const val = obj[key];
  if (val === undefined || val === null) return {};
  if (typeof val !== 'object' || Array.isArray(val)) {
    throw new Error(`Invalid config.json: ${key} must be an object`);
  }
  return val;
}

function parseProxySettings(obj, base) {
  const bad = (why) => new Error(`Invalid config.json: ${why}`);
  const has = (key) => obj[key] !== undefined && obj[key] !== null;
  const integer = (key, low, high) => {
    if (!has(key)) return base[key];
    if (!Number.isInteger(obj[key]) || obj[key] < low || obj[key] > high) {
      throw bad(`${key} must be an integer from ${low} to ${high}`);
    }
    return obj[key];
  };
  const mode = has('mode') ? String(obj.mode).trim().toLowerCase() : base.mode;
  if (!['auto', 'direct', 'manual'].includes(mode)) throw bad('proxy.mode must be auto, direct or manual');
  if (has('url') && typeof obj.url !== 'string') throw bad('url must be a string');
  if (has('noProxy') && !(Array.isArray(obj.noProxy) && obj.noProxy.every((x) => typeof x === 'string'))) {
    throw bad('noProxy must be an array of strings');
  }
  if (has('useSystemProxy') && typeof obj.useSystemProxy !== 'boolean') {
    throw bad('proxy.useSystemProxy must be true or false');
  }
  return {
    mode,
    url: has('url') ? obj.url.trim() : base.url,
    noProxy: has('noProxy') ? obj.noProxy : base.noProxy,
    connectTimeoutMs: integer('connectTimeoutMs', 50, 60000),
    cooldownSec: integer('cooldownSec', 0, 3600),
  };
}

/** Read config.json. No file means defaults; an invalid file is a configuration error. */
function loadAppConfig() {
  let raw;
  if ((process.env.DKMT_CONFIG_JSON || '').trim()) {
    raw = loadJsonSource(process.env.DKMT_CONFIG_JSON, 'config.json');
  } else {
    const file = path.join(CONFIG_DIR, 'config.json');
    if (!fs.existsSync(file)) return DEFAULT_APP_CONFIG;
    raw = loadJsonSource(file, 'config.json', { isFilePath: true });
  }
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Invalid config.json: top level must be an object');
  }
  if (raw.version !== undefined && raw.version !== 1) {
    throw new Error('Invalid config.json: unsupported version');
  }
  const proxy = parseProxySettings(configSection(raw, 'proxy'), DEFAULT_PROXY);
  const deviceProxy = new Map();
  const devices = configSection(raw, 'devices');
  for (const alias of Object.keys(devices)) {
    const entry = configSection(devices, alias);
    if (entry.proxy) deviceProxy.set(alias.trim().toLowerCase(), parseProxySettings(configSection(entry, 'proxy'), proxy));
  }
  const compression = configSection(raw, 'compression').mode;
  if (![undefined, null, 'auto', 'off'].includes(compression)) {
    throw new Error('Invalid config.json: compression.mode must be auto or off');
  }
  const cloudBundle = configSection(raw, 'cloudBundle');
  if (['url', 'gdriveFileId', 'file'].some((k) => typeof (cloudBundle[k] ?? '') !== 'string')) {
    throw new Error('Invalid config.json: cloudBundle entries must be strings');
  }
  return { proxy, deviceProxy, compression: compression !== 'off', cloudBundle };
}

/** Equal ignoring case, or one side is the 15-character NetBIOS cut of the other's DNS name. */
function namesMatch(a, b) {
  const [short, long] = [a.trim().toLowerCase(), b.trim().toLowerCase()].sort((x, y) => x.length - y.length);
  if (!short) return false;
  return short === long || (short.length === 15 && long.length > 15 && long.startsWith(short));
}

const isDirect = (tun) => Boolean(tun) && tun.transportMode === 'direct';
const isConfigured = (tun) => Boolean(tun && tun.url && (isDirect(tun) ? tun.localSecret : tun.token));
const transportLabel = (tun) => (isDirect(tun) ? 'direct' : 'devtunnel');

function assertAliasAllowed(alias) {
  if (RESERVED_ALIASES.has(alias.toLowerCase())) {
    throw new Error(`Reserved device alias not allowed: ${alias.toLowerCase()}`);
  }
}

function appendUrlAndHost(list, rawUrl) {
  const val = String(rawUrl || '').trim();
  if (!val) return;
  list.push(val);
  try {
    const parsed = new URL(val);
    const host = String(parsed.hostname || '').trim();
    if (host && !isLoopbackHost(host)) {
      list.push(host);
    }
  } catch {
    // ignore invalid URL
  }
}

function collectSecrets(devices, tunnels, globalFallbackUrl = '', globalFallbackToken = '') {
  const list = MASTER_KEY_VARS.map((k) => (process.env[k] || '').trim());
  appendUrlAndHost(list, process.env.DKMT_CREDS_URL);
  appendUrlAndHost(list, appConfig.cloudBundle.url);
  if (globalFallbackToken) list.push(globalFallbackToken);
  appendUrlAndHost(list, globalFallbackUrl);
  for (const d of devices || []) {
    if (d && d.deviceId) list.push(String(d.deviceId));
  }
  if (tunnels) {
    for (const t of tunnels.values()) {
      for (const field of ['token', 'localSecret', 'fallbackMcpToken']) {
        if (t && t[field]) list.push(String(t[field]));
      }
      for (const urlField of ['url', 'fallbackMcpUrl']) {
        if (t && t[urlField]) appendUrlAndHost(list, t[urlField]);
      }
    }
  }
  const proxies = ['HTTPS_PROXY', 'https_proxy', 'HTTP_PROXY', 'http_proxy'].map((k) => process.env[k] || '');
  proxies.push(appConfig.proxy.url, ...[...appConfig.deviceProxy.values()].map((p) => p.url));
  for (const raw of proxies.map((p) => p.trim()).filter(Boolean)) {
    list.push(raw);
    const rest = raw.split('://').pop();
    const at = rest.lastIndexOf('@');
    if (at > 0) {
      const userinfo = rest.slice(0, at);
      list.push(userinfo, userinfo.slice(userinfo.indexOf(':') + 1));
    }
  }
  return [...new Set(list.filter((s) => typeof s === 'string' && s.length >= 4))].sort(
    (a, b) => b.length - a.length
  );
}

function sanitizeText(text, secrets = []) {
  let out = String(text || '').replace(/[\r\n]+/g, ' ').trim();
  const sorted = [...new Set((secrets || []).filter((s) => typeof s === 'string' && s.length >= 4))].sort(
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

function sanitizeObj(obj, secrets = []) {
  if (typeof obj === 'string') return sanitizeText(obj, secrets);
  if (Array.isArray(obj)) return obj.map((item) => sanitizeObj(item, secrets));
  if (obj && typeof obj === 'object') {
    const out = {};
    for (const [k, v] of Object.entries(obj)) {
      out[k] = sanitizeObj(v, secrets);
    }
    return out;
  }
  return obj;
}

function loadDevices() {
  const candidates = [];
  if (process.env.DKMT_DEVICES_JSON) {
    candidates.push({ value: process.env.DKMT_DEVICES_JSON, isFilePath: false });
  } else {
    const found = DEVICE_FILES.find((f) => fs.existsSync(f));
    if (found) candidates.push({ value: found, isFilePath: true });
  }
  if (candidates.length === 0) return { devices: [], hasDevicesSource: false };

  const raw = loadJsonSource(candidates[0].value, 'devices config', {
    isFilePath: candidates[0].isFilePath,
  });
  return { devices: parseDevices(raw), hasDevicesSource: true };
}

/** Validate a devices document. */
function parseDevices(raw) {
  let items;
  let idOptional = false;
  if (Array.isArray(raw)) {
    items = raw;
  } else if (raw && typeof raw === 'object' && Array.isArray(raw.devices)) {
    items = raw.devices;
    if (![undefined, 1, 2].includes(raw.version)) throw new Error('Unsupported devices JSON version');
    idOptional = raw.version === 2;
  } else {
    throw new Error('Invalid devices JSON format');
  }

  const devices = [];
  const seenAlias = new Set();
  const seenName = new Set();
  const seenId = new Set();

  for (const entry of items) {
    if (!entry || typeof entry !== 'object' || Array.isArray(entry)) {
      throw new Error('Invalid device entry');
    }
    const alias = String(entry.alias || '').trim();
    const name = String(entry.name || '').trim();
    const deviceId = String(entry.deviceId || '').trim();
    if (idOptional && (!alias || !name)) {
      throw new Error('Device entry missing alias or name');
    }
    if (!idOptional && (!alias || !name || !deviceId)) {
      throw new Error('Device entry missing alias, name, or deviceId');
    }
    assertAliasAllowed(alias);
    if (!['', 'anydesk', 'crd', 'ultraviewer'].includes(String(entry.preferredGui || '').trim().toLowerCase())) {
      throw new Error('preferredGui must be anydesk, crd or ultraviewer');
    }
    assertNoControlChars(alias, 'device alias');
    assertNoControlChars(name, 'device name');
    assertNoControlChars(deviceId, 'deviceId');
    const ak = alias.toLowerCase();
    const nk = name.toLowerCase();
    const ik = deviceId.toLowerCase();
    if (seenAlias.has(ak) || seenName.has(nk) || (ik && seenId.has(ik))) {
      throw new Error('Duplicate alias, name, or deviceId in devices config');
    }
    seenAlias.add(ak);
    seenName.add(nk);
    seenId.add(ik);
    devices.push({ alias, name, deviceId });
  }

  return devices;
}

function loadTunnels(devices) {
  let raw = {};
  let sourceFilePath = '';
  if (process.env.DKMT_TUNNELS_JSON) {
    const rawEnv = process.env.DKMT_TUNNELS_JSON;
    const asPath = !looksLikeNonPathConfig(rawEnv) && fs.existsSync(rawEnv);
    raw = loadJsonSource(rawEnv, 'tunnels config', {
      isFilePath: asPath,
      checkDevicesCaseDups: true,
    });
    if (asPath) sourceFilePath = path.resolve(rawEnv);
  } else {
    const found = TUNNEL_FILES.find((f) => fs.existsSync(f));
    if (found) {
      raw = loadJsonSource(found, 'tunnels config', { isFilePath: true, checkDevicesCaseDups: true });
      sourceFilePath = path.resolve(found);
    }
  }
  return parseTunnels(raw, sourceFilePath, devices, process.env);
}

/** Validate a tunnels document and merge the `DKMT_<ALIAS>_*` variables of `env` into it. */
function parseTunnels(raw, sourceFilePath, devices, env) {
  if (raw === null || raw === undefined) raw = {};
  if (typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Invalid tunnels JSON format');
  }

  const globalFallbackUrl = validateEndpointUrl(String(raw.fallbackMcpUrl || '').trim(), 'fallbackMcpUrl');
  const globalFallbackToken = String(raw.fallbackMcpToken || '').trim();
  assertHeaderSafeAscii(globalFallbackToken, 'fallbackMcpToken');

  if (raw.devices !== undefined && raw.devices !== null && (typeof raw.devices !== 'object' || Array.isArray(raw.devices))) {
    throw new Error('Invalid tunnels JSON format');
  }

  const byAlias = new Map();
  const rawDevices = raw.devices && typeof raw.devices === 'object' ? raw.devices : {};
  for (const [k, v] of Object.entries(rawDevices)) {
    const alias = String(k).trim();
    if (!alias) {
      throw new Error('Empty device alias in tunnels config');
    }
    if (!v || typeof v !== 'object' || Array.isArray(v)) {
      throw new Error('Invalid tunnel entry in tunnels config');
    }
    const aliasL = alias.toLowerCase();
    if (byAlias.has(aliasL)) {
      throw new Error('Duplicate device alias (case-insensitive) in tunnels config');
    }
    assertAliasAllowed(alias);
    const transportMode = String(v.transportMode || 'devtunnel').trim().toLowerCase();
    if (!['devtunnel', 'direct'].includes(transportMode)) {
      throw new Error('transportMode must be devtunnel or direct');
    }
    const name = String(v.name || '').trim();
    const url = validateEndpointUrl(String(v.url || '').trim(), 'tunnel url');
    const token = String(v.token || '').trim();
    const localSecret = String(v.localSecret || '').trim();
    const fallbackMcpUrl = validateEndpointUrl(String(v.fallbackMcpUrl || '').trim(), 'device fallbackMcpUrl');
    const fallbackMcpToken = String(v.fallbackMcpToken || '').trim();
    const tunnelId = String(v.tunnelId || '').trim();
    assertNoControlChars(name, 'tunnel device name');
    assertHeaderSafeAscii(token, 'tunnel token');
    assertHeaderSafeAscii(localSecret, 'localSecret');
    assertHeaderSafeAscii(fallbackMcpToken, 'device fallbackMcpToken');
    assertNoControlChars(tunnelId, 'tunnelId');

    const cachedTok = REFRESHED_TOKENS_BY_ALIAS.get(aliasL);
    byAlias.set(aliasL, {
      alias,
      name,
      url,
      // Only the exact token it superseded is replaced, so one written to the file later wins.
      token: cachedTok && cachedTok.url === url && cachedTok.old === token ? cachedTok.token : token,
      localSecret,
      fallbackMcpUrl,
      fallbackMcpToken,
      tunnelId,
      transportMode,
      _sourceFile: sourceFilePath,
    });
  }

  const aliases = new Set(byAlias.keys());
  for (const d of devices) aliases.add(d.alias.toLowerCase());
  for (const key of Object.keys(env)) {
    for (const suffix of ['_URL', '_NAME']) {
      if (key.startsWith('DKMT_') && key.endsWith(suffix)) {
        const mid = key.slice('DKMT_'.length, -suffix.length);
        if (mid && !RESERVED_ALIASES.has(mid.toLowerCase())) {
          aliases.add(mid.toLowerCase());
        }
      }
    }
  }
  for (const aliasL of aliases) {
    const prefix = `DKMT_${aliasL.toUpperCase()}_`;
    const envUrlRaw = (env[prefix + 'URL'] || '').trim();
    const envTok = (env[prefix + 'TOKEN'] || '').trim();
    const envSec = (env[prefix + 'SECRET'] || '').trim();
    const envName = (env[prefix + 'NAME'] || '').trim();
    if (envUrlRaw || envTok || envSec || envName) {
      const cur = byAlias.get(aliasL) || {
        alias: aliasL.toUpperCase(),
        name: '',
        url: '',
        token: '',
        localSecret: '',
        fallbackMcpUrl: '',
        fallbackMcpToken: '',
      };
      if (envUrlRaw) cur.url = validateEndpointUrl(envUrlRaw, 'tunnel url');
      if (envTok) {
        assertHeaderSafeAscii(envTok, 'tunnel token');
        cur.token = envTok;
      }
      if (envSec) {
        assertHeaderSafeAscii(envSec, 'localSecret');
        cur.localSecret = envSec;
      }
      if (envName) {
        assertNoControlChars(envName, 'tunnel device name');
        cur.name = envName;
      }
      byAlias.set(aliasL, cur);
    }
  }

  // Reject duplicate computer names (case-insensitive) across distinct aliases in tunnels config
  const seenTunnelNames = new Set();
  for (const entry of byAlias.values()) {
    const normName = String(entry.name || '').trim().toLowerCase();
    if (normName) {
      if (seenTunnelNames.has(normName)) {
        throw new Error('Duplicate device name (case-insensitive) in tunnels config');
      }
      seenTunnelNames.add(normName);
    }
    if (isDirect(entry) && (!entry.url || entry.localSecret.length < MIN_DIRECT_SECRET)) {
      throw new Error(
        `Direct transport for ${entry.alias} requires url and a localSecret of at least ${MIN_DIRECT_SECRET} characters`
      );
    }
  }

  return { tunnels: byAlias, globalFallbackUrl, globalFallbackToken };
}

function resolveDevice(target, devices, tunnels, hasDevicesSource = true) {
  const needle = String(target || '').trim().toLowerCase();
  if (!needle) throw new Error('Missing deviceId (exact alias or computer name)');
  const matches = devices.filter(
    (d) =>
      d.alias.toLowerCase() === needle ||
      d.name.toLowerCase() === needle ||
      d.deviceId.toLowerCase() === needle
  );
  if (matches.length === 1) {
    const matched = matches[0];
    const tun = tunnels.get(matched.alias.toLowerCase());
    if (tun && tun.name && tun.name.toLowerCase() !== matched.name.toLowerCase()) {
      throw new Error(
        `Device name mismatch between devices config and tunnels config for ${matched.alias}`
      );
    }
    return matched;
  }
  if (matches.length > 1) throw new Error('Ambiguous device match');
  if (!hasDevicesSource) {
    const tMatches = [...tunnels.values()].filter(
      (t) => t.alias.toLowerCase() === needle || (t.name && t.name.toLowerCase() === needle)
    );
    if (tMatches.length === 1) {
      if (!tMatches[0].name) {
        throw new Error(`Tunnel entry for ${tMatches[0].alias} missing computer name`);
      }
      return { alias: tMatches[0].alias, name: tMatches[0].name, deviceId: '' };
    }
    if (tMatches.length > 1) throw new Error('Ambiguous device match');
  }
  throw new Error('Unknown device target (exact alias or configured name required)');
}

function bypassEntryMatches(rawEntry, hostL, port) {
  const entry = rawEntry.trim().toLowerCase();
  if (!entry) return false;
  if (entry === '*') return true;
  let entryHost = entry;
  let entryPort = null;
  if (entry.startsWith('[')) {
    const end = entry.indexOf(']');
    if (end !== -1) {
      entryHost = entry.slice(1, end);
      const rest = entry.slice(end + 1);
      if (/^:\d+$/.test(rest)) entryPort = Number(rest.slice(1));
    }
  } else if (entry.split(':').length === 2) {
    const [hPart, pPart] = entry.split(':');
    if (/^\d+$/.test(pPart)) {
      entryHost = hPart;
      entryPort = Number(pPart);
    }
  }
  if (entryPort !== null && entryPort !== port) return false;
  if (entryHost.includes('*')) {
    const pattern = entryHost.split('*').map((s) => s.replace(/[.+?^${}()|[\]\\]/g, '\\$&')).join('.*');
    return new RegExp(`^${pattern}$`).test(hostL);
  }
  const bare = entryHost.replace(/^\./, '');
  return hostL === bare || hostL.endsWith(`.${bare}`);
}

/** Reject a proxy URL that can never work. The message never contains any part of the URL. */
function parseProxyUrl(raw) {
  const text = String(raw).trim();
  let parsed;
  try {
    assertHeaderSafeAscii(text, 'proxy URL');
    parsed = new URL(text.includes('://') ? text : `http://${text}`);
  } catch {
    throw new ConfigError('Invalid proxy URL');
  }
  if (
    parsed.protocol !== 'http:' ||
    !parsed.hostname ||
    text.includes('#') ||
    parsed.search ||
    !['', '/'].includes(parsed.pathname) ||
    parsed.port === '0'
  ) {
    throw new ConfigError('Invalid proxy URL (only plain http://host:port proxy supported)');
  }
  return parsed;
}

/**
 * Pick the proxy for a target: { url, mayGoDirect, settings }, url null meaning direct.
 * Loopback never uses a proxy. WinINET is not read here; dkmt-router and dc-router.py do that.
 */
function chooseProxy(parsedUrl, port, alias) {
  const settings = appConfig.deviceProxy.get(String(alias || '').toLowerCase()) || appConfig.proxy;
  const direct = { url: null, mayGoDirect: true, settings };
  const hostL = parsedUrl.hostname.replace(/^\[|\]$/g, '').toLowerCase();
  if (isLoopbackHost(hostL) || settings.mode === 'direct') return direct;
  if (settings.noProxy.some((e) => bypassEntryMatches(e, hostL, port))) return direct;
  if (settings.mode === 'manual') {
    if (!settings.url) throw new ConfigError('proxy.mode is manual but proxy.url is empty');
    parseProxyUrl(settings.url);
    return { url: settings.url, mayGoDirect: false, settings };
  }
  const envBypass = process.env.NO_PROXY || process.env.no_proxy || '';
  if (envBypass.split(',').some((e) => bypassEntryMatches(e, hostL, port))) return direct;
  const keys = ['HTTPS_PROXY', 'https_proxy', 'HTTP_PROXY', 'http_proxy'].slice(parsedUrl.protocol === 'https:' ? 0 : 2);
  const url = settings.url || keys.map((k) => (process.env[k] || '').trim()).find(Boolean);
  if (!url) return direct;
  parseProxyUrl(url);
  return { url, mayGoDirect: true, settings };
}

/** Dead proxies rest for a while: key -> { until, period }. */
const PROXY_COOLDOWN = new Map();
const MAX_COOLDOWN_MS = 300000;

function markProxyDead(url, settings) {
  const previous = PROXY_COOLDOWN.get(url);
  const period = Math.min(MAX_COOLDOWN_MS, previous ? previous.period * 2 : settings.cooldownSec * 1000);
  if (period > 0) PROXY_COOLDOWN.set(url, { until: Date.now() + period, period });
}

function preExecError(message, extra = {}) {
  return Object.assign(new Error(message), { dkmtStage: 'pre_exec', ...extra });
}

function connectTls(targetHost, targetPort, timeoutMs) {
  return new Promise((resolve, reject) => {
    const servername = net.isIP(targetHost) ? undefined : targetHost;
    const sock = tls.connect({ host: targetHost, port: targetPort, servername });
    const timer = setTimeout(() => sock.destroy(preExecError('devtunnel_connect_timeout')), Math.max(50, timeoutMs));
    sock.once('error', (err) => {
      clearTimeout(timer);
      reject(Object.assign(err, { dkmtStage: 'pre_exec' }));
    });
    sock.once('secureConnect', () => {
      clearTimeout(timer);
      resolve(sock);
    });
  });
}

/**
 * TLS socket through the proxy. In auto mode a proxy that cannot be reached is skipped; an answer
 * such as 403 or 407 is policy and is never bypassed.
 */
async function openViaRoute(route, targetHost, targetPort, connectTimeoutMs) {
  try {
    const sock = await openHttpsViaConnectProxy(route, targetHost, targetPort, connectTimeoutMs);
    PROXY_COOLDOWN.delete(route.url);
    return sock;
  } catch (err) {
    if (!err.dkmtProxyUnreachable || !route.mayGoDirect) throw err;
    markProxyDead(route.url, route.settings);
    return connectTls(targetHost, targetPort, connectTimeoutMs);
  }
}

function openHttpsViaConnectProxy(route, targetHost, targetPort, connectTimeoutMs) {
  return new Promise((resolve, reject) => {
    const pParsed = parseProxyUrl(route.url);
    // Decoded before the socket opens, so a URIError cannot crash the process.
    let proxyAuthHeader = '';
    if (pParsed.username) {
      try {
        const user = decodeURIComponent(pParsed.username);
        const pass = decodeURIComponent(pParsed.password || '');
        proxyAuthHeader = `Proxy-Authorization: Basic ${Buffer.from(`${user}:${pass}`, 'utf8').toString('base64')}`;
      } catch {
        reject(new ConfigError('Invalid proxy credentials encoding'));
        return;
      }
    }

    const connectTarget = targetHost.includes(':') ? `[${targetHost}]:${targetPort}` : `${targetHost}:${targetPort}`;
    const deadlineMs = Date.now() + connectTimeoutMs;
    const unreachable = (why) => preExecError(`proxy_unreachable: ${why}`, { dkmtProxyUnreachable: true });
    let settled = false;
    let answered = false;
    let timer = null;
    const sock = net.connect({ host: pParsed.hostname.replace(/^\[|\]$/g, ''), port: Number(pParsed.port || 80) });

    const fail = (err) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      sock.destroy();
      reject(err);
    };
    const failNetwork = (why) => fail(answered ? preExecError(why) : unreachable(why));
    const arm = (ms, why) => {
      clearTimeout(timer);
      timer = setTimeout(() => failNetwork(why), Math.max(50, ms));
    };
    const onError = (err) => failNetwork(err.code || err.message);
    const onClose = () => failNetwork('Proxy closed connection during CONNECT');

    arm(Math.min(route.settings.connectTimeoutMs, connectTimeoutMs), 'Proxy connect timeout');
    sock.on('error', onError);
    sock.once('close', onClose);
    sock.once('connect', () => {
      arm(deadlineMs - Date.now(), 'Proxy CONNECT timeout');
      const headers = [`CONNECT ${connectTarget} HTTP/1.1`, `Host: ${connectTarget}`];
      if (proxyAuthHeader) headers.push(proxyAuthHeader);
      sock.write(`${headers.join('\r\n')}\r\n\r\n`);
    });

    let buf = Buffer.alloc(0);
    const onData = (chunk) => {
      answered = true;
      buf = Buffer.concat([buf, chunk]);
      if (buf.length > MAX_PROXY_HEADER_BYTES) {
        fail(preExecError('Proxy CONNECT response header too large'));
        return;
      }
      const headerEnd = buf.indexOf('\r\n\r\n');
      if (headerEnd === -1) return;
      sock.removeListener('data', onData);
      const code = buf.subarray(0, headerEnd).toString('latin1').split('\r\n')[0].split(' ')[1];
      if (code !== '200') {
        fail(preExecError(`proxy_connect_http_${/^\d{3}$/.test(code || '') ? code : 'unknown'}`));
        return;
      }
      const tlsSock = tls.connect({ socket: sock, servername: net.isIP(targetHost) ? undefined : targetHost });
      tlsSock.once('error', (err) => fail(preExecError(err.code || err.message)));
      tlsSock.once('secureConnect', () => {
        if (settled) {
          tlsSock.destroy();
          return;
        }
        settled = true;
        clearTimeout(timer);
        sock.removeListener('error', onError);
        sock.removeListener('close', onClose);
        resolve(tlsSock);
      });
    };
    sock.on('data', onData);
  });
}

/** Decode a response body. The size limit is enforced while inflating. */
function decodeBody(buf, encoding, limit) {
  const coding = String(encoding || '').trim().toLowerCase();
  if (!coding || coding === 'identity') return buf;
  if (coding !== 'gzip' && coding !== 'x-gzip') throw new Error('unsupported_content_encoding');
  try {
    return zlib.gunzipSync(buf, { maxOutputLength: limit });
  } catch (err) {
    throw new Error(err && err.code === 'ERR_BUFFER_TOO_LARGE' ? 'response_body_too_large' : 'invalid_gzip_response');
  }
}

const SHARED_HTTP_KEEPALIVE_AGENT = new http.Agent({
  keepAlive: true,
  maxSockets: 8,
  keepAliveMsecs: 15000,
  scheduling: 'lifo',
});
const SHARED_HTTPS_KEEPALIVE_AGENT = new https.Agent({
  keepAlive: true,
  maxSockets: 8,
  keepAliveMsecs: 15000,
  scheduling: 'lifo',
});
const PROXY_TUNNEL_AGENTS = new Map();

function getOrCreateProxyKeepAliveAgent(route, targetHost, targetPort) {
  const key = `${route.url}|${route.mayGoDirect}|${targetHost}:${targetPort}`;
  let agent = PROXY_TUNNEL_AGENTS.get(key);
  if (agent) return agent;
  agent = new https.Agent({
    keepAlive: true,
    maxSockets: 4,
    keepAliveMsecs: 15000,
    scheduling: 'lifo',
  });
  agent.createConnection = (opts, cb) => {
    const cTimeout = Number(opts && opts._dkmtConnectTimeoutMs) || CONNECT_TIMEOUT_MS;
    openViaRoute(route, targetHost, targetPort, cTimeout)
      .then((tlsSock) => cb(null, tlsSock))
      .catch((err) => cb(err));
  };
  PROXY_TUNNEL_AGENTS.set(key, agent);
  return agent;
}

function isMatchingRpcResponse(obj, expectedRpcId) {
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return false;
  if (Object.prototype.hasOwnProperty.call(obj, 'method')) return false;
  if (
    !Object.prototype.hasOwnProperty.call(obj, 'result') &&
    !Object.prototype.hasOwnProperty.call(obj, 'error')
  ) {
    return false;
  }
  if (expectedRpcId === undefined || expectedRpcId === null) return true;
  return obj.id === expectedRpcId;
}

function httpRequestOnce(
  method,
  url,
  headers,
  body,
  timeoutMs = REQUEST_TIMEOUT_MS,
  connectTimeoutMs = CONNECT_TIMEOUT_MS,
  expectedRpcId = null,
  forceFresh = false,
  alias = '',
  binaryLimit = 0,
  hello = false
) {
  // With `binaryLimit`, `body` of the answer is a Buffer of at most that many bytes.
  // `hello` opens a new connection, keeps it for the next request, and counts `timeoutMs` from then on.
  const maxBytes = binaryLimit || MAX_RESPONSE_BYTES;
  validateEndpointUrl(url, 'endpoint');
  const parsed = new URL(url);
  const port = Number(parsed.port || (parsed.protocol === 'https:' ? 443 : 80));
  const targetHost = parsed.hostname.replace(/^\[|\]$/g, '');
  const reqPath = `${parsed.pathname || '/'}${parsed.search || ''}`;
  const isHttps = parsed.protocol === 'https:';
  const route = chooseProxy(parsed, port, alias);
  const resting = PROXY_COOLDOWN.get(route.url);
  const useProxy = isHttps && route.url && !(route.mayGoDirect && resting && resting.until > Date.now());
  // The time a dead proxy may cost does not count against the caller's budget.
  const spare = useProxy ? route.settings.connectTimeoutMs : 0;
  const deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare;
  const connectDeadlineMs = Math.min(deadlineMs, Date.now() + connectTimeoutMs);

  return new Promise((resolve, reject) => {
    let phase = 'pre_exec';
    let settled = false;
    let totalTimer = null;
    let connectTimer = null;
    let reusedPooledSocket = false;
    let gotResponse = false;
    const respHeaders = {};

    const clearTimers = () => {
      if (totalTimer) {
        clearTimeout(totalTimer);
        totalTimer = null;
      }
      if (connectTimer) {
        clearTimeout(connectTimer);
        connectTimer = null;
      }
    };

    const finishErr = (err, overridePhase) => {
      if (settled) return;
      settled = true;
      clearTimers();
      const stage = (err && err.dkmtStage) || overridePhase || phase;
      reject(
        Object.assign(err, {
          dkmtStage: stage,
          dkmtReusedSocket: reusedPooledSocket,
          dkmtGotResponse: gotResponse,
          dkmtHeaders: respHeaders,
        })
      );
    };

    const transport = isHttps ? https : http;
    const reqOpts = {
      hostname: targetHost,
      port,
      path: reqPath,
      method,
      headers: { Connection: forceFresh ? 'close' : 'keep-alive', ...headers },
      _dkmtConnectTimeoutMs: Math.max(50, connectDeadlineMs - Date.now()),
    };
    if (body !== undefined && body !== null) {
      reqOpts.headers['Content-Length'] = String(Buffer.byteLength(body, 'utf8'));
    }

    const attachRequest = (agentVal) => {
      reqOpts.agent = agentVal;
      if (hello) {
        for (const [name, idle] of Object.entries(agentVal.freeSockets)) {
          if (name.startsWith(`${targetHost}:${port}:`)) idle.forEach((sock) => sock.destroy());
        }
      }
      const send = (onAnswer) => {
        const { maxSockets } = agentVal;
        if (hello) agentVal.maxSockets = Infinity; // do not queue behind commands that are still running
        try {
          return transport.request(reqOpts, onAnswer);
        } finally {
          if (hello) agentVal.maxSockets = maxSockets;
        }
      };
      const req = send((res) => {
        gotResponse = true;
        if (connectTimer) {
          clearTimeout(connectTimer);
          connectTimer = null;
        }
        for (const [k, v] of Object.entries(res.headers || {})) {
          respHeaders[k.toLowerCase()] = Array.isArray(v) ? v.join(', ') : String(v || '');
        }
        const mediaType = String(respHeaders['content-type'] || '').split(';')[0].trim().toLowerCase();
        const statusCode = res.statusCode || 0;

        if (
          mediaType === 'text/event-stream' &&
          statusCode >= 200 &&
          statusCode < 300 &&
          expectedRpcId !== null &&
          expectedRpcId !== undefined &&
          !respHeaders['content-encoding']
        ) {
          const splitter = new LineSplitter();
          let dataLines = [];
          let total = 0;

          const flushEvent = () => {
            if (dataLines.length === 0) return null;
            const payloadStr = dataLines.join('\n').trim();
            dataLines = [];
            if (!payloadStr || payloadStr === '[DONE]') return null;
            let obj;
            try {
              obj = JSON.parse(payloadStr);
            } catch {
              return null;
            }
            if (isMatchingRpcResponse(obj, expectedRpcId)) {
              return obj;
            }
            return null;
          };

          const processLine = (line) => {
            if (!line) return flushEvent();
            if (line.startsWith(':')) return null;
            if (line.startsWith('data:')) {
              let val = line.slice(5);
              if (val.startsWith(' ')) val = val.slice(1);
              dataLines.push(val);
            }
            return null;
          };

          const finishSseMatch = (obj) => {
            if (settled) return;
            settled = true;
            clearTimers();
            respHeaders['content-type'] = 'application/json; charset=utf-8';
            try {
              res.destroy();
            } catch {
              // ignore
            }
            try {
              req.destroy();
            } catch {
              // ignore
            }
            resolve({
              status: statusCode,
              headers: respHeaders,
              body: JSON.stringify(obj),
            });
          };

          const onSseLine = (line) => {
            if (settled) return;
            const matched = processLine(line);
            if (matched) finishSseMatch(matched);
          };
          res.on('data', (chunk) => {
            if (settled) return;
            total += chunk.length;
            if (total > MAX_RESPONSE_BYTES) {
              req.destroy();
              finishErr(new Error('response_body_too_large'), 'post_send');
              return;
            }
            splitter.push(chunk, onSseLine);
          });
          res.on('end', () => {
            if (settled) return;
            splitter.flush(onSseLine);
            if (settled) return;
            const finalMatch = flushEvent();
            if (finalMatch) {
              finishSseMatch(finalMatch);
              return;
            }
            finishErr(new Error('Empty or invalid SSE payload'), 'post_send');
          });
          res.on('error', (err) => finishErr(err, 'post_send'));
          return;
        }

        const chunks = [];
        let total = 0;
        res.on('data', (chunk) => {
          total += chunk.length;
          if (total > maxBytes) {
            req.destroy();
            finishErr(new Error('response_body_too_large'), 'post_send');
            return;
          }
          chunks.push(chunk);
        });
        res.on('end', () => {
          if (settled) return;
          let body;
          try {
            body = decodeBody(Buffer.concat(chunks), respHeaders['content-encoding'], maxBytes);
            if (!binaryLimit) body = body.toString('utf8');
          } catch (err) {
            finishErr(err, 'post_send');
            return;
          }
          settled = true;
          clearTimers();
          resolve({ status: statusCode, headers: respHeaders, body });
        });
        res.on('error', (err) => finishErr(err, 'post_send'));
      });

      const limitTotal = (ms) => {
        clearTimeout(totalTimer);
        totalTimer = setTimeout(() => {
          req.destroy();
          finishErr(new Error('devtunnel_timeout'), phase);
        }, ms);
      };
      limitTotal(Math.max(50, deadlineMs - Date.now()));

      req.on('socket', (sock) => {
        reusedPooledSocket = Boolean(req.reusedSocket);
        if (sock.connecting) {
          const cRem = Math.max(50, connectDeadlineMs - Date.now());
          connectTimer = setTimeout(() => {
            if (!settled && phase === 'pre_exec') {
              req.destroy();
              finishErr(new Error('devtunnel_connect_timeout'), 'pre_exec');
            }
          }, cRem);
          const onConnected = () => {
            if (connectTimer) {
              clearTimeout(connectTimer);
              connectTimer = null;
            }
          };
          sock.once('connect', () => {
            if (!isHttps) {
              onConnected();
              if (hello) limitTotal(timeoutMs);
              if (method.toUpperCase() === 'POST') {
                phase = 'post_send';
              }
            }
          });
          sock.once('secureConnect', () => {
            onConnected();
            if (hello) limitTotal(timeoutMs);
            if (method.toUpperCase() === 'POST') {
              phase = 'post_send';
            }
          });
          sock.once('error', onConnected);
        } else if (hello) { // already connected through the proxy
          limitTotal(timeoutMs);
        } else if (method.toUpperCase() === 'POST') {
          // Reused Keep-Alive socket or freshly established HTTPS proxy tunnel socket
          phase = 'post_send';
        }
      });

      req.on('error', (err) => finishErr(err, phase));

      if (body !== undefined && body !== null) {
        req.write(body, 'utf8');
      }
      req.end();
    };

    if (useProxy) {
      if (forceFresh) {
        openViaRoute(route, targetHost, port, connectTimeoutMs)
          .then((tlsSock) => {
            const oneShotAgent = new https.Agent({ keepAlive: false });
            oneShotAgent.createConnection = () => tlsSock;
            attachRequest(oneShotAgent);
          })
          .catch((err) => finishErr(err, 'pre_exec'));
      } else {
        attachRequest(getOrCreateProxyKeepAliveAgent(route, targetHost, port));
      }
    } else if (forceFresh) {
      attachRequest(false);
    } else {
      attachRequest(isHttps ? SHARED_HTTPS_KEEPALIVE_AGENT : SHARED_HTTP_KEEPALIVE_AGENT);
    }
  });
}

async function httpRequest(
  method,
  url,
  headers,
  body,
  timeoutMs = REQUEST_TIMEOUT_MS,
  connectTimeoutMs = CONNECT_TIMEOUT_MS,
  expectedRpcId = null,
  allowStaleSocketRetry = false,
  alias = '',
  hello = false
) {
  try {
    return await httpRequestOnce(
      method,
      url,
      headers,
      body,
      timeoutMs,
      connectTimeoutMs,
      expectedRpcId,
      false,
      alias,
      0,
      hello
    );
  } catch (err) {
    const canRetryStale =
      (method.toUpperCase() === 'GET' || allowStaleSocketRetry) &&
      err &&
      err.dkmtReusedSocket === true &&
      !err.dkmtGotResponse;
    if (!canRetryStale) {
      throw err;
    }
    return httpRequestOnce(
      method,
      url,
      headers,
      body,
      timeoutMs,
      connectTimeoutMs,
      expectedRpcId,
      true,
      alias
    );
  }
}

/** JSON object of a response body, or the matching JSON-RPC message of an event stream, or null. */
function parseBodyObject(text, contentType, expectedRpcId = 1) {
  try {
    const obj = JSON.parse(text);
    return obj && typeof obj === 'object' && !Array.isArray(obj) ? obj : null;
  } catch {
    // Not one JSON document: maybe an event stream.
  }
  const mediaType = String(contentType || '').split(';')[0].trim().toLowerCase();
  if (mediaType === 'text/event-stream') {
    let dataLines = [];
    const flush = () => {
      if (dataLines.length === 0) return null;
      const payloadStr = dataLines.join('\n').trim();
      dataLines = [];
      if (!payloadStr || payloadStr === '[DONE]') return null;
      let obj;
      try {
        obj = JSON.parse(payloadStr);
      } catch {
        return null;
      }
      if (isMatchingRpcResponse(obj, expectedRpcId)) {
        return obj;
      }
      return null;
    };
    for (const rawLine of text.split('\n')) {
      const line = rawLine.endsWith('\r') ? rawLine.slice(0, -1) : rawLine;
      if (!line) {
        const found = flush();
        if (found) return found;
        continue;
      }
      if (line.startsWith(':')) continue;
      if (line.startsWith('data:')) {
        let val = line.slice(5);
        if (val.startsWith(' ')) val = val.slice(1);
        dataLines.push(val);
      }
    }
    return flush();
  }
  return null;
}

function parseExecutedFalse(obj) {
  if (!obj) return { executedFalse: false, message: '' };
  const errObj = obj.error && typeof obj.error === 'object' ? obj.error : null;
  const errData = errObj && errObj.data && typeof errObj.data === 'object' ? errObj.data : null;
  const message = errObj && errObj.message ? String(errObj.message) : typeof obj.error === 'string' ? obj.error : '';
  const executedFalse = obj.executed === false || Boolean(errData && errData.executed === false);
  return { executedFalse, message };
}

function buildHeaders(tunnel, expectedPc) {
  const headers = { Accept: 'application/json, text/event-stream' };
  if (appConfig.compression) headers['Accept-Encoding'] = 'gzip';
  if (!isDirect(tunnel)) {
    headers['X-Tunnel-Authorization'] = `tunnel ${tunnel.token}`;
    headers['X-Tunnel-Skip-AntiPhishing-Page'] = 'true';
  }
  if (tunnel.localSecret) headers['X-DKMT-Secret'] = tunnel.localSecret;
  // Non-ASCII names cannot travel in a header; `_expectedComputer` in the body still carries them.
  if (expectedPc && /^[\x20-\x7e]+$/.test(expectedPc)) headers['X-DKMT-Expected-Computer'] = expectedPc;
  return headers;
}

/** Another computer answered: stop, nothing more is sent anywhere. */
class WrongPcError extends Error {}

const HEARD_FOR_MS = 25_000;
const HELLO_LIMIT_MS = 5000;
// When each computer last answered by name. A computer that lost an answer is forgotten, and an
// answer to a request that began before that does not bring it back: hence the counter.
const HEARD = new Map();

function heardFrom(device, url) {
  const key = `${url.replace(/\/(health|mcp)$/, '')} ${device.name.toLowerCase()}`;
  if (!HEARD.has(key)) HEARD.set(key, { losses: 0, at: -Infinity });
  return HEARD.get(key);
}

// Ask for the computer's name unless it answered lately: the relay takes connections, and answers, for
// a computer that is off. While the tool is not sent, it did not run. True when a 401 renewed the token.
async function sayHello(device, tunnel, limitMs, secrets) {
  const url = `${tunnel.url}/health`;
  if (performance.now() - heardFrom(device, url).at <= HEARD_FOR_MS) return false;
  const ask = () =>
    askHost(device, 'GET', url, buildHeaders(tunnel), null, limitMs, CONNECT_TIMEOUT_MS, null, false, device.alias, true);
  const off = (why) => preExecError(`host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng; ${why}`);
  const notThere = (err) => Promise.reject(err instanceof WrongPcError || err instanceof ConfigError ? err : off(err.message));
  let res = await ask().catch(notThere);
  const renewed = relayRefusedToken(res) && (await tryAutoRefreshTunnelToken(tunnel, secrets));
  if (renewed) res = await ask().catch(notThere);
  if (res.pc) return renewed;
  throw res.status === 401 ? preExecError('http_401') : off(`http_${res.status} without a computer name`);
}

/** 401 from the relay itself, not from the host behind it: the connect token was refused. */
const relayRefusedToken = (res) => res.status === 401 && !res.pc;

/**
 * `httpRequest` to a computer, with `body` parsed to an object or null, plus the name it gave as `pc`.
 * The only place that checks who answered: it looks at every status and body, and at the headers of
 * an answer whose body never arrived.
 */
async function askHost(device, method, url, ...rest) {
  const heard = heardFrom(device, url);
  const began = heard.losses;
  let pc = '';
  try {
    const res = await askHostOnce(device, method, url, ...rest);
    pc = res.body && res.pc;
    return res;
  } finally {
    if (!pc) Object.assign(heard, { losses: heard.losses + 1, at: -Infinity });
    else if (heard.losses === began) heard.at = performance.now();
  }
}

async function askHostOnce(device, method, url, headers, ...rest) {
  const check = (respHeaders, body) => {
    const top = body || {};
    const err = top.error || {};
    const places = [top, err, err.data || {}, (top.result && top.result._dkmt) || {}];
    const names = String(respHeaders['x-dkmt-actual-computer'] || '')
      .split(',')
      .concat(...places.map((p) => [p.pc, p.actualPc]))
      .filter((n) => typeof n === 'string' && n.trim())
      .map((n) => n.trim());
    const other = names.find((n) => !namesMatch(n, device.name));
    if (other) throw new WrongPcError(`Wrong PC: expected ${device.name}, actual ${other}`);
    if (places.some((p) => ['-32003', 'WRONG_PC'].includes(String(p.code).toUpperCase()))) {
      throw new WrongPcError(String(err.message || 'Wrong PC'));
    }
    return names[0] || '';
  };
  let res;
  try {
    res = await httpRequest(method, url, headers, ...rest);
  } catch (err) {
    check((err && err.dkmtHeaders) || {}, null);
    throw err;
  }
  const body = parseBodyObject(res.body, res.headers['content-type'] || '', 1);
  return { ...res, body, pc: check(res.headers, body) };
}

const REFRESHED_TOKENS_BY_ALIAS = new Map();
const DEVTUNNEL_URL_ID_RE = /^https:\/\/([a-z0-9][a-z0-9-]*)-\d+\.([a-z0-9]+)\.devtunnels\.ms(?:\/|$)/i;
const DEVTUNNEL_TID_RE = /^[a-z0-9][a-z0-9-]*\.[a-z0-9]+$/i;

function extractTunnelIdForRefresh(tun) {
  if (!tun || isDirect(tun)) return '';
  const explicit = String(tun.tunnelId || '').trim();
  if (explicit && DEVTUNNEL_TID_RE.test(explicit)) return explicit.toLowerCase();
  const m = DEVTUNNEL_URL_ID_RE.exec(String(tun.url || '').trim());
  if (m) return `${m[1].toLowerCase()}.${m[2].toLowerCase()}`;
  return '';
}

function jwtIsExpiring(token, marginSec = 120) {
  const parts = String(token || '').split('.');
  if (parts.length < 2) return false;
  let b64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
  while (b64.length % 4 !== 0) b64 += '=';
  try {
    const obj = JSON.parse(Buffer.from(b64, 'base64').toString('utf8'));
    if (obj && typeof obj.exp === 'number') {
      return obj.exp <= Math.floor(Date.now() / 1000) + marginSec;
    }
  } catch {
    return false;
  }
  return false;
}

function findDevTunnelCli() {
  const exeName = process.platform === 'win32' ? 'devtunnel.exe' : 'devtunnel';
  const localBin = path.join(os.homedir(), '.local', 'bin', exeName);
  if (fs.existsSync(localBin)) return localBin;
  const pathDirs = String(process.env.PATH || '').split(path.delimiter);
  for (const dir of pathDirs) {
    if (!dir) continue;
    const candidate = path.join(dir, exeName);
    if (fs.existsSync(candidate)) return candidate;
  }
  return '';
}

function isStale(file) {
  try {
    return Date.now() - fs.statSync(file).mtimeMs > 15000;
  } catch {
    return false;
  }
}

function ownsLock(lockFile, code) {
  try {
    return fs.readFileSync(lockFile, 'utf8') === code;
  } catch {
    return false;
  }
}

/** Remove `<file>.lock` only while holding `<file>.lock.gd`; false when the guard is taken. */
function removeLock(lockFile, mayRemove) {
  try {
    fs.closeSync(fs.openSync(`${lockFile}.gd`, 'wx'));
  } catch {
    return false;
  }
  try {
    if (mayRemove()) fs.rmSync(lockFile, { force: true });
  } finally {
    fs.rmSync(`${lockFile}.gd`, { force: true });
  }
  return true;
}

const pause20 = () => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 20);

function releaseLock(lockFile, code) {
  for (let i = 0; i < 50 && !removeLock(lockFile, () => ownsLock(lockFile, code)); i += 1) pause20();
}

/** Create `<file>.lock` with a random owner code, like the other routers. '' when it stays taken. */
function acquireLock(lockFile) {
  const code = crypto.randomBytes(16).toString('hex');
  for (let i = 0; i < 100; i += 1) {
    try {
      fs.writeFileSync(lockFile, code, { flag: 'wx' });
      return code;
    } catch (err) {
      if (err.code !== 'EEXIST' && err.code !== 'EPERM') return '';
      if (isStale(lockFile)) removeLock(lockFile, () => isStale(lockFile));
      pause20();
    }
  }
  if (isStale(`${lockFile}.gd`)) console.error(`[dkmt] leftover lock guard, delete it by hand: ${lockFile}.gd`);
  return '';
}

function persistRefreshedTokenToFile(sourceFile, alias, newToken) {
  if (!sourceFile || !fs.existsSync(sourceFile)) return;
  const lockFile = `${sourceFile}.lock`;
  const code = acquireLock(lockFile);
  if (!code) return;
  let tmpFile = '';
  try {
    let rawText = fs.readFileSync(sourceFile, 'utf8');
    if (rawText.startsWith('\ufeff')) rawText = rawText.slice(1);
    const parsed = JSON.parse(rawText);
    if (!parsed || typeof parsed !== 'object' || !parsed.devices || typeof parsed.devices !== 'object') return;
    let updated = false;
    for (const [k, v] of Object.entries(parsed.devices)) {
      if (String(k).trim().toLowerCase() === alias.toLowerCase() && v && typeof v === 'object') {
        v.token = newToken;
        updated = true;
        break;
      }
    }
    if (!updated) return;
    tmpFile = `${sourceFile}.tmp-${process.pid}-${Date.now()}`;
    const mode = fs.statSync(sourceFile).mode & 0o777;
    fs.writeFileSync(tmpFile, `${JSON.stringify(parsed, null, 2)}\n`, { encoding: 'utf8', mode });
    if (ownsLock(lockFile, code)) fs.renameSync(tmpFile, sourceFile);
  } catch {
    // ignore persistence errors on read-only paths
  } finally {
    if (tmpFile) fs.rmSync(tmpFile, { force: true });
    releaseLock(lockFile, code);
  }
}

const SIGNER = "$s = Get-AuthenticodeSignature -LiteralPath $env:DKMT_EXE; [Console]::Write([string]$s.Status + '|'); if ($s.SignerCertificate) { [Console]::Write($s.SignerCertificate.GetNameInfo('SimpleName', $false)) }";
function run(exe, args, options, done) { try { execFile(exe, args, { windowsHide: true, encoding: 'utf8', ...options }, done).stdin?.end(); } catch (err) { done(err, ''); } }

/** Why devtunnel.exe may not be started, or ''. The host checks the same; other systems have no such signature. */
function notFromMicrosoft(exe) {
  if (process.platform !== 'win32') return Promise.resolve('');
  const shell = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'WindowsPowerShell', 'v1.0', 'powershell.exe');
  const env = Object.fromEntries(Object.entries(process.env).filter(([name]) => name.toUpperCase() !== 'PSMODULEPATH'));
  return new Promise((resolve) => run(shell, ['-NoProfile', '-NonInteractive', '-Command', SIGNER], { timeout: 20000, env: { ...env, DKMT_EXE: exe } }, (err, stdout) => {
    if (err) { resolve(`its signature could not be checked (${err.code ?? err.signal ?? 'error'})`); return; }
    const said = String(stdout || '').replace(/[\r\n]+$/, '');
    resolve(said === 'Valid|Microsoft Corporation' ? '' : said && !said.startsWith('|') ? `it has no valid signature of Microsoft Corporation (${said.slice(0, 80)})` : 'its signature could not be checked');
  }));
}

/** Fresh connect token from the local devtunnel CLI, or '' when that is not possible. */
async function mintConnectToken(tun) {
  const tid = extractTunnelIdForRefresh(tun), exe = tid ? findDevTunnelCli() : '';
  if (!exe) return '';
  const why = await notFromMicrosoft(exe);
  if (why) {
    try { if (process.stderr && !process.stderr.listenerCount?.('error')) process.stderr.on?.('error', () => {}); process.stderr?.write?.(`[dkmt] ${exe}: ${why}; it is not asked for a new token\n`); } catch {}
    return '';
  }
  return new Promise((resolve) => {
    run(exe, ['token', tid, '--scopes', 'connect', '--json'], { timeout: 8000 }, (err, stdout) => {
        try {
          if (err) throw err;
          const obj = JSON.parse(stdout.slice(stdout.indexOf('{')));
          const token = String(obj.token || obj.accessToken || '').trim();
          assertHeaderSafeAscii(token, 'refreshed tunnel token');
          resolve(token);
        } catch {
          resolve('');
        }
      });
  });
}

/** Replace a refused or expiring connect token: local devtunnel CLI first, then the cloud bundle. */
async function tryAutoRefreshTunnelToken(tun, secrets = null) {
  if (!tun || isDirect(tun) || process.env.DKMT_DISABLE_TOKEN_AUTOREFRESH === '1') return false;
  let sourceFile = tun._sourceFile || '';
  let bundle = null;
  let newTok = await mintConnectToken(tun);
  if (!newTok || newTok === tun.token) {
    bundle = await bundleWithFreshToken(tun);
    if (!bundle) return false;
    newTok = bundle.tunnels.get(tun.alias.toLowerCase()).token;
    if (!commitCloudRefresh(bundle, sourceFile, tun.alias || '', newTok)) return false;
  }
  const key = String(tun.alias || '').toLowerCase();
  const prev = REFRESHED_TOKENS_BY_ALIAS.get(key);
  const old = prev && prev.url === tun.url && prev.token === tun.token ? prev.old : tun.token;
  tun.token = newTok;
  REFRESHED_TOKENS_BY_ALIAS.set(key, { url: tun.url, old, token: newTok });
  if (Array.isArray(secrets) && !secrets.includes(newTok)) secrets.push(newTok);
  if (!bundle) persistRefreshedTokenToFile(sourceFile, tun.alias || '', newTok);
  return true;
}

// -- cloud credential bundle --------------------------------------------------------------------------
//
// An encrypted GWSC1 file that fills an empty ~/.dkmt and supplies rotated connect tokens on machines
// without the devtunnel CLI. Inactive, without any network traffic, unless both a master key and a
// bundle location are configured.

const GWSC1_MAGIC = Buffer.from('GWSC1');
const CLOUD_MAX_BYTES = 1048576;
const CLOUD_REQUEST_TIMEOUT_MS = 8000;
const CLOUD_TOTAL_TIMEOUT_MS = 15000;
const CLOUD_REUSE_MS = 15000;
const CLOUD_POINTER = 'references/cloud-bundle.json';
const GIT_REFUSAL =
  'Refusing to materialize cloud credentials inside a Git repository; set DKMT_CONFIG_DIR outside Git';

/** No usable bundle was downloaded. Routing carries on without it. */
class CloudUnavailable extends Error {}

function gwsc1Keys(masterKey, salt) {
  const dk = crypto.pbkdf2Sync(Buffer.from(masterKey, 'utf8'), salt, 200000, 64, 'sha256');
  return [dk.subarray(0, 32), dk.subarray(32)];
}

const hmacSha256 = (key, data) => crypto.createHmac('sha256', key).update(data).digest();

function gwsc1Xor(data, encKey, nonce) {
  const out = Buffer.from(data);
  const msg = Buffer.concat([nonce, Buffer.alloc(8)]);
  for (let off = 0; off < out.length; off += 32) {
    msg.writeBigUInt64BE(BigInt(off / 32), 16);
    const block = hmacSha256(encKey, msg);
    for (let i = 0; i < 32 && off + i < out.length; i += 1) out[off + i] ^= block[i];
  }
  return out;
}

/** `salt` and `nonce` are random unless a test fixes them. */
export function gwsc1Encrypt(plaintext, masterKey, salt = crypto.randomBytes(16), nonce = crypto.randomBytes(16)) {
  const [encKey, macKey] = gwsc1Keys(masterKey, salt);
  const body = Buffer.concat([GWSC1_MAGIC, salt, nonce, gwsc1Xor(plaintext, encKey, nonce)]);
  return Buffer.concat([body, hmacSha256(macKey, body)]);
}

/** Plaintext, only after the tag was verified. Errors carry no detail about the content. */
export function gwsc1Decrypt(blob, masterKey) {
  if (blob.length < 69 || blob.length > CLOUD_MAX_BYTES || !blob.subarray(0, 5).equals(GWSC1_MAGIC)) {
    throw new Error('Cannot decrypt cloud bundle: not a valid GWSC1 blob');
  }
  const body = blob.subarray(0, -32);
  const [encKey, macKey] = gwsc1Keys(masterKey, body.subarray(5, 21));
  if (!crypto.timingSafeEqual(blob.subarray(-32), hmacSha256(macKey, body))) {
    throw new Error('Cannot decrypt cloud bundle: wrong master key or corrupted data');
  }
  return gwsc1Xor(body.subarray(37), encKey, body.subarray(21, 37));
}

function cloudMasterKey() {
  if (process.env.DKMT_DISABLE_CLOUD_CREDS === '1') return '';
  const own = (process.env.DKMT_MASTER_KEY || '').trim();
  if (own) return own;
  if (process.env.DKMT_ALLOW_TL_MASTER_KEY === '1') {
    return (process.env.TL_MASTER_KEY || '').trim();
  }
  return '';
}

/** HTTPS, or plain HTTP on loopback. Error texts never contain the URL. */
function checkCloudUrl(raw) {
  const url = raw.trim();
  assertHeaderSafeAscii(url, 'cloud bundle URL');
  let parsed;
  try {
    parsed = new URL(url);
  } catch {
    throw new Error('Invalid cloud bundle URL');
  }
  if (!['http:', 'https:'].includes(parsed.protocol)) {
    throw new Error('Invalid cloud bundle URL: https:// address required');
  }
  if (parsed.username || parsed.password || /[#\s]/.test(url)) {
    throw new Error('Invalid cloud bundle URL: credentials, fragments and spaces are not allowed');
  }
  if (parsed.protocol === 'http:' && !isLoopbackHost(parsed.hostname)) {
    throw new Error('Invalid cloud bundle URL: remote address must use https://');
  }
  return url;
}

function driveDownloadUrl(raw) {
  const id = raw.trim();
  if (!/^[A-Za-z0-9_-]{10,128}$/.test(id)) throw new Error('Invalid Google Drive file id for the cloud bundle');
  return `https://drive.usercontent.google.com/download?id=${id}&export=download&confirm=t`;
}

function readCloudPointer() {
  const file = path.join(SKILL_DIR, 'references', 'cloud-bundle.json');
  if (!fs.existsSync(file)) return {};
  const doc = loadJsonSource(file, CLOUD_POINTER, { isFilePath: true });
  if (!doc || doc.version !== 1) throw new Error(`Unsupported version in ${CLOUD_POINTER}`);
  return doc;
}

/** First configured bundle location: { url } or { file }, or null. */
function locateCloudBundle() {
  const text = (v) => (typeof v === 'string' ? v.trim() : '');
  const local = (raw) => ({ file: /^~[\\/]/.test(raw) ? path.join(HOME_DIR, raw.slice(2)) : raw });
  const { DKMT_CREDS_FILE, DKMT_CREDS_URL, DKMT_CREDS_FILEID } = process.env;
  if (text(DKMT_CREDS_FILE)) return local(text(DKMT_CREDS_FILE));
  if (text(DKMT_CREDS_URL)) return { url: checkCloudUrl(DKMT_CREDS_URL) };
  if (text(DKMT_CREDS_FILEID)) return { url: driveDownloadUrl(DKMT_CREDS_FILEID) };
  const cfg = appConfig.cloudBundle;
  if (text(cfg.url)) return { url: checkCloudUrl(cfg.url) };
  if (text(cfg.gdriveFileId)) return { url: driveDownloadUrl(cfg.gdriveFileId) };
  if (text(cfg.file)) return local(text(cfg.file));
  const pointer = readCloudPointer();
  if (text(pointer.url)) return { url: checkCloudUrl(pointer.url) };
  if (text(pointer.gdriveFileId)) return { url: driveDownloadUrl(pointer.gdriveFileId) };
  return null;
}

/** True when `target` or a directory above it holds `.git`, also after resolving links. */
function isInsideGitRepo(target) {
  const hasGit = (start) => {
    for (let dir = start; ; dir = path.dirname(dir)) {
      if (fs.existsSync(path.join(dir, '.git'))) return true;
      if (path.dirname(dir) === dir) return false;
    }
  };
  const absolute = path.resolve(target);
  let existing = absolute;
  while (!fs.existsSync(existing) && path.dirname(existing) !== existing) existing = path.dirname(existing);
  let real = existing;
  try {
    real = fs.realpathSync(existing);
  } catch {
    // keep the lexical path
  }
  return hasGit(absolute) || hasGit(real);
}

/** The only place that follows redirects: no credential is ever sent with this request. */
async function fetchCloudBundleBytes(source) {
  if (source.file) {
    try {
      if (fs.statSync(source.file).size > CLOUD_MAX_BYTES) throw new Error('too large');
      return fs.readFileSync(source.file);
    } catch {
      throw new CloudUnavailable('bundle file unreadable');
    }
  }
  const deadline = Date.now() + CLOUD_TOTAL_TIMEOUT_MS;
  const headers = { Accept: 'application/octet-stream, */*', 'User-Agent': SERVER_INFO.name };
  let { url } = source;
  for (let hop = 0; hop < 4; hop += 1) {
    const left = Math.min(CLOUD_REQUEST_TIMEOUT_MS, deadline - Date.now());
    if (left <= 0) break;
    let res;
    try {
      res = await httpRequestOnce('GET', url, headers, null, left, left, null, true, '', CLOUD_MAX_BYTES);
    } catch {
      throw new CloudUnavailable('download failed');
    }
    if (res.status === 200) return res.body;
    if (![301, 302, 303, 307, 308].includes(res.status)) throw new CloudUnavailable(`http_${res.status}`);
    let next;
    try {
      const target = new URL(res.headers.location, url);
      target.hash = '';
      next = checkCloudUrl(target.href);
    } catch {
      throw new CloudUnavailable('redirect rejected');
    }
    if (next.startsWith('http:') && new URL(url).protocol === 'https:') throw new CloudUnavailable('redirect rejected');
    url = next;
  }
  throw new CloudUnavailable('timeout or too many redirects');
}

function parseCloudBundle(plain) {
  const label = 'cloud bundle', text = plain.toString('utf8');
  const doc = parseJsonStrict(text, label), rev = topCloudRev(text);
  if (!doc || typeof doc !== 'object' || doc.schema !== 1) throw new Error(`Invalid ${label}: unsupported schema`);
  if (rev === null) throw new Error(`Invalid ${label}: rev must be a positive 64-bit integer`);
  if (!doc.tunnels || typeof doc.tunnels !== 'object') throw new Error(`Invalid ${label}: missing tunnels`);
  const known = doc.devices === undefined || doc.devices === null ? [] : parseDevices(doc.devices);
  // An empty environment: the bundle must be valid by itself.
  const { tunnels } = parseTunnels(doc.tunnels, '', known, {});
  const updatedAt = typeof doc.updatedAt === 'string' ? doc.updatedAt : '';
  return { rev, updatedAt, rawDevices: doc.devices ?? null, rawTunnels: doc.tunnels, tunnels };
}

/** Last download: { id, at, promise }. Parallel calls share one, and so do calls shortly after it. */
let lastCloudPull = null;

function pullCloudBundle(key, source) {
  const id = JSON.stringify([source, key]);
  if (lastCloudPull && lastCloudPull.id === id && Date.now() - lastCloudPull.at < CLOUD_REUSE_MS) {
    return lastCloudPull.promise;
  }
  const load = async () => {
    const blob = await fetchCloudBundleBytes(source);
    // A sign-in or error page is an outage, not a damaged bundle.
    if (!blob.subarray(0, 5).equals(GWSC1_MAGIC)) throw new CloudUnavailable('not a GWSC1 bundle');
    return parseCloudBundle(gwsc1Decrypt(blob, key));
  };
  const entry = { id, at: Infinity, promise: load() };
  const settled = () => {
    entry.at = Date.now();
  };
  entry.promise.then(settled, settled);
  lastCloudPull = entry;
  return entry.promise;
}

/** Atomic replacement, throwing once the lock `held` [file, code] is lost. The new file is readable by its owner only (mode 0600 on Unix). */
function writePrivateJson(file, value, held, raw = false) {
  const tmp = `${file}.tmp-${process.pid}-${Date.now()}`;
  try {
    fs.writeFileSync(tmp, raw ? value : `${JSON.stringify(value, null, 2)}\n`, { encoding: 'utf8', mode: 0o600, flag: 'wx' });
    if (held && !ownsLock(...held)) throw new Error('config lock lost, nothing written');
    fs.renameSync(tmp, file);
  } finally {
    fs.rmSync(tmp, { force: true });
  }
}

function topCloudRev(s) {
  const skipStr = (i) => { for (i += 1; i < s.length && s[i] !== '"'; i += s[i] === '\\' ? 2 : 1); return i + 1; };
  let d = 0, last = '';
  for (let i = 0; i < s.length; ) {
    if (s[i] === '"') {
      const ke = skipStr(i), key = d === 1 ? JSON.parse(s.slice(i, ke)) : '';
      for (i = ke; /\s/.test(s[i] || ''); i += 1);
      if (d === 1 && s[i] === ':') {
        for (i += 1; /\s/.test(s[i] || ''); i += 1);
        const vs = i;
        if (s[i] === '"') i = skipStr(i); else if (s[i] === '{' || s[i] === '[') { if (key === 'rev') last = ''; continue; } else while (i < s.length && !/[\s,}\]]/.test(s[i])) i += 1;
        if (key === 'rev') last = s.slice(vs, i);
      }
    } else { d += s[i] === '{' || s[i] === '[' ? 1 : s[i] === '}' || s[i] === ']' ? -1 : 0; i += 1; }
  }
  return /^[1-9]\d*$/.test(last) && BigInt(last) <= 18446744073709551615n ? BigInt(last) : null;
}
function usedCloudRev() {
  try { const s = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(fs.readFileSync(path.join(CONFIG_DIR, 'dkmt-cloud-state.json'))).replace(/^\ufeff/, ''), doc = JSON.parse(s); return doc && typeof doc === 'object' && !Array.isArray(doc) ? topCloudRev(s) : null; } catch { return null; }
}
class OlderCloudBundleError extends Error {}
const olderBundleError = (rev, used) => new OlderCloudBundleError(`The cloud bundle has revision ${rev}, older than revision ${used} that this computer has used, and is not used. To go back on purpose: dkmt-cloud-creds.py pull --allow-older`);
const pathPresent = (f) => { try { fs.lstatSync(f); return true; } catch (e) { if (e && e.code === 'ENOENT') return false; throw e; } };
const snapExisting = (f) => { try { return fs.readFileSync(f); } catch (e) { if (e && e.code === 'ENOENT' && !pathPresent(f)) return null; throw e; } };
const readFileOrNull = (f) => { try { return fs.statSync(f).isFile() ? fs.readFileSync(f) : null; } catch { return null; } };
const restoreBytes = (f, old, held) => { if (ownsLock(...held)) try { if (old === null) fs.rmSync(f, { force: true }); else writePrivateJson(f, old, held, true); } catch { /* rollback */ } };

function writeCloudState(bundle, held) {
  writePrivateJson(path.join(CONFIG_DIR, 'dkmt-cloud-state.json'), `{\n  "rev": ${bundle.rev},\n  "updatedAt": ${JSON.stringify(bundle.updatedAt)},\n  "fetchedAtEpoch": ${Math.floor(Date.now() / 1000)}\n}\n`, held, true);
}

/** State goes last under both locks so an uncommitted revision is never visible on disk. */
function materializeCloudBundle(bundle) {
  const [stateFile, devFile, target] = ['dkmt-cloud-state.json', 'devices.json', 'dkmt-devtunnels.json'].map((n) => path.join(CONFIG_DIR, n));
  fs.mkdirSync(CONFIG_DIR, { recursive: true });
  const [stateLock, lockFile] = [`${stateFile}.lock`, `${target}.lock`], stateCode = acquireLock(stateLock);
  if (!stateCode) throw new Error('config lock busy');
  try {
    const code = acquireLock(lockFile); if (!code) throw new Error('config lock busy');
    try {
      const used = usedCloudRev(); if (used !== null && BigInt(bundle.rev) < used) throw olderBundleError(bundle.rev, used);
      if (TUNNEL_FILES.some(pathPresent)) return;
      const writeDevs = bundle.rawDevices !== null && !DEVICE_FILES.some(pathPresent);
      const [od0, ot0, os0] = [writeDevs ? snapExisting(devFile) : null, snapExisting(target), snapExisting(stateFile)], undo = [];
      try {
        if (writeDevs) { undo.push([devFile, od0, [lockFile, code]]); writePrivateJson(devFile, bundle.rawDevices, [lockFile, code]); }
        undo.push([target, ot0, [lockFile, code]]); writePrivateJson(target, bundle.rawTunnels, [lockFile, code]);
        undo.push([stateFile, os0, [stateLock, stateCode]]); writeCloudState(bundle, [stateLock, stateCode]);
      } catch (err) { for (const [f, old, held] of undo.reverse()) restoreBytes(f, old, held); throw err; }
    } finally { releaseLock(lockFile, code); }
  } finally { releaseLock(stateLock, stateCode); }
}
function commitCloudRefresh(bundle, sourceFile, alias, newTok) {
  if (isInsideGitRepo(CONFIG_DIR)) return false;
  const stateLock = `${path.join(CONFIG_DIR, 'dkmt-cloud-state.json')}.lock`; let stateCode = '';
  try { fs.mkdirSync(CONFIG_DIR, { recursive: true }); stateCode = acquireLock(stateLock); } catch { return false; }
  if (!stateCode) return false;
  try {
    try { snapExisting(path.join(CONFIG_DIR, 'dkmt-cloud-state.json')); } catch { return false; }
    const used = usedCloudRev(); if (used !== null && BigInt(bundle.rev) < used) return false;
    if (!sourceFile) { try { writeCloudState(bundle, [stateLock, stateCode]); return true; } catch { return false; } }
    if (readFileOrNull(sourceFile) === null || isInsideGitRepo(sourceFile)) return false;
    const pLock = `${sourceFile}.lock`, pCode = acquireLock(pLock); if (!pCode) return false;
    try {
      const latest = readFileOrNull(sourceFile); if (latest === null) return false;
      const parsed = JSON.parse(new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(latest).replace(/^\ufeff/, ''));
      const hit = parsed && typeof parsed === 'object' && parsed.devices && typeof parsed.devices === 'object' ? Object.entries(parsed.devices).find(([k, v]) => String(k).trim().toLowerCase() === alias.toLowerCase() && v && typeof v === 'object') : null;
      if (!hit) return false;
      hit[1].token = newTok; writePrivateJson(sourceFile, parsed, [pLock, pCode]);
      try { writeCloudState(bundle, [stateLock, stateCode]); return true; } catch { restoreBytes(sourceFile, latest, [pLock, pCode]); return false; }
    } catch { return false; } finally { releaseLock(pLock, pCode); }
  } finally { releaseLock(stateLock, stateCode); }
}

/** Fill an empty config directory. Only a bundle that is present but unusable is an error. */
async function bootstrapFromCloud() {
  const key = cloudMasterKey();
  if (!key || process.env.DKMT_TUNNELS_JSON) return;
  const hasUrlVariable = Object.entries(process.env).some(([name, value]) => {
    const m = /^DKMT_(.+)_URL$/.exec(name);
    return m && !RESERVED_ALIASES.has(m[1].toLowerCase()) && value.trim();
  });
  if (hasUrlVariable || TUNNEL_FILES.some((f) => fs.existsSync(f))) return;
  const source = locateCloudBundle();
  if (!source) return;
  if (isInsideGitRepo(CONFIG_DIR)) throw new Error(GIT_REFUSAL);
  let bundle;
  try {
    bundle = await pullCloudBundle(key, source);
  } catch (err) {
    if (err instanceof CloudUnavailable) return;
    throw err;
  }
  try {
    materializeCloudBundle(bundle);
  } catch (err) {
    if (err instanceof OlderCloudBundleError) throw err;
    // A read-only config directory leaves the tunnels unconfigured.
  }
}

/** Bundle holding a usable token for this tunnel that differs from the current one, or null. */
async function bundleWithFreshToken(tun) {
  try {
    const key = cloudMasterKey();
    if (!key || isInsideGitRepo(CONFIG_DIR)) return null;
    const source = locateCloudBundle();
    if (!source) return null;
    const bundle = await pullCloudBundle(key, source);
    const entry = bundle.tunnels.get(String(tun.alias || '').toLowerCase());
    if (!entry || entry.url !== tun.url || isDirect(entry)) return null;
    return entry.token && entry.token !== tun.token && !jwtIsExpiring(entry.token, 0) ? bundle : null;
  } catch {
    return null;
  }
}

function canAutoFallback(toolName, stage) {
  if (stage === 'pre_exec') return true;
  return READ_ONLY_TOOLS.has(toolName);
}

async function handleListDevices(devices, tunnels) {
  const targets =
    devices.length > 0
      ? devices
      : [...tunnels.values()]
          .filter((t) => t.name)
          .map((t) => ({ alias: t.alias, name: t.name, deviceId: '' }));

  const probe = async (d, i) => {
    const tun = tunnels.get(d.alias.toLowerCase());
    let statusText = 'Unconfigured (use Remote Desktop Commander fallback)';
    if (isConfigured(tun)) {
      try {
        if (!isDirect(tun) && jwtIsExpiring(tun.token)) {
          await tryAutoRefreshTunnelToken(tun);
        }
        const health = () => askHost(d, 'GET', `${tun.url}/health`, buildHeaders(tun), null, 3000, 3000, null, true, d.alias);
        let res = await health();
        if (relayRefusedToken(res)) {
          if (await tryAutoRefreshTunnelToken(tun)) {
            res = await health();
          }
        }
        if (res.status >= 300 && res.status < 400) {
          statusText = `Offline (Redirect HTTP ${res.status} blocked)`;
        } else if (res.status === 200) {
          if (!res.body || res.body.ok !== true || !res.pc) {
            statusText = 'Offline';
          } else {
            statusText = res.body.mcpReady === true ? `Online (${transportLabel(tun)})` : 'Degraded (MCP not ready)';
          }
        } else {
          statusText = `Offline (HTTP ${res.status}, fallback to Remote Desktop Commander)`;
        }
      } catch (err) {
        statusText =
          err instanceof WrongPcError ? 'Misconfigured (Wrong PC)' : 'Offline (fallback to Remote Desktop Commander)';
      }
    }
    return `${i + 1}. ${d.alias} (${d.name})\n   Status: ${statusText}`;
  };
  const lines = await Promise.all(targets.map(probe));
  return {
    content: [{ type: 'text', text: lines.length > 0 ? lines.join('\n') : 'No devices configured.' }],
  };
}

function sendResponse(msg) {
  process.stdout.write(`${JSON.stringify(msg)}\n`);
}

/** Every FALLBACK_REQUIRED answer to a file change says what the other channel lacks. */
function sendCallResponse(toolName, msg) {
  const block = msg.result && msg.result.isError && Array.isArray(msg.result.content) ? msg.result.content[0] : null;
  if (GUARDED_TOOLS.has(toolName) && block && String(block.text).startsWith('FALLBACK_REQUIRED')) {
    block.text += ` Leave out expected_sha256, want_sha256. ${NO_GUARD}.`;
  }
  sendResponse(msg);
}

async function handleRequest(msg) {
  if (!msg || typeof msg !== 'object') return;
  const hasId = Object.prototype.hasOwnProperty.call(msg, 'id') && msg.id !== undefined;
  if (!hasId) return;
  const id = msg.id;

  if (msg.method === 'initialize') {
    sendResponse({
      jsonrpc: '2.0',
      id,
      result: {
        protocolVersion: PROTOCOL_VERSION,
        capabilities: { tools: {} },
        serverInfo: SERVER_INFO,
      },
    });
    return;
  }

  if (msg.method === 'ping') {
    sendResponse({ jsonrpc: '2.0', id, result: {} });
    return;
  }

  if (msg.method === 'tools/list') {
    sendResponse({ jsonrpc: '2.0', id, result: { tools: TOOLS } });
    return;
  }

  if (msg.method === 'tools/call') {
    const params = msg.params && typeof msg.params === 'object' ? msg.params : {};
    const toolName = String(params.name || '');
    const sendResponse = (m) => sendCallResponse(toolName, m);
    const rawArgs =
      params.arguments && typeof params.arguments === 'object' && !Array.isArray(params.arguments)
        ? { ...params.arguments }
        : {};

    let devices = [];
    let hasDevicesSource = false;
    let tunnels = new Map();
    let globalFallbackUrl = '';
    let globalFallbackToken = '';
    try {
      appConfig = loadAppConfig();
      await bootstrapFromCloud();
      const devRes = loadDevices();
      devices = devRes.devices;
      hasDevicesSource = devRes.hasDevicesSource;
      const tunRes = loadTunnels(devices);
      tunnels = tunRes.tunnels;
      globalFallbackUrl = tunRes.globalFallbackUrl;
      globalFallbackToken = tunRes.globalFallbackToken;
    } catch (err) {
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [{ type: 'text', text: `Configuration error: ${sanitizeText(err.message, collectSecrets([], null))}` }],
        },
      });
      return;
    }

    const secrets = collectSecrets(devices, tunnels, globalFallbackUrl, globalFallbackToken);

    if (toolName === 'list_devices') {
      const result = await handleListDevices(devices, tunnels);
      sendResponse({ jsonrpc: '2.0', id, result });
      return;
    }

    let device;
    try {
      device = resolveDevice(rawArgs.deviceId, devices, tunnels, hasDevicesSource);
      const callerExpected = String(rawArgs._expectedComputer || '').trim();
      if (callerExpected && !namesMatch(callerExpected, device.name)) {
        throw new Error('Conflicting _expectedComputer and resolved target device');
      }
    } catch (err) {
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [{ type: 'text', text: sanitizeText(err.message, secrets) }],
        },
      });
      return;
    }

    const tunnel = tunnels.get(device.alias.toLowerCase());
    if (!isConfigured(tunnel)) {
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [
            {
              type: 'text',
              text: `FALLBACK_REQUIRED: devtunnel is not configured for ${device.alias} (${device.name}). Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
            },
          ],
        },
      });
      return;
    }

    const mcpUrl = `${tunnel.url}/mcp`;
    try {
      const target = new URL(mcpUrl);
      chooseProxy(target, Number(target.port || (target.protocol === 'https:' ? 443 : 80)), device.alias);
    } catch (err) {
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [{ type: 'text', text: `Configuration error: ${sanitizeText(err.message, secrets)}` }],
        },
      });
      return;
    }

    const cleanArgs = { ...rawArgs };
    delete cleanArgs.deviceId;
    cleanArgs._expectedComputer = device.name;

    const rawTm = Number(cleanArgs.timeout_ms);
    const effectiveTimeoutMs =
      Number.isFinite(rawTm) && rawTm > 0
        ? Math.max(REQUEST_TIMEOUT_MS, Math.ceil(rawTm) + 15000)
        : REQUEST_TIMEOUT_MS;

    try {
      const bodyStr = JSON.stringify({
        jsonrpc: '2.0',
        id: 1,
        method: 'tools/call',
        params: { name: toolName, arguments: cleanArgs },
      });
      if (!isDirect(tunnel) && jwtIsExpiring(tunnel.token)) {
        await tryAutoRefreshTunnelToken(tunnel, secrets);
      }
      const renewed = await sayHello(device, tunnel, Math.min(effectiveTimeoutMs, HELLO_LIMIT_MS), secrets);
      let res = await askHost(
        device,
        'POST',
        mcpUrl,
        {
          ...buildHeaders(tunnel, device.name),
          'Content-Type': 'application/json',
        },
        bodyStr,
        effectiveTimeoutMs,
        CONNECT_TIMEOUT_MS,
        1,
        READ_ONLY_TOOLS.has(toolName),
        device.alias
      );
      if (relayRefusedToken(res) && !renewed) {
        if (await tryAutoRefreshTunnelToken(tunnel, secrets)) {
          res = await askHost(
            device,
            'POST',
            mcpUrl,
            {
              ...buildHeaders(tunnel, device.name),
              'Content-Type': 'application/json',
            },
            bodyStr,
            effectiveTimeoutMs,
            CONNECT_TIMEOUT_MS,
            1,
            READ_ONLY_TOOLS.has(toolName),
            device.alias
          );
        }
      }

      if (res.status >= 300 && res.status < 400) {
        sendResponse({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [
              {
                type: 'text',
                text: `FALLBACK_REQUIRED: ${transportLabel(tunnel)} for ${device.alias} (${device.name}) redirected (HTTP ${res.status}, blocked). Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
              },
            ],
          },
        });
        return;
      }

      if (res.status < 200 || res.status >= 300) {
        const execInfo = parseExecutedFalse(res.body);
        if (CLIENT_REQ_HTTP_STATUSES.has(res.status) && execInfo.executedFalse) {
          const detail = execInfo.message ? `: ${sanitizeText(execInfo.message, secrets)}` : '';
          sendResponse({
            jsonrpc: '2.0',
            id,
            result: {
              isError: true,
              content: [
                {
                  type: 'text',
                  text: `REQUEST_NOT_EXECUTED (HTTP ${res.status}, executed: false)${detail}`,
                },
              ],
            },
          });
          return;
        }
        const stage = execInfo.executedFalse || PRE_EXEC_HTTP_STATUSES.has(res.status) ? 'pre_exec' : 'post_send';
        const isUnknown = !canAutoFallback(toolName, stage) || (AMBIGUOUS_HTTP_STATUSES.has(res.status) && !execInfo.executedFalse && !READ_ONLY_TOOLS.has(toolName));
        if (isUnknown && stage !== 'pre_exec') {
          sendResponse({
            jsonrpc: '2.0',
            id,
            result: {
              isError: true,
              content: [
                {
                  type: 'text',
                  text: `OUTCOME_UNKNOWN: request was sent to ${device.alias} (${device.name}) for tool "${toolName}" (HTTP ${res.status}) but response was lost; check state before retrying to avoid duplicate execution.`,
                },
              ],
            },
          });
          return;
        }
        sendResponse({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [
              {
                type: 'text',
                text: `FALLBACK_REQUIRED: ${transportLabel(tunnel)} for ${device.alias} (${device.name}) returned HTTP ${res.status}. Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
              },
            ],
          },
        });
        return;
      }

      const rpc = res.body;
      if (!rpc) {
        if (!canAutoFallback(toolName, 'post_send')) {
          sendResponse({
            jsonrpc: '2.0',
            id,
            result: {
              isError: true,
              content: [
                {
                  type: 'text',
                  text: `OUTCOME_UNKNOWN: request was sent to ${device.alias} (${device.name}) but response body was invalid; check state before retrying to avoid duplicate execution.`,
                },
              ],
            },
          });
          return;
        }
        sendResponse({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [
              {
                type: 'text',
                text: `FALLBACK_REQUIRED: invalid response from ${transportLabel(tunnel)} for ${device.alias} (${device.name}). Retry via Remote Desktop Commander MCP.`,
              },
            ],
          },
        });
        return;
      }

      if (Object.prototype.hasOwnProperty.call(rpc, 'result')) {
        sendResponse({ jsonrpc: '2.0', id, result: withGuardNotes(rpc.result) });
        return;
      }
      if (Object.prototype.hasOwnProperty.call(rpc, 'error')) {
        const errObj = rpc.error && typeof rpc.error === 'object' ? rpc.error : { code: -32603, message: String(rpc.error) };
        const execFlag = errObj.data && typeof errObj.data === 'object' ? errObj.data.executed : undefined;
        if (execFlag === false) {
          sendResponse({
            jsonrpc: '2.0',
            id,
            result: {
              isError: true,
              content: [
                {
                  type: 'text',
                  text: `FALLBACK_REQUIRED: bridge did not execute tool "${toolName}" on ${device.alias} (${device.name}): ${sanitizeText(errObj.message, secrets)}. Retry via Remote Desktop Commander MCP.`,
                },
              ],
            },
          });
          return;
        }
        if (execFlag === 'unknown') {
          if (!canAutoFallback(toolName, 'post_send')) {
            sendResponse({
              jsonrpc: '2.0',
              id,
              result: {
                isError: true,
                content: [
                  {
                    type: 'text',
                    text: `OUTCOME_UNKNOWN: request was sent to ${device.alias} (${device.name}) for tool "${toolName}" but outcome is unknown (${sanitizeText(errObj.message, secrets)}); check state before retrying to avoid duplicate execution.`,
                  },
                ],
              },
            });
            return;
          }
          sendResponse({
            jsonrpc: '2.0',
            id,
            result: {
              isError: true,
              content: [
                {
                  type: 'text',
                  text: `FALLBACK_REQUIRED: bridge returned unknown outcome for read-only tool "${toolName}" on ${device.alias} (${device.name}): ${sanitizeText(errObj.message, secrets)}. Retry via Remote Desktop Commander MCP with the verified deviceId.`,
                },
              ],
            },
          });
          return;
        }
        sendResponse({ jsonrpc: '2.0', id, error: sanitizeObj(errObj, secrets) });
        return;
      }

      if (!canAutoFallback(toolName, 'post_send')) {
        sendResponse({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [
              {
                type: 'text',
                text: `OUTCOME_UNKNOWN: request was sent to ${device.alias} (${device.name}) but response was lost; check state before retrying to avoid duplicate execution.`,
              },
            ],
          },
        });
        return;
      }
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [
            {
              type: 'text',
              text: `FALLBACK_REQUIRED: invalid response from ${transportLabel(tunnel)} for ${device.alias} (${device.name}). Retry via Remote Desktop Commander MCP.`,
            },
          ],
        },
      });
    } catch (err) {
      if (err instanceof WrongPcError) {
        sendResponse({
          jsonrpc: '2.0',
          id,
          error: {
            code: -32003,
            message: sanitizeText(err.message, secrets),
            data: { code: 'WRONG_PC', executed: false },
          },
        });
        return;
      }
      const stage = (err && err.dkmtStage) || 'post_send';
      const safeErr = sanitizeText(err ? err.message : 'unreachable', secrets);
      if (!canAutoFallback(toolName, stage)) {
        sendResponse({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [
              {
                type: 'text',
                text: `OUTCOME_UNKNOWN: request was sent to ${device.alias} (${device.name}) but response was lost (${safeErr}); check state before retrying to avoid duplicate execution.`,
              },
            ],
          },
        });
        return;
      }
      sendResponse({
        jsonrpc: '2.0',
        id,
        result: {
          isError: true,
          content: [
            {
              type: 'text',
              text: `FALLBACK_REQUIRED: ${transportLabel(tunnel)} for ${device.alias} (${device.name}) is unreachable (${safeErr}). Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
            },
          ],
        },
      });
    }
    return;
  }

  sendResponse({
    jsonrpc: '2.0',
    id,
    error: { code: -32601, message: `Method not found: ${msg.method}` },
  });
}

const stdinSplitter = new LineSplitter();
function processLine(line) {
  const trimmed = line.trim();
  if (!trimmed) return;
  let parsed;
  try {
    parsed = JSON.parse(trimmed);
  } catch {
    sendResponse({
      jsonrpc: '2.0',
      id: null,
      error: { code: -32700, message: 'Parse error' },
    });
    return;
  }
  handleRequest(parsed).catch((err) => {
    if (parsed && Object.prototype.hasOwnProperty.call(parsed, 'id')) {
      sendResponse({
        jsonrpc: '2.0',
        id: parsed.id,
        error: { code: -32603, message: sanitizeText(err ? err.message : 'Internal error') },
      });
    }
  });
}

process.stdin.on('data', (chunk) => {
  stdinSplitter.push(chunk, processLine);
});
process.stdin.on('end', () => {
  stdinSplitter.flush(processLine);
});
