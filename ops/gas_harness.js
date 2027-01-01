'use strict';
// wp1851: do gia GAS va ca hanh vi cho ma registry cua 2.21.2q (props_, cfg_, rootId_, qEsc_, regSS_).
// Chay: node ops/gas_harness.js <tep .gs> <tep ca .json>
// In dung mot dong JSON {"ket_qua":[{"id":..,"ket":"DAT"|"DO","ly_do":..}]}; rc 0 khi chay het moi ca (ke ca ca DO),
// rc 2 kem dong "HA TANG: .." tren stderr khi tep ca sai khuon hay tep .gs khong bien dich, khong nap duoc (khong in ket_qua).
// Pham vi so (va chi chung nay): gia tri tra hay thong diep loi nem (kem danh tinh loi goc khi ca khai), day loi goi do gia
// (ten va doi so, dung thu tu), kho Script Properties va V211_.props sau lan goi. Bo nay kiem hanh vi da khai cua ma kho;
// no khong phai hang rao chong ma co y lua bo kiem.
const fs = require('fs');
const vm = require('vm');

const HAM = ['props_', 'cfg_', 'rootId_', 'qEsc_', 'regSS_'];
const DUONG = ['PropertiesService.getScriptProperties', 'kho.getProperties', 'kho.getProperty', 'kho.setProperty',
  'SpreadsheetApp.openById', 'SpreadsheetApp.create', 'Drive.Files.list', 'Drive.Files.update', 'ensureRegTabs_'];
const KHOA_CA = ['id', 'mo_ta', 'ham', 'doi_so', 'fx', 'mong'];
const KHOA_FX = ['props', 'v211_props', 'req', 'config_root', 'sach', 'tim', 'tao_id', 'nem'];
const KHOA_MONG = ['tra', 'nem', 'la_v211_props', 'seq', 'props_sau', 'v211_props_sau'];
const GIAY_MOT_CA = 2000;

class LoiCa extends Error {}
const loi = m => { throw new LoiCa(m); };
const laDT = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const laVoHuong = x => x === null || typeof x === 'string' || typeof x === 'boolean' || (Number.isSafeInteger(x) && !Object.is(x, -0));
const coKhoa = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

function chiKhoa(o, ds, ten, batBuoc) {
  if (!laDT(o)) loi(ten + ' phai la doi tuong');
  for (const k of Object.keys(o)) if (!ds.includes(k)) loi(ten + ' co khoa la: ' + k);
  for (const k of batBuoc) if (!coKhoa(o, k)) loi(ten + ' thieu khoa: ' + k);
}
function bangChuoi(o, ten) {
  if (!laDT(o)) loi(ten + ' phai la doi tuong');
  for (const k of Object.keys(o)) if (typeof o[k] !== 'string') loi(ten + '.' + k + ' phai la chuoi');
}
function dsChuoi(x, ten) {
  if (!Array.isArray(x) || !x.every(s => typeof s === 'string') || new Set(x).size !== x.length) loi(ten + ' phai la mang chuoi khong trung');
}
const laBang = o => laDT(o) && !coKhoa(o, '$k') && !coKhoa(o, '$sach') && Object.values(o).every(laVoHuong);
const bangVoHuong = (o, ten) => laBang(o) || loi(ten + ' phai la bang gia tri vo huong');
// mong.tra: vo huong, mang, doi tuong; hai dau rieng {"$k":"undefined"} va {"$sach":"<ID>"} phai dung mot minh.
function kiemTra(x, ten) {
  if (laVoHuong(x)) return;
  if (typeof x !== 'object') loi(ten + ' co so khong phai nguyen an toan (hay -0)');
  if (!Array.isArray(x) && (coKhoa(x, '$k') || coKhoa(x, '$sach'))) {
    if (Object.keys(x).length !== 1 || (x.$k !== 'undefined' && typeof x.$sach !== 'string')) loi(ten + ' co dau rieng sai khuon');
    return;
  }
  for (const k of Object.keys(x)) kiemTra(x[k], ten + '.' + k);
}

function kiemCa(ca, daCo) {
  chiKhoa(ca, KHOA_CA, 'ca', KHOA_CA);
  if (typeof ca.id !== 'string' || !/^[A-Z][0-9]{2}$/.test(ca.id)) loi('id ca sai: ' + JSON.stringify(ca.id));
  if (daCo.has(ca.id)) loi('id ca trung: ' + ca.id);
  daCo.add(ca.id);
  const t = ca.id + ': ';
  if (typeof ca.mo_ta !== 'string' || !ca.mo_ta.trim()) loi(t + 'mo_ta rong');
  if (!HAM.includes(ca.ham)) loi(t + 'ham la: ' + ca.ham);
  if (!Array.isArray(ca.doi_so) || !ca.doi_so.every(laVoHuong)) loi(t + 'doi_so phai la mang gia tri vo huong');
  const fx = ca.fx;
  chiKhoa(fx, KHOA_FX, t + 'fx', []);
  if (coKhoa(fx, 'props')) bangChuoi(fx.props, t + 'fx.props');
  if (coKhoa(fx, 'v211_props') && fx.v211_props !== null) bangVoHuong(fx.v211_props, t + 'fx.v211_props');
  for (const k of ['req', 'config_root', 'tao_id']) if (coKhoa(fx, k) && typeof fx[k] !== 'string') loi(t + 'fx.' + k + ' phai la chuoi');
  if (coKhoa(fx, 'sach')) dsChuoi(fx.sach, t + 'fx.sach');
  if (coKhoa(fx, 'tim') && fx.tim !== null) dsChuoi(fx.tim, t + 'fx.tim');
  if (coKhoa(fx, 'nem')) {
    bangChuoi(fx.nem, t + 'fx.nem');
    for (const k of Object.keys(fx.nem)) {
      const m = /^(.+)#([1-9][0-9]*)$/.exec(k);
      if (!m || !DUONG.includes(m[1])) loi(t + 'khoa nem sai: ' + k);
    }
  }
  const m = ca.mong;
  chiKhoa(m, KHOA_MONG, t + 'mong', ['seq', 'props_sau', 'v211_props_sau']);
  if (coKhoa(m, 'tra') === coKhoa(m, 'nem')) loi(t + 'mong phai co dung mot trong tra, nem');
  if (coKhoa(m, 'nem')) {
    chiKhoa(m.nem, ['thong_diep', 'goc'], t + 'mong.nem', ['thong_diep']);
    if (typeof m.nem.thong_diep !== 'string') loi(t + 'mong.nem.thong_diep');
    if (coKhoa(m.nem, 'goc') && m.nem.goc !== true) loi(t + 'mong.nem.goc chi nhan true');
  }
  if (coKhoa(m, 'tra')) kiemTra(m.tra, t + 'mong.tra');
  if (coKhoa(m, 'la_v211_props') && !(m.la_v211_props === true && coKhoa(m, 'tra'))) loi(t + 'mong.la_v211_props chi nhan true, di cung tra');
  if (!Array.isArray(m.seq) || !m.seq.every(s => typeof s === 'string')) loi(t + 'mong.seq phai la mang chuoi');
  bangChuoi(m.props_sau, t + 'mong.props_sau');
  if (m.v211_props_sau !== null) bangVoHuong(m.v211_props_sau, t + 'mong.v211_props_sau');
}

// Chuoi chuan hoa: khoa sap xep, moi khoa rieng (ke ca "__proto__") deu co mat. Ve ky vong qua chuanMong, ve thuc qua ma().
const loaiCua = v => Object.prototype.toString.call(v).slice(8, -1);
const chuanDT = (o, f) => '{' + Object.keys(o).sort().map(k => JSON.stringify(k) + ':' + f(o[k])).join(',') + '}';
function chuanMong(x) {
  if (Array.isArray(x)) return '[' + x.map(chuanMong).join(',') + ']';
  return laDT(x) ? chuanDT(x, chuanMong) : JSON.stringify(x);
}
// ma(v) giu kieu: Error, Date, Map, Set, RegExp, lo cua mang thua, vong, -0, .. ra the {"$k":<loai>,"v":..}, khong bang ky vong nao.
function taoMa(sheets) {
  const the = (k, v) => '{"$k":' + JSON.stringify(k) + (v === undefined ? '' : ',"v":' + v) + '}';
  return function ma(v, to = []) {
    if (v === undefined) return the('undefined');
    if (typeof v === 'number' && (!Number.isFinite(v) || Object.is(v, -0))) return the('so', JSON.stringify(Object.is(v, -0) ? '-0' : String(v)));
    if (v === null || ['string', 'number', 'boolean'].includes(typeof v)) return JSON.stringify(v);
    if (typeof v !== 'object') return the(typeof v, JSON.stringify(String(v)));
    if (sheets.has(v)) return '{"$sach":' + JSON.stringify(sheets.get(v)) + '}';
    if (to.includes(v)) return the('vong');
    const con = x => ma(x, [...to, v]), loai = loaiCua(v), goc = Object.getPrototypeOf(v);
    if (Array.isArray(v)) return '[' + Array.from({ length: v.length }, (_, i) => coKhoa(v, i) ? con(v[i]) : the('lo')).join(',') + ']';
    if (loai === 'Map' || loai === 'Set') return the(loai, '[' + [...v].map(con).join(',') + ']');
    if (loai !== 'Object') return the(loai, JSON.stringify(loai === 'Date' ? String(v.getTime()) : String(v)));
    const thuong = (goc === null || Object.getPrototypeOf(goc) === null) && !coKhoa(v, '$k') && !coKhoa(v, '$sach');
    return thuong ? chuanDT(v, con) : the('Object', chuanDT(v, con));
  };
}
// Doc hay ma hoa trang thai sau loi goi ma nem thi ca ay lech (DO), khong lam chet ca luot.
const thu = f => { try { return f(); } catch (e) { return 'khong doc duoc: ' + String(e && e.message); } };

function chayCa(script, ca) {
  const fx = ca.fx, seq = [], sheets = new Map(), demNem = Object.create(null);
  const ma = taoMa(sheets);
  const fmt = a => sheets.has(a) ? 'sach[' + sheets.get(a) + ']' : (a === undefined ? 'undefined' : ma(a));
  let loiGoc = null;
  function goi(duong, args) {
    seq.push(duong + '(' + args.map(fmt).join(', ') + ')');
    demNem[duong] = (demNem[duong] || 0) + 1;
    const k = duong + '#' + demNem[duong];
    if (fx.nem && coKhoa(fx.nem, k)) { loiGoc = new Error(fx.nem[k]); throw loiGoc; }
  }
  const kho = Object.create(null);
  for (const k of Object.keys(fx.props || {})) kho[k] = fx.props[k];
  const tapSach = new Set(fx.sach || []);
  function sheet(id) {
    const s = { getId() { seq.push('sach[' + id + '].getId()'); return id; } };
    sheets.set(s, id);
    return s;
  }
  const khoGia = {
    getProperties(...a) { goi('kho.getProperties', a); return JSON.parse(JSON.stringify(kho)); },
    getProperty(...a) { goi('kho.getProperty', a); const k = String(a[0]); return k in kho ? kho[k] : null; },
    setProperty(...a) { goi('kho.setProperty', a); kho[String(a[0])] = String(a[1]); return khoGia; },
  };
  const gia = {
    PropertiesService: { getScriptProperties(...a) { goi('PropertiesService.getScriptProperties', a); return khoGia; } },
    SpreadsheetApp: {
      openById(...a) { goi('SpreadsheetApp.openById', a); if (!tapSach.has(a[0])) { loiGoc = new Error('khong mo duoc ' + a[0]); throw loiGoc; } return sheet(a[0]); },
      create(...a) { goi('SpreadsheetApp.create', a); return sheet(coKhoa(fx, 'tao_id') ? fx.tao_id : 'SS_TAO'); },
    },
    Drive: { Files: {
      list(...a) { goi('Drive.Files.list', a); return fx.tim === null ? {} : { files: (fx.tim || []).map(id => ({ id })) }; },
      update(...a) { goi('Drive.Files.update', a); return { id: a[1] }; },
    } },
    ensureRegTabs_(...a) { goi('ensureRegTabs_', a); },
  };
  // Loi tu day toi truoc loi goi ham (nap .gs, thieu V211_ hay _REQ_REGISTRY_ID_) di ra main thanh HA TANG, rc 2.
  const ctx = vm.createContext({});
  const g = vm.runInContext('globalThis', ctx), docTrongCtx = vm.runInContext('JSON.parse', ctx);
  script.runInContext(ctx, { timeout: GIAY_MOT_CA });
  for (const k of Object.keys(gia)) g[k] = gia[k];
  const goc = coKhoa(fx, 'config_root') ? fx.config_root : 'ROOT_CFG';
  g.CONFIG = { get ROOT_FOLDER_ID() { seq.push('CONFIG.ROOT_FOLDER_ID'); return goc; } };
  g.__v = coKhoa(fx, 'v211_props') ? docTrongCtx(JSON.stringify(fx.v211_props)) : null;
  g.__r = coKhoa(fx, 'req') ? fx.req : '';
  vm.runInContext('"use strict"; V211_.props = __v; _REQ_REGISTRY_ID_ = __r; delete globalThis.__v; delete globalThis.__r;', ctx);
  g.__a = docTrongCtx(JSON.stringify(ca.doi_so));
  let tra, nem = null;
  try { tra = vm.runInContext(ca.ham + '.apply(null, __a)', ctx, { timeout: GIAY_MOT_CA }); }
  catch (e) { nem = { e }; }
  delete g.__a;
  const m = ca.mong, lech = [], v211 = () => vm.runInContext('V211_.props', ctx, { timeout: GIAY_MOT_CA });
  if (nem) {
    const laLoi = loaiCua(nem.e) === 'Error', td = laLoi ? thu(() => String(nem.e.message)) : thu(() => ma(nem.e));
    if (laLoi && nem.e.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT') lech.push('qua ' + GIAY_MOT_CA + ' ms');
    else if (!coKhoa(m, 'nem')) lech.push('nem ' + JSON.stringify(td) + ' thay vi tra');
    else {
      if (!laLoi) lech.push('nem gia tri khong phai Error: ' + td);
      else if (td !== m.nem.thong_diep) lech.push('thong diep ' + JSON.stringify(td) + ' khac ' + JSON.stringify(m.nem.thong_diep));
      if (m.nem.goc && (loiGoc === null || nem.e !== loiGoc)) lech.push('khong phai loi goc cua do gia');
    }
  } else if (coKhoa(m, 'nem')) lech.push('tra thay vi nem');
  else {
    const a = thu(() => ma(tra)), b = chuanMong(m.tra);
    if (a !== b) lech.push('tra ' + a + ' khac ' + b);
    if (m.la_v211_props && thu(() => tra === v211()) !== true) lech.push('gia tri tra khong phai V211_.props');
  }
  if (JSON.stringify(seq) !== JSON.stringify(m.seq)) lech.push('seq ' + JSON.stringify(seq) + ' khac ' + JSON.stringify(m.seq));
  const ps = chuanMong(kho), pm = chuanMong(m.props_sau);
  if (ps !== pm) lech.push('props_sau ' + ps + ' khac ' + pm);
  const vs = thu(() => ma(v211())), vmg = chuanMong(m.v211_props_sau);
  if (vs !== vmg) lech.push('v211_props_sau ' + vs + ' khac ' + vmg);
  return lech.length ? { id: ca.id, ket: 'DO', ly_do: lech.join('; ') } : { id: ca.id, ket: 'DAT', ly_do: '' };
}

function main(argv) {
  if (argv.length !== 2) { process.stderr.write('cu phap: node ops/gas_harness.js <tep .gs> <tep ca .json>\n'); return 2; }
  let ket_qua;
  try {
    const script = new vm.Script(fs.readFileSync(argv[0], 'utf8'), { filename: argv[0] });
    const ds = JSON.parse(fs.readFileSync(argv[1], 'utf8'));
    if (!Array.isArray(ds) || !ds.length) loi('tep ca phai la mang khac rong');
    const daCo = new Set();
    for (const ca of ds) kiemCa(ca, daCo);
    ket_qua = ds.map(ca => chayCa(script, ca));
  } catch (e) {
    process.stderr.write('HA TANG: ' + (e instanceof LoiCa ? e.message : (e && e.name) + ': ' + (e && e.message)) + '\n');
    return 2;
  }
  process.stdout.write(JSON.stringify({ ket_qua }) + '\n');
  return 0;
}

process.exitCode = main(process.argv.slice(2));
