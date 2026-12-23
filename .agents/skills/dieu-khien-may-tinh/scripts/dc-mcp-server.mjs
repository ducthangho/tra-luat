#!/usr/bin/env node
/**
 * Optional lightweight MCP stdio router for dieu-khien-may-tinh 4.1.
 *
 * Reads devices.json and ~/.gemini/config/dkmt-devtunnels.json (or DKMT_TUNNELS_JSON),
 * exposes Desktop Commander-compatible tool schemas, and forwards calls directly to
 * the target device's devtunnel MCP HTTP endpoint with strict exact-alias verification.
 *
 * Zero external dependencies (Node.js >= 22 ESM).
 */

import { execFile } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import https from 'node:https';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import tls from 'node:tls';
import { StringDecoder } from 'node:string_decoder';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const SKILL_DIR = path.resolve(SCRIPT_DIR, '..');
const DEFAULT_HOME_DEVICES = path.join(os.homedir(), '.gemini', 'config', 'dkmt-devices.json');
const ALT_HOME_TUNNELS = path.join(os.homedir(), '.dkmt', 'dkmt-devtunnels.json');
const DEFAULT_HOME_TUNNELS = path.join(os.homedir(), '.gemini', 'config', 'dkmt-devtunnels.json');
const PROTOCOL_VERSION = '2025-06-18';
const SERVER_INFO = { name: 'dkmt-devtunnel', version: '4.1.0' };
const REQUEST_TIMEOUT_MS = Number(process.env.DKMT_CALL_TIMEOUT_MS || 65000);
const CONNECT_TIMEOUT_MS = Number(process.env.DKMT_CONNECT_TIMEOUT_MS || 5000);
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
  description: 'Target device ID, exact alias (ASUS/Desktop), or exact computer name.',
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
    this.decoder = new StringDecoder('utf8');
    this.buffer = '';
  }

  push(chunk, onLine) {
    this.buffer += this.decoder.write(chunk);
    let idx = this.buffer.indexOf('\n');
    while (idx !== -1) {
      let line = this.buffer.slice(0, idx);
      if (line.endsWith('\r')) {
        line = line.slice(0, -1);
      }
      this.buffer = this.buffer.slice(idx + 1);
      onLine(line);
      idx = this.buffer.indexOf('\n');
    }
  }

  flush(onLine) {
    this.buffer += this.decoder.end();
    if (this.buffer.length > 0) {
      let line = this.buffer;
      if (line.endsWith('\r')) {
        line = line.slice(0, -1);
      }
      this.buffer = '';
      onLine(line);
    }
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

function assertHeaderSafeAscii(value, label) {
  if (!value) return;
  const str = String(value);
  for (let i = 0; i < str.length; i += 1) {
    const code = str.charCodeAt(i);
    if (code < 0x20 || code > 0x7e) {
      throw new Error(`Invalid non-ASCII or control character in ${label}`);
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
    throw new Error(`Invalid ${label} URL`);
  }
  if ((parsed.protocol !== 'http:' && parsed.protocol !== 'https:') || !parsed.hostname) {
    throw new Error(`Invalid ${label} URL scheme or host`);
  }
  if (parsed.protocol === 'http:' && !isLoopbackHost(parsed.hostname)) {
    throw new Error(`Remote ${label} must use https://`);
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
  const list = [];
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
    const skillDevices = path.join(SKILL_DIR, 'references', 'devices.json');
    if (fs.existsSync(skillDevices)) candidates.push({ value: skillDevices, isFilePath: true });
    if (fs.existsSync(DEFAULT_HOME_DEVICES)) candidates.push({ value: DEFAULT_HOME_DEVICES, isFilePath: true });
  }
  if (candidates.length === 0) return { devices: [], hasDevicesSource: false };

  const raw = loadJsonSource(candidates[0].value, 'devices config', {
    isFilePath: candidates[0].isFilePath,
  });
  let items;
  if (Array.isArray(raw)) {
    items = raw;
  } else if (raw && typeof raw === 'object' && Array.isArray(raw.devices)) {
    items = raw.devices;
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
    if (!alias || !name || !deviceId) {
      throw new Error('Device entry missing alias, name, or deviceId');
    }
    assertNoControlChars(alias, 'device alias');
    assertNoControlChars(name, 'device name');
    assertNoControlChars(deviceId, 'deviceId');
    const ak = alias.toLowerCase();
    const nk = name.toLowerCase();
    const ik = deviceId.toLowerCase();
    if (seenAlias.has(ak) || seenName.has(nk) || seenId.has(ik)) {
      throw new Error('Duplicate alias, name, or deviceId in devices config');
    }
    seenAlias.add(ak);
    seenName.add(nk);
    seenId.add(ik);
    devices.push({ alias, name, deviceId });
  }

  return { devices, hasDevicesSource: true };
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
  } else if (fs.existsSync(ALT_HOME_TUNNELS)) {
    raw = loadJsonSource(ALT_HOME_TUNNELS, 'tunnels config', {
      isFilePath: true,
      checkDevicesCaseDups: true,
    });
    sourceFilePath = path.resolve(ALT_HOME_TUNNELS);
  } else if (fs.existsSync(DEFAULT_HOME_TUNNELS)) {
    raw = loadJsonSource(DEFAULT_HOME_TUNNELS, 'tunnels config', {
      isFilePath: true,
      checkDevicesCaseDups: true,
    });
    sourceFilePath = path.resolve(DEFAULT_HOME_TUNNELS);
  }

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
      token: cachedTok && cachedTok.url === url ? cachedTok.token : token,
      localSecret,
      fallbackMcpUrl,
      fallbackMcpToken,
      tunnelId,
      _sourceFile: sourceFilePath,
    });
  }

  const aliases = new Set(byAlias.keys());
  for (const d of devices) aliases.add(d.alias.toLowerCase());
  for (const key of Object.keys(process.env)) {
    for (const suffix of ['_URL', '_NAME']) {
      if (key.startsWith('DKMT_') && key.endsWith(suffix)) {
        const mid = key.slice('DKMT_'.length, -suffix.length);
        if (mid && !['fallback_mcp', 'tunnels', 'devices'].includes(mid.toLowerCase())) {
          aliases.add(mid.toLowerCase());
        }
      }
    }
  }
  for (const aliasL of aliases) {
    const prefix = `DKMT_${aliasL.toUpperCase()}_`;
    const envUrlRaw = (process.env[prefix + 'URL'] || '').trim();
    const envTok = (process.env[prefix + 'TOKEN'] || '').trim();
    const envSec = (process.env[prefix + 'SECRET'] || '').trim();
    const envName = (process.env[prefix + 'NAME'] || '').trim();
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
  }

  return { tunnels: byAlias, globalFallbackUrl, globalFallbackToken };
}

function resolveDevice(target, devices, tunnels, hasDevicesSource = true) {
  const needle = String(target || '').trim().toLowerCase();
  if (!needle) throw new Error('Missing deviceId (exact alias ASUS/Desktop or computer name)');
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

function shouldBypassProxy(hostname, port) {
  if (isLoopbackHost(hostname)) return true;
  const noProxy = process.env.NO_PROXY || process.env.no_proxy || '';
  if (!noProxy) return false;
  const hostL = String(hostname).trim().replace(/^\[|\]$/g, '').toLowerCase();
  for (const rawEntry of noProxy.split(',')) {
    const entry = rawEntry.trim().toLowerCase();
    if (!entry) continue;
    if (entry === '*') return true;
    let entryHost = entry;
    let entryPort = null;
    if (entry.startsWith('[')) {
      const end = entry.indexOf(']');
      if (end !== -1) {
        entryHost = entry.slice(1, end);
        const rest = entry.slice(end + 1);
        if (rest.startsWith(':') && /^\d+$/.test(rest.slice(1))) {
          entryPort = Number(rest.slice(1));
        }
      }
    } else if (entry.split(':').length === 2) {
      const [hPart, pPart] = entry.split(':');
      if (/^\d+$/.test(pPart)) {
        entryHost = hPart;
        entryPort = Number(pPart);
      }
    }
    if (entryPort !== null && entryPort !== port) continue;
    if (entryHost.startsWith('.')) {
      const suffix = entryHost.slice(1);
      if (hostL === suffix || hostL.endsWith(entryHost)) return true;
    } else if (hostL === entryHost || hostL.endsWith(`.${entryHost}`)) {
      return true;
    }
  }
  return false;
}

function getProxyUrl(parsedUrl, port) {
  if (shouldBypassProxy(parsedUrl.hostname, port)) return null;
  if (parsedUrl.protocol === 'https:') {
    return (
      process.env.HTTPS_PROXY ||
      process.env.https_proxy ||
      process.env.HTTP_PROXY ||
      process.env.http_proxy ||
      null
    );
  }
  return process.env.HTTP_PROXY || process.env.http_proxy || null;
}

function openHttpsViaConnectProxy(proxyUrl, targetHost, targetPort, deadlineMs) {
  return new Promise((resolve, reject) => {
    const rem = deadlineMs - Date.now();
    if (rem <= 0) {
      reject(Object.assign(new Error('Proxy connect timeout'), { dkmtStage: 'pre_exec' }));
      return;
    }
    let pParsed;
    try {
      pParsed = new URL(proxyUrl.includes('://') ? proxyUrl : `http://${proxyUrl}`);
    } catch {
      reject(Object.assign(new Error('Invalid proxy URL'), { dkmtStage: 'pre_exec' }));
      return;
    }
    if (pParsed.protocol !== 'http:' || !pParsed.hostname) {
      reject(Object.assign(new Error('Unsupported proxy scheme'), { dkmtStage: 'pre_exec' }));
      return;
    }
    const pPort = Number(pParsed.port || 80);
    if (!Number.isInteger(pPort) || pPort <= 0 || pPort > 65535) {
      reject(Object.assign(new Error('Invalid proxy port'), { dkmtStage: 'pre_exec' }));
      return;
    }

    // Decode proxy credentials safely BEFORE opening socket so URIError cannot crash process
    let proxyAuthHeader = '';
    if (pParsed.username) {
      try {
        const user = decodeURIComponent(pParsed.username);
        const pass = decodeURIComponent(pParsed.password || '');
        const b64 = Buffer.from(`${user}:${pass}`, 'utf8').toString('base64');
        proxyAuthHeader = `Proxy-Authorization: Basic ${b64}`;
      } catch {
        reject(Object.assign(new Error('Invalid proxy credentials encoding'), { dkmtStage: 'pre_exec' }));
        return;
      }
    }

    const connectTarget = targetHost.includes(':')
      ? `[${targetHost}]:${targetPort}`
      : `${targetHost}:${targetPort}`;

    let settled = false;
    const sock = net.connect({ host: pParsed.hostname, port: pPort });
    const timer = setTimeout(() => {
      if (!settled) {
        settled = true;
        sock.destroy();
        reject(Object.assign(new Error('Proxy connect timeout'), { dkmtStage: 'pre_exec' }));
      }
    }, rem);

    const fail = (err) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      sock.destroy();
      reject(Object.assign(err, { dkmtStage: 'pre_exec' }));
    };

    sock.once('error', fail);
    sock.once('connect', () => {
      const headers = [
        `CONNECT ${connectTarget} HTTP/1.1`,
        `Host: ${connectTarget}`,
      ];
      if (proxyAuthHeader) {
        headers.push(proxyAuthHeader);
      }
      sock.write(`${headers.join('\r\n')}\r\n\r\n`);
    });

    let buf = Buffer.alloc(0);
    const onData = (chunk) => {
      buf = Buffer.concat([buf, chunk]);
      if (buf.length > MAX_PROXY_HEADER_BYTES) {
        fail(new Error('Proxy CONNECT response header too large'));
        return;
      }
      const headerEnd = buf.indexOf('\r\n\r\n');
      if (headerEnd === -1) return;
      sock.removeListener('data', onData);
      const statusLine = buf.subarray(0, headerEnd).toString('latin1').split('\r\n')[0];
      const parts = statusLine.split(' ');
      const code = Number(parts[1]);
      if (code !== 200) {
        fail(new Error(`proxy_connect_http_${Number.isFinite(code) ? code : 'unknown'}`));
        return;
      }
      const tlsRem = deadlineMs - Date.now();
      if (tlsRem <= 0) {
        fail(new Error('Proxy TLS handshake timeout'));
        return;
      }
      const tlsSock = tls.connect({ socket: sock, servername: targetHost });
      tlsSock.once('error', fail);
      tlsSock.once('secureConnect', () => {
        if (settled) {
          tlsSock.destroy();
          return;
        }
        settled = true;
        clearTimeout(timer);
        sock.removeListener('error', fail);
        resolve(tlsSock);
      });
    };
    sock.on('data', onData);
  });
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

function getOrCreateProxyKeepAliveAgent(proxyUrl, targetHost, targetPort) {
  const key = `${proxyUrl}|${targetHost}:${targetPort}`;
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
    openHttpsViaConnectProxy(proxyUrl, targetHost, targetPort, Date.now() + cTimeout)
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
  forceFresh = false
) {
  validateEndpointUrl(url, 'endpoint');
  const parsed = new URL(url);
  const port = Number(parsed.port || (parsed.protocol === 'https:' ? 443 : 80));
  const targetHost = parsed.hostname.replace(/^\[|\]$/g, '');
  const reqPath = `${parsed.pathname || '/'}${parsed.search || ''}`;
  const isHttps = parsed.protocol === 'https:';
  const proxyUrl = getProxyUrl(parsed, port);
  const deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs);
  const connectDeadlineMs = Math.min(deadlineMs, Date.now() + connectTimeoutMs);

  return new Promise((resolve, reject) => {
    let phase = 'pre_exec';
    let settled = false;
    let totalTimer = null;
    let connectTimer = null;
    let reusedPooledSocket = false;
    let gotResponse = false;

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
      const req = transport.request(reqOpts, (res) => {
        gotResponse = true;
        if (connectTimer) {
          clearTimeout(connectTimer);
          connectTimer = null;
        }
        const respHeaders = {};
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
          expectedRpcId !== undefined
        ) {
          const decoder = new StringDecoder('utf8');
          let lineBuf = '';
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

          const processLine = (rawLine) => {
            const line = rawLine.endsWith('\r') ? rawLine.slice(0, -1) : rawLine;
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

          res.on('data', (chunk) => {
            if (settled) return;
            total += chunk.length;
            if (total > MAX_RESPONSE_BYTES) {
              req.destroy();
              finishErr(new Error('response_body_too_large'), 'post_send');
              return;
            }
            lineBuf += decoder.write(chunk);
            let idx = lineBuf.indexOf('\n');
            while (idx !== -1) {
              const rawLine = lineBuf.slice(0, idx);
              lineBuf = lineBuf.slice(idx + 1);
              const matched = processLine(rawLine);
              if (matched) {
                finishSseMatch(matched);
                return;
              }
              idx = lineBuf.indexOf('\n');
            }
          });
          res.on('end', () => {
            if (settled) return;
            lineBuf += decoder.end();
            if (lineBuf.length > 0) {
              const matched = processLine(lineBuf);
              if (matched) {
                finishSseMatch(matched);
                return;
              }
            }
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
          if (total > MAX_RESPONSE_BYTES) {
            req.destroy();
            finishErr(new Error('response_body_too_large'), 'post_send');
            return;
          }
          chunks.push(chunk);
        });
        res.on('end', () => {
          if (settled) return;
          settled = true;
          clearTimers();
          resolve({
            status: statusCode,
            headers: respHeaders,
            body: Buffer.concat(chunks).toString('utf8'),
          });
        });
        res.on('error', (err) => finishErr(err, 'post_send'));
      });

      const remMs = Math.max(50, deadlineMs - Date.now());
      totalTimer = setTimeout(() => {
        req.destroy();
        finishErr(new Error('devtunnel_timeout'), phase);
      }, remMs);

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
              if (method.toUpperCase() === 'POST') {
                phase = 'post_send';
              }
            }
          });
          sock.once('secureConnect', () => {
            onConnected();
            if (method.toUpperCase() === 'POST') {
              phase = 'post_send';
            }
          });
          sock.once('error', onConnected);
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

    if (isHttps && proxyUrl) {
      if (forceFresh) {
        openHttpsViaConnectProxy(proxyUrl, targetHost, port, connectDeadlineMs)
          .then((tlsSock) => {
            const oneShotAgent = new https.Agent({ keepAlive: false });
            oneShotAgent.createConnection = () => tlsSock;
            attachRequest(oneShotAgent);
          })
          .catch((err) => finishErr(err, 'pre_exec'));
      } else {
        attachRequest(getOrCreateProxyKeepAliveAgent(proxyUrl, targetHost, port));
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
  allowStaleSocketRetry = false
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
      false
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
      true
    );
  }
}

function parseRpcResponseBody(text, contentType, expectedRpcId = 1) {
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
    const found = flush();
    if (found) return found;
    throw new Error('Empty or invalid SSE payload');
  }

  const obj = JSON.parse(text);
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) {
    throw new Error('Invalid RPC payload');
  }
  return obj;
}

function parseExecutedFalseBody(bodyText) {
  if (!bodyText) return { executedFalse: false, message: '' };
  let obj;
  try {
    obj = JSON.parse(bodyText);
  } catch {
    return { executedFalse: false, message: '' };
  }
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) {
    return { executedFalse: false, message: '' };
  }
  const errObj = obj.error && typeof obj.error === 'object' ? obj.error : null;
  const errData = errObj && errObj.data && typeof errObj.data === 'object' ? errObj.data : null;
  const message = errObj && errObj.message ? String(errObj.message) : typeof obj.error === 'string' ? obj.error : '';
  const executedFalse = obj.executed === false || Boolean(errData && errData.executed === false);
  return { executedFalse, message };
}

function buildHeaders(tunnel, expectedPc) {
  const headers = {
    'X-Tunnel-Authorization': `tunnel ${tunnel.token}`,
    'X-Tunnel-Skip-AntiPhishing-Page': 'true',
    Accept: 'application/json, text/event-stream',
  };
  if (tunnel.localSecret) headers['X-DKMT-Secret'] = tunnel.localSecret;
  if (expectedPc) headers['X-DKMT-Expected-Computer'] = expectedPc;
  return headers;
}

function detectActualPc(respHeaders, rpcObj) {
  if (respHeaders && respHeaders['x-dkmt-actual-computer']) {
    return String(respHeaders['x-dkmt-actual-computer']).trim();
  }
  if (rpcObj && typeof rpcObj === 'object') {
    if (rpcObj.result && rpcObj.result._dkmt && rpcObj.result._dkmt.pc) {
      return String(rpcObj.result._dkmt.pc).trim();
    }
    if (rpcObj.error && rpcObj.error.data && rpcObj.error.data.actualPc) {
      return String(rpcObj.error.data.actualPc).trim();
    }
  }
  return '';
}

function isWrongPcResponse(expectedPc, respHeaders, rpcObj) {
  const actualPc = detectActualPc(respHeaders, rpcObj);
  if (actualPc && expectedPc && actualPc.toLowerCase() !== expectedPc.toLowerCase()) {
    return { wrong: true, message: `Wrong PC: expected ${expectedPc}, actual ${actualPc}` };
  }
  if (rpcObj && typeof rpcObj === 'object' && rpcObj.error && typeof rpcObj.error === 'object') {
    if (rpcObj.error.code === -32003) {
      return { wrong: true, message: String(rpcObj.error.message || 'Wrong PC') };
    }
    if (rpcObj.error.data && String(rpcObj.error.data.code || '').toUpperCase() === 'WRONG_PC') {
      return { wrong: true, message: String(rpcObj.error.message || 'Wrong PC') };
    }
  }
  return { wrong: false, message: '' };
}

const REFRESHED_TOKENS_BY_ALIAS = new Map();
const DEVTUNNEL_URL_ID_RE = /^https:\/\/([a-z0-9][a-z0-9-]*)-\d+\.([a-z0-9]+)\.devtunnels\.ms(?:\/|$)/i;
const DEVTUNNEL_TID_RE = /^[a-z0-9][a-z0-9-]*\.[a-z0-9]+$/i;

function extractTunnelIdForRefresh(tun) {
  if (!tun) return '';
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

function persistRefreshedTokenToFile(sourceFile, alias, newToken) {
  if (!sourceFile || !fs.existsSync(sourceFile)) return;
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
    const tmpFile = `${sourceFile}.tmp-${process.pid}-${Date.now()}`;
    fs.writeFileSync(tmpFile, `${JSON.stringify(parsed, null, 2)}\n`, 'utf8');
    fs.renameSync(tmpFile, sourceFile);
  } catch {
    // ignore persistence errors on read-only paths
  }
}

function tryAutoRefreshTunnelToken(tun, secrets = null) {
  return new Promise((resolve) => {
    if (!tun || process.env.DKMT_DISABLE_TOKEN_AUTOREFRESH === '1') {
      resolve(false);
      return;
    }
    const tid = extractTunnelIdForRefresh(tun);
    if (!tid) {
      resolve(false);
      return;
    }
    const exe = findDevTunnelCli();
    if (!exe) {
      resolve(false);
      return;
    }
    execFile(
      exe,
      ['token', tid, '--scopes', 'connect', '--json'],
      { timeout: 8000, windowsHide: true, encoding: 'utf8' },
      (err, stdout) => {
        if (err || !stdout) {
          resolve(false);
          return;
        }
        const brace = stdout.indexOf('{');
        if (brace < 0) {
          resolve(false);
          return;
        }
        let newTok = '';
        try {
          const obj = JSON.parse(stdout.slice(brace));
          newTok = String((obj && (obj.token || obj.accessToken)) || '').trim();
          assertHeaderSafeAscii(newTok, 'refreshed tunnel token');
        } catch {
          resolve(false);
          return;
        }
        if (!newTok || newTok === tun.token) {
          resolve(false);
          return;
        }
        tun.token = newTok;
        if (tun.alias) {
          REFRESHED_TOKENS_BY_ALIAS.set(tun.alias.toLowerCase(), { url: tun.url, token: newTok });
        }
        if (Array.isArray(secrets) && !secrets.includes(newTok)) {
          secrets.push(newTok);
        }
        persistRefreshedTokenToFile(tun._sourceFile || '', tun.alias || '', newTok);
        resolve(true);
      }
    );
  });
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

  const lines = [];
  for (let i = 0; i < targets.length; i += 1) {
    const d = targets[i];
    const tun = tunnels.get(d.alias.toLowerCase());
    let statusText = 'Unconfigured (use Remote Desktop Commander fallback)';
    if (tun && tun.url && tun.token) {
      try {
        if (jwtIsExpiring(tun.token)) {
          await tryAutoRefreshTunnelToken(tun);
        }
        let res = await httpRequest('GET', `${tun.url}/health`, buildHeaders(tun), null, 3000, 3000);
        if (res.status === 401 && !res.headers['x-dkmt-actual-computer']) {
          if (await tryAutoRefreshTunnelToken(tun)) {
            res = await httpRequest('GET', `${tun.url}/health`, buildHeaders(tun), null, 3000, 3000);
          }
        }
        if (res.status >= 300 && res.status < 400) {
          statusText = `Offline (Redirect HTTP ${res.status} blocked)`;
        } else if (res.status === 200) {
          const data = JSON.parse(res.body);
          const actualPc = String((data && data.pc) || res.headers['x-dkmt-actual-computer'] || '').trim();
          if (actualPc && actualPc.toLowerCase() !== d.name.toLowerCase()) {
            statusText = 'Misconfigured (Wrong PC)';
          } else if (data && data.ok && actualPc && data.mcpReady) {
            statusText = 'Online (devtunnel)';
          } else if (data && data.ok && actualPc && !data.mcpReady) {
            statusText = 'Degraded (MCP not ready)';
          } else {
            statusText = 'Offline';
          }
        } else {
          statusText = `Offline (HTTP ${res.status}, fallback to Remote Desktop Commander)`;
        }
      } catch {
        statusText = 'Offline (fallback to Remote Desktop Commander)';
      }
    }
    lines.push(`${i + 1}. ${d.alias} (${d.name})\n   Status: ${statusText}`);
  }
  return {
    content: [{ type: 'text', text: lines.length > 0 ? lines.join('\n') : 'No devices configured.' }],
  };
}

function sendResponse(msg) {
  process.stdout.write(`${JSON.stringify(msg)}\n`);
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
          content: [{ type: 'text', text: `Configuration error: ${sanitizeText(err.message)}` }],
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
      if (callerExpected && callerExpected.toLowerCase() !== device.name.toLowerCase()) {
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
    if (!tunnel || !tunnel.url || !tunnel.token) {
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
      if (jwtIsExpiring(tunnel.token)) {
        await tryAutoRefreshTunnelToken(tunnel, secrets);
      }
      let res = await httpRequest(
        'POST',
        `${tunnel.url}/mcp`,
        {
          ...buildHeaders(tunnel, device.name),
          'Content-Type': 'application/json',
        },
        bodyStr,
        effectiveTimeoutMs,
        CONNECT_TIMEOUT_MS,
        1,
        READ_ONLY_TOOLS.has(toolName)
      );
      if (res.status === 401 && !res.headers['x-dkmt-actual-computer']) {
        if (await tryAutoRefreshTunnelToken(tunnel, secrets)) {
          res = await httpRequest(
            'POST',
            `${tunnel.url}/mcp`,
            {
              ...buildHeaders(tunnel, device.name),
              'Content-Type': 'application/json',
            },
            bodyStr,
            effectiveTimeoutMs,
            CONNECT_TIMEOUT_MS,
            1,
            READ_ONLY_TOOLS.has(toolName)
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
                text: `FALLBACK_REQUIRED: devtunnel for ${device.alias} (${device.name}) redirected (HTTP ${res.status}, blocked). Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
              },
            ],
          },
        });
        return;
      }

      if (res.status < 200 || res.status >= 300) {
        const execInfo = parseExecutedFalseBody(res.body);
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
                text: `FALLBACK_REQUIRED: devtunnel for ${device.alias} (${device.name}) returned HTTP ${res.status}. Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
              },
            ],
          },
        });
        return;
      }

      let rpc;
      try {
        rpc = parseRpcResponseBody(res.body, res.headers['content-type'] || '', 1);
      } catch {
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
                text: `FALLBACK_REQUIRED: invalid response from devtunnel for ${device.alias} (${device.name}). Retry via Remote Desktop Commander MCP.`,
              },
            ],
          },
        });
        return;
      }

      const wrongCheck = isWrongPcResponse(device.name, res.headers, rpc);
      if (wrongCheck.wrong) {
        sendResponse({
          jsonrpc: '2.0',
          id,
          error: {
            code: -32003,
            message: sanitizeText(wrongCheck.message, secrets),
            data: { code: 'WRONG_PC', executed: false },
          },
        });
        return;
      }

      if (Object.prototype.hasOwnProperty.call(rpc, 'result')) {
        sendResponse({ jsonrpc: '2.0', id, result: rpc.result });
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
              text: `FALLBACK_REQUIRED: invalid response from devtunnel for ${device.alias} (${device.name}). Retry via Remote Desktop Commander MCP.`,
            },
          ],
        },
      });
    } catch (err) {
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
              text: `FALLBACK_REQUIRED: devtunnel for ${device.alias} (${device.name}) is unreachable (${safeErr}). Retry tool "${toolName}" via Remote Desktop Commander MCP with the verified deviceId.`,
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
