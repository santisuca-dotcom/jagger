from flask import Flask, jsonify, request, render_template_string
import json, os, threading
from datetime import datetime

app = Flask(__name__)
lock = threading.Lock()

DATA_FILE = 'data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {'transactions': [], 'tx_id_counter': 0, 'tarjetas': {}, 'tarjetas_conf': []}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Ranking VIP</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Rajdhani:wght@400;500;600&display=swap');
:root {
  --gold:#c9a227; --gold-light:#e8c84a; --gold-dim:#7a6010;
  --black:#080808; --surface:#111; --border:#2a2a2a;
  --text:#f0ece0; --text-dim:#555; --danger:#a83030;
  --white:#ffffff; --green:#2ecc71;
}
*{box-sizing:border-box;margin:0;padding:0;}
body{background:var(--black);color:var(--text);font-family:'Rajdhani',sans-serif;min-height:100vh;}

.tabs-bar{display:flex;background:#0a0a0a;border-bottom:1px solid #222;position:sticky;top:0;z-index:100;}
.tab-btn{flex:1;padding:13px 6px;text-align:center;cursor:pointer;font-family:'Rajdhani',sans-serif;font-size:12px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:var(--text-dim);background:none;border:none;border-bottom:2px solid transparent;transition:all .2s;}
.tab-btn:hover{color:#999;}
.tab-btn.active{color:var(--gold);border-bottom:2px solid var(--gold);}
.tab-btn .dot{display:inline-block;width:5px;height:5px;border-radius:50%;background:var(--gold);margin-left:5px;vertical-align:middle;animation:blink 2s infinite;}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
body.modo-presentacion .tab-btn-caja{display:none;}
body.modo-presentacion .status-bar{display:none;}
body.modo-presentacion .config-panel{display:none;}
body.modo-presentacion .tabs-bar{display:none;}

.screen{display:none;padding:22px 26px 70px;}
.screen.active{display:block;}

/* CONFIG PANEL */
.config-panel{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px 18px;margin-bottom:20px;}
.config-title{color:var(--gold-dim);font-size:10px;letter-spacing:2px;text-transform:uppercase;margin-bottom:10px;}
.config-row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;}
.config-label{color:var(--text-dim);font-size:12px;white-space:nowrap;}
.config-input{flex:1;min-width:180px;background:#0d0d0d;border:1px solid var(--border);border-radius:6px;color:var(--text);padding:8px 12px;font-family:'Rajdhani',sans-serif;font-size:14px;}
.config-input:focus{outline:none;border-color:var(--gold);}
.btn-pres{background:var(--gold);color:#000;border:none;border-radius:6px;padding:9px 20px;font-family:'Rajdhani',sans-serif;font-size:13px;font-weight:700;letter-spacing:1px;cursor:pointer;white-space:nowrap;transition:background .15s;}
.btn-pres:hover{background:var(--gold-light);}
.btn-reset{background:transparent;color:#555;border:1px solid #222;border-radius:6px;padding:9px 16px;font-family:'Rajdhani',sans-serif;font-size:13px;cursor:pointer;white-space:nowrap;transition:all .15s;}
.btn-reset:hover{border-color:var(--danger);color:#cc4444;}

/* RANKING */
.pres-header{text-align:center;margin-bottom:28px;}
.pres-logo{font-family:'Oswald',sans-serif;font-size:36px;font-weight:700;color:var(--white);letter-spacing:4px;text-transform:uppercase;}
.pres-logo span{color:var(--gold);}
.pres-line{height:1px;background:linear-gradient(to right,transparent,var(--gold),transparent);margin:10px auto;max-width:420px;}
.live-badge{display:inline-flex;align-items:center;gap:6px;border:1px solid #2a2a2a;border-radius:20px;padding:4px 14px;font-size:11px;color:#777;letter-spacing:1px;margin-top:6px;}
.live-dot{width:6px;height:6px;border-radius:50%;background:#3a9a5a;animation:blink 1.5s infinite;}
.ranking-wrap{max-width:100%;margin:0;padding:0 10px;}
.rank-header{display:grid;grid-template-columns:100px 1fr 130px 180px;background:#0d0d0d;border:1px solid #2a2a2a;border-radius:8px 8px 0 0;padding:12px 30px;margin-bottom:3px;}
.rank-header span{font-family:'Oswald',sans-serif;font-size:13px;font-weight:500;letter-spacing:2px;text-transform:uppercase;color:var(--gold-dim);}
.rank-header .col-r{text-align:right;}
.rank-rows{display:flex;flex-direction:column;gap:4px;}
.rank-row{display:grid;grid-template-columns:100px 1fr 130px 180px;align-items:center;background:var(--surface);border:1px solid #1e1e1e;border-radius:6px;padding:20px 30px;transition:border-color .3s;}
.rank-row.rank-1{background:#0d0b00;border-color:var(--gold-dim);}
.rank-row.flash{animation:flashIn .5s ease;}
@keyframes flashIn{0%{background:#1a1500}100%{background:inherit}}
.rank-row.rank-1.flash{animation:flashIn1 .5s ease;}
@keyframes flashIn1{0%{background:#2a2000}100%{background:#0d0b00}}
.col-puesto{font-family:'Oswald',sans-serif;font-size:28px;font-weight:700;color:#444;}
.rank-row.rank-1 .col-puesto{color:var(--gold);font-size:34px;}
.rank-row.rank-2 .col-puesto{color:#aaa;}
.rank-row.rank-3 .col-puesto{color:#8a6a40;}
.col-nombre{font-family:'Oswald',sans-serif;font-size:30px;font-weight:600;color:var(--white);}
.rank-row.rank-1 .col-nombre{font-size:36px;}
.col-mesa{font-family:'Oswald',sans-serif;font-size:18px;color:#555;}
.col-total{font-family:'Oswald',sans-serif;font-size:30px;font-weight:700;color:var(--gold);text-align:right;}
.rank-row.rank-1 .col-total{font-size:38px;}
.btn-exit-float{display:none;position:fixed;top:12px;left:16px;z-index:9999;background:transparent;color:#1c1c1c;border:none;font-size:22px;font-family:'Oswald',sans-serif;font-weight:300;cursor:pointer;padding:4px 8px;transition:color .3s;line-height:1;}
.btn-exit-float:hover{color:#555;}
body.modo-presentacion .btn-exit-float{display:block;}
.empty-msg{text-align:center;color:#222;font-size:15px;padding:70px 20px;letter-spacing:2px;font-family:'Oswald',sans-serif;}
.premio-wrap{text-align:center;margin-top:36px;padding-bottom:20px;}
.premio-box{display:inline-block;background:transparent;color:var(--gold);font-family:'Rajdhani',sans-serif;font-size:22px;font-weight:600;letter-spacing:.5px;padding:14px 44px;border-radius:6px;border:1px solid var(--gold-dim);}
.premio-box:empty{display:none;}

/* CAJA */
.caja-header-row{display:flex;align-items:center;gap:12px;margin-bottom:20px;}
.caja-badge{background:var(--gold);color:#000;border-radius:6px;padding:5px 14px;font-family:'Oswald',sans-serif;font-size:13px;letter-spacing:2px;font-weight:600;}
.caja-title{font-family:'Oswald',sans-serif;font-size:20px;color:var(--white);letter-spacing:1px;}
.scan-hint{display:flex;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px 18px;margin-bottom:16px;color:var(--text-dim);font-size:13px;letter-spacing:1px;}
.scan-hint.esperando{border-color:var(--gold-dim);color:var(--gold);}
.scan-icon{font-size:20px;opacity:.4;}
.scan-hint.esperando .scan-icon{opacity:1;animation:blink .6s infinite;}
.tarjeta-card{background:#0a1200;border:1px solid #1a3a00;border-radius:10px;padding:16px 20px;margin-bottom:16px;display:none;}
.tarjeta-card.visible{display:block;}
.tarjeta-card.sin-saldo{background:#120000;border-color:#3a0000;}
.tarjeta-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;}
.tarjeta-mesa-label{color:#3a6a00;font-size:11px;letter-spacing:2px;text-transform:uppercase;}
.tarjeta-card.sin-saldo .tarjeta-mesa-label{color:#6a2000;}
.tarjeta-mesa-num{font-family:'Oswald',sans-serif;font-size:28px;color:var(--green);font-weight:700;}
.tarjeta-card.sin-saldo .tarjeta-mesa-num{color:var(--danger);}
.tarjeta-saldo-wrap{text-align:right;}
.tarjeta-saldo-label{color:#3a6a00;font-size:10px;letter-spacing:1px;text-transform:uppercase;}
.tarjeta-saldo{font-family:'Oswald',sans-serif;font-size:26px;color:var(--green);font-weight:700;}
.tarjeta-card.sin-saldo .tarjeta-saldo{color:var(--danger);}
.tarjeta-bar-wrap{height:4px;background:#1a1a1a;border-radius:2px;}
.tarjeta-bar{height:4px;background:var(--green);border-radius:2px;transition:width .5s ease;}
.tarjeta-card.sin-saldo .tarjeta-bar{background:var(--danger);}
.tarjeta-nombre{margin-top:10px;font-size:13px;color:#3a5a00;}
.tarjeta-nombre span{color:#aaddaa;font-weight:600;}
.form-card{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:20px;margin-bottom:18px;}
.field-label{color:var(--text-dim);font-size:10px;letter-spacing:2px;text-transform:uppercase;margin-bottom:6px;display:block;}
.field-input{width:100%;background:#0d0d0d;border:1px solid var(--border);border-radius:7px;color:var(--text);padding:11px 13px;font-family:'Rajdhani',sans-serif;font-size:15px;font-weight:500;transition:border-color .2s;margin-bottom:14px;}
.field-input:focus{outline:none;border-color:var(--gold);}
.field-input::placeholder{color:#333;}
.hint-miles{color:#3a3a00;font-size:11px;margin-top:-10px;margin-bottom:10px;}
.hint-miles.ok{color:#3a6a00;}
.btn-row{display:flex;gap:10px;}
.btn-add{background:var(--gold);color:#000;border:none;border-radius:7px;padding:12px 22px;font-family:'Rajdhani',sans-serif;font-size:15px;font-weight:700;letter-spacing:1px;text-transform:uppercase;cursor:pointer;flex:1;transition:background .15s,transform .1s;}
.btn-add:hover{background:var(--gold-light);}
.btn-add:active{transform:scale(.97);}
.btn-add:disabled{background:#2a2a2a;color:#555;cursor:not-allowed;}
.section-label{color:#2a2a2a;font-size:10px;letter-spacing:2px;text-transform:uppercase;margin-bottom:10px;}
.tx-list{display:flex;flex-direction:column;gap:6px;max-height:240px;overflow-y:auto;}
.tx-list::-webkit-scrollbar{width:3px;}
.tx-list::-webkit-scrollbar-thumb{background:#2a2a2a;border-radius:3px;}
.tx-item{display:flex;justify-content:space-between;align-items:center;background:var(--surface);border:1px solid #1a1a1a;border-radius:7px;padding:10px 14px;}
.tx-info{flex:1;}
.tx-name{font-size:14px;font-weight:500;color:var(--text);}
.tx-meta{font-size:11px;color:#3a3a3a;margin-top:1px;}
.tx-right{display:flex;align-items:center;gap:10px;}
.tx-amount{font-family:'Oswald',sans-serif;font-size:16px;color:var(--gold);}
.btn-del{background:none;border:1px solid #2a1a1a;color:#4a2a2a;border-radius:5px;padding:4px 8px;font-size:12px;cursor:pointer;transition:all .15s;}
.btn-del:hover{border-color:var(--danger);color:#cc4444;}
.caja-total-bar{background:var(--surface);border:1px solid #1e1a00;border-radius:8px;padding:13px 18px;display:flex;justify-content:space-between;align-items:center;margin-top:14px;}
.caja-total-label{color:#444;font-size:11px;letter-spacing:2px;text-transform:uppercase;}
.caja-total-val{font-family:'Oswald',sans-serif;font-size:24px;color:var(--gold);}
.no-tx{color:#1e1e1e;font-size:13px;padding:14px 0;letter-spacing:1px;}

/* CONFIGURACION TARJETAS */
.conf-header{margin-bottom:24px;}
.conf-title{font-family:'Oswald',sans-serif;font-size:22px;color:var(--white);letter-spacing:1px;margin-bottom:6px;}
.conf-sub{color:var(--text-dim);font-size:13px;line-height:1.6;}
.tarjetas-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin-bottom:24px;}
.tarjeta-conf{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px 16px;}
.tarjeta-conf.configurada{border-color:#2a3a00;background:#0a0f00;}
.tc-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;}
.tc-num{font-family:'Oswald',sans-serif;font-size:16px;color:var(--gold-dim);font-weight:600;}
.tarjeta-conf.configurada .tc-num{color:var(--gold);}
.tc-status{font-size:10px;letter-spacing:1px;color:#2a2a2a;text-transform:uppercase;}
.tarjeta-conf.configurada .tc-status{color:#3a6a00;}
.tc-btns{display:flex;gap:6px;align-items:center;}
.tc-scan-btn{background:#1a1a1a;color:#555;border:1px solid #2a2a2a;border-radius:5px;padding:4px 10px;font-size:11px;cursor:pointer;font-family:'Rajdhani',sans-serif;font-weight:600;letter-spacing:1px;transition:all .15s;}
.tc-scan-btn:hover{border-color:var(--gold-dim);color:var(--gold);}
.tc-scan-btn.activo{border-color:var(--gold);color:var(--gold);animation:blink .6s infinite;}
.tc-clear-btn{background:none;color:#2a2a2a;border:1px solid #1a1a1a;border-radius:5px;padding:4px 8px;font-size:11px;cursor:pointer;transition:all .15s;}
.tc-clear-btn:hover{border-color:var(--danger);color:#cc4444;}
.tc-fields{display:grid;grid-template-columns:1fr 1fr;gap:8px;}
.tc-field{display:flex;flex-direction:column;gap:4px;}
.tc-label{font-size:9px;letter-spacing:1px;color:var(--text-dim);text-transform:uppercase;}
.tc-input{background:#0d0d0d;border:1px solid var(--border);border-radius:5px;color:var(--text);padding:7px 10px;font-family:'Rajdhani',sans-serif;font-size:14px;font-weight:500;width:100%;}
.tc-input:focus{outline:none;border-color:var(--gold);}
.tc-input::placeholder{color:#333;}
.tc-code{font-size:10px;color:#2a2a2a;margin-top:6px;font-family:monospace;}
.tarjeta-conf.configurada .tc-code{color:#2a4a00;}
.tc-saldo-bar{margin-top:8px;}
.tc-saldo-info{display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px;}
.tc-saldo-used{color:var(--danger);}
.tc-saldo-left{color:var(--green);}
.tc-bar-wrap{height:3px;background:#1a1a1a;border-radius:2px;}
.tc-bar-fill{height:3px;background:var(--green);border-radius:2px;transition:width .5s;}
.conf-actions{display:flex;gap:10px;flex-wrap:wrap;}
.btn-guardar-conf{background:var(--gold);color:#000;border:none;border-radius:7px;padding:12px 30px;font-family:'Rajdhani',sans-serif;font-size:15px;font-weight:700;letter-spacing:1px;cursor:pointer;transition:background .15s;}
.btn-guardar-conf:hover{background:var(--gold-light);}
.btn-limpiar-conf{background:transparent;color:#555;border:1px solid #222;border-radius:7px;padding:12px 20px;font-family:'Rajdhani',sans-serif;font-size:14px;cursor:pointer;transition:all .15s;}
.btn-limpiar-conf:hover{border-color:var(--danger);color:#cc4444;}

.status-bar{position:fixed;bottom:0;left:0;right:0;background:#050505;border-top:1px solid #141414;padding:6px 18px;display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#2a2a2a;letter-spacing:1px;z-index:200;}
.status-ok{color:#3a6a3a;}
.status-err{color:var(--danger);}
.toast{position:fixed;bottom:40px;left:50%;transform:translateX(-50%);background:#1a2a00;border:1px solid #3a6a00;color:var(--green);padding:10px 24px;border-radius:8px;font-size:14px;font-weight:600;z-index:9999;opacity:0;transition:opacity .3s;pointer-events:none;white-space:nowrap;}
.toast.show{opacity:1;}
.toast.error{background:#2a0000;border-color:#6a0000;color:#ff6666;}
</style>
</head>
<body>

<div class="tabs-bar">
  <button class="tab-btn active" onclick="showTab('pantalla')" id="tbtn-pantalla">Pantalla <span class="dot"></span></button>
  <button class="tab-btn tab-btn-caja" onclick="showTab('caja1')" id="tbtn-caja1">Caja 1</button>
  <button class="tab-btn tab-btn-caja" onclick="showTab('caja2')" id="tbtn-caja2">Caja 2</button>
  <button class="tab-btn tab-btn-caja" onclick="showTab('caja3')" id="tbtn-caja3">Caja 3</button>
  <button class="tab-btn tab-btn-caja" onclick="showTab('config')" id="tbtn-config">Tarjetas</button>
</div>

<!-- PANTALLA -->
<div id="tab-pantalla" class="screen active">
  <div class="config-panel">
    <div class="config-title">Configuracion de pantalla</div>
    <div class="config-row">
      <span class="config-label">Premio:</span>
      <input class="config-input" id="msg-input" type="text" placeholder="Ej: El ganador se lleva una botella gratis" oninput="updateMsg()" />
      <button class="btn-pres" onclick="activarPresentacion()">Modo Presentacion</button>
      <button class="btn-reset" onclick="resetNoche()">Resetear noche</button>
    </div>
  </div>
  <div class="pres-header">
    <div class="pres-logo">RANKING <span>VIP</span></div>
    <div class="pres-line"></div>
    <div class="live-badge"><span class="live-dot"></span> EN VIVO</div>
  </div>
  <div class="ranking-wrap">
    <div class="rank-header" id="rank-header" style="display:none">
      <span>PUESTO</span><span>NOMBRE</span><span>MESA</span><span class="col-r">TOTAL</span>
    </div>
    <div class="rank-rows" id="rank-rows"></div>
    <div id="empty-msg" class="empty-msg">Aun no hay consumos registrados</div>
  </div>
  <div class="premio-wrap"><div class="premio-box" id="premio-box"></div></div>
</div>

<button class="btn-exit-float" onclick="salirPresentacion()">&lt;</button>

<div id="tab-caja1" class="screen"><div id="caja-inner-1"></div></div>
<div id="tab-caja2" class="screen"><div id="caja-inner-2"></div></div>
<div id="tab-caja3" class="screen"><div id="caja-inner-3"></div></div>

<!-- CONFIGURACION TARJETAS -->
<div id="tab-config" class="screen">
  <div class="conf-header">
    <div class="conf-title">Configuracion de Tarjetas</div>
    <div class="conf-sub">
      1. Hace click en LEER de cada tarjeta y pasala por el lector — queda vinculada automaticamente.<br>
      2. Asigna la mesa y el saldo inicial en miles (escribi 50 = $50.000).<br>
      3. Guarda la configuracion antes de empezar la noche.
    </div>
  </div>
  <div class="tarjetas-grid" id="tarjetas-grid"></div>
  <div class="conf-actions">
    <button class="btn-guardar-conf" onclick="guardarTarjetas()">Guardar configuracion</button>
    <button class="btn-limpiar-conf" onclick="limpiarTarjetas()">Limpiar todo</button>
  </div>
</div>

<div class="status-bar">
  <span id="status-txt">Conectando...</span>
  <span id="last-update"></span>
</div>
<div class="toast" id="toast"></div>

<script>
let txData = [];
let tarjetasData = {};
let prevIds = new Set();
let confTarjetas = Array.from({length:30}, (_,i) => ({slot:i+1, codigo:'', mesa:'', saldo_inicial:''}));
let scanSlotActivo = null;
let cajaFocus = 0;

// Buffer global para capturar el lector de tarjeta
let globalBuffer = '';
let globalTimeout = null;

document.addEventListener('keydown', (e) => {
  // Detectar caja activa
  ['caja1','caja2','caja3'].forEach((s,i) => {
    if (document.getElementById('tab-'+s) && document.getElementById('tab-'+s).classList.contains('active')) cajaFocus = i+1;
  });
  // En pestaña config, capturar para vincular slot
  const enConfig = document.getElementById('tab-config') && document.getElementById('tab-config').classList.contains('active');

  // No interferir si el foco esta en un input de texto
  const active = document.activeElement;
  const inputsNormales = ['name1','name2','name3','amount1','amount2','amount3'];
  if (active && inputsNormales.includes(active.id)) return;
  if (active && active.classList && (active.classList.contains('tc-input') || active.classList.contains('config-input'))) return;

  if (e.key === 'Enter') {
    if (globalBuffer.length > 1) {
      const codigo = globalBuffer.trim();
      if (enConfig && scanSlotActivo !== null) {
        // Vincular al slot activo
        confTarjetas[scanSlotActivo].codigo = codigo;
        const btn = document.getElementById('scan-btn-'+scanSlotActivo);
        if (btn) { btn.textContent='OK'; btn.classList.remove('activo'); }
        const codeEl = document.getElementById('tc-code-'+scanSlotActivo);
        if (codeEl) codeEl.textContent = 'Cod: ' + codigo;
        const tcEl = document.getElementById('tc-'+scanSlotActivo);
        if (tcEl) tcEl.classList.add('configurada');
        scanSlotActivo = null;
        showToast('Tarjeta vinculada');
      } else if (cajaFocus > 0) {
        procesarTarjetaEnCaja(codigo, cajaFocus);
      }
    }
    globalBuffer = '';
    clearTimeout(globalTimeout);
  } else if (e.key.length === 1) {
    globalBuffer += e.key;
    clearTimeout(globalTimeout);
    globalTimeout = setTimeout(() => { globalBuffer = ''; }, 300);
  }
});

function procesarTarjetaEnCaja(codigo, caja) {
  const conf = confTarjetas.find(t => t.codigo === codigo);
  if (!conf || !conf.mesa) { showToast('Tarjeta no configurada', true); return; }
  const saldoInfo = tarjetasData[codigo];
  const saldoActual = saldoInfo !== undefined ? saldoInfo.saldo_actual : parseFloat(conf.saldo_inicial||0) * 1000;
  const nombre = saldoInfo ? saldoInfo.nombre : '';

  window['cajaState'+caja] = {
    codigo, mesa: conf.mesa,
    saldo_inicial: parseFloat(conf.saldo_inicial||0) * 1000,
    saldo_actual: saldoActual,
    nombre
  };
  renderCajaInner(caja);
  showToast('Mesa ' + conf.mesa + ' — Saldo: ' + fmt(saldoActual));
  setTimeout(() => {
    const el = document.getElementById(nombre ? 'amount'+caja : 'name'+caja);
    if (el) el.focus();
  }, 100);
}

function showTab(id) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById('tbtn-'+id).classList.add('active');
  document.getElementById('tab-'+id).classList.add('active');
  if (id === 'config') renderConfigTarjetas();
}
function activarPresentacion() { document.body.classList.add('modo-presentacion'); showTab('pantalla'); }
function salirPresentacion() { document.body.classList.remove('modo-presentacion'); }
function updateMsg() { document.getElementById('premio-box').textContent = document.getElementById('msg-input').value.trim(); }
function fmt(n) { return '$' + Number(n).toLocaleString('es-AR',{minimumFractionDigits:0,maximumFractionDigits:0}); }

function showToast(msg, error=false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show' + (error?' error':'');
  setTimeout(() => t.className='toast', 2800);
}

async function resetNoche() {
  if (!confirm('Resetear todos los consumos? Los saldos de tarjetas vuelven a su valor inicial.')) return;
  await fetch('/api/reset', {method:'POST'});
  for(let c=1;c<=3;c++) { window['cajaState'+c] = null; renderCajaInner(c); }
  await loadData();
  showToast('Noche reseteada');
}

function renderCajaInner(caja) {
  const container = document.getElementById('caja-inner-'+caja);
  const ta = window['cajaState'+caja];
  let tarjetaHTML = '';
  if (ta) {
    const pct = ta.saldo_inicial > 0 ? Math.max(0, Math.round((ta.saldo_actual/ta.saldo_inicial)*100)) : 0;
    const sinSaldo = ta.saldo_actual <= 0;
    tarjetaHTML = `<div class="tarjeta-card visible ${sinSaldo?'sin-saldo':''}">
      <div class="tarjeta-top">
        <div>
          <div class="tarjeta-mesa-label">Mesa</div>
          <div class="tarjeta-mesa-num">${ta.mesa}</div>
        </div>
        <div class="tarjeta-saldo-wrap">
          <div class="tarjeta-saldo-label">Saldo disponible</div>
          <div class="tarjeta-saldo">${fmt(ta.saldo_actual)}</div>
        </div>
      </div>
      <div class="tarjeta-bar-wrap"><div class="tarjeta-bar" style="width:${pct}%"></div></div>
      ${ta.nombre?`<div class="tarjeta-nombre">Cliente: <span>${ta.nombre}</span></div>`:''}
    </div>`;
  }
  container.innerHTML = `
    <div class="caja-header-row">
      <span class="caja-badge">CAJA ${caja}</span>
      <span class="caja-title">Registrar consumo</span>
    </div>
    <div class="scan-hint ${!ta?'esperando':''}">
      <span class="scan-icon">▤</span>
      ${ta ? 'Tarjeta activa — pasa otra para cambiar' : 'Esperando tarjeta... pasa la tarjeta por el lector'}
    </div>
    ${tarjetaHTML}
    <div class="form-card" ${!ta?'style="opacity:.35;pointer-events:none"':''}>
      <label class="field-label">Nombre del cliente</label>
      <input class="field-input" id="name${caja}" type="text" placeholder="Nombre..." autocomplete="off" list="nl${caja}" value="${ta&&ta.nombre?ta.nombre:''}" />
      <datalist id="nl${caja}"></datalist>
      <label class="field-label">Gasto en miles (5 = $5.000)</label>
      <input class="field-input" id="amount${caja}" type="number" min="0" step="1" placeholder="0" />
      <div class="hint-miles" id="hint${caja}">Ingresa el monto en miles</div>
      <div class="btn-row" style="margin-top:4px">
        <button class="btn-add" id="btnadd${caja}" onclick="addTx(${caja})" ${!ta?'disabled':''}>+ Agregar</button>
      </div>
    </div>
    <div class="section-label" style="margin-top:16px">Ultimas operaciones</div>
    <div id="txlist${caja}" class="tx-list"></div>
    <div class="caja-total-bar">
      <span class="caja-total-label">Total Caja ${caja}</span>
      <span class="caja-total-val" id="ctotal${caja}">$0</span>
    </div>`;

  const amEl = document.getElementById('amount'+caja);
  const hintEl = document.getElementById('hint'+caja);
  if (amEl && hintEl) {
    amEl.addEventListener('input', () => {
      const v = parseFloat(amEl.value);
      if (v > 0) { hintEl.textContent='= '+fmt(v*1000); hintEl.className='hint-miles ok'; }
      else { hintEl.textContent='Ingresa el monto en miles'; hintEl.className='hint-miles'; }
    });
  }
  updateNamelists();
  renderCajaList(caja);
}

async function addTx(caja) {
  const ta = window['cajaState'+caja];
  if (!ta) { showToast('Pasa una tarjeta primero', true); return; }
  const name = document.getElementById('name'+caja).value.trim();
  const miles = parseFloat(document.getElementById('amount'+caja).value);
  if (!name) { document.getElementById('name'+caja).focus(); showToast('Falta el nombre', true); return; }
  if (!miles || miles <= 0) { document.getElementById('amount'+caja).focus(); showToast('Falta el monto', true); return; }
  const amount = miles * 1000;
  if (amount > ta.saldo_actual) { showToast('Saldo insuficiente! Disponible: '+fmt(ta.saldo_actual), true); return; }
  try {
    const res = await fetch('/api/tx', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({name, amount, caja, mesa: ta.mesa, tarjeta_codigo: ta.codigo})
    });
    if (res.ok) {
      ta.saldo_actual -= amount;
      ta.nombre = name;
      window['cajaState'+caja] = ta;
      document.getElementById('amount'+caja).value = '';
      showToast('Registrado — Saldo restante: '+fmt(ta.saldo_actual));
      await loadData();
      renderCajaInner(caja);
    }
  } catch(e) { showToast('Error de conexion', true); }
}

async function deleteTx(id) {
  await fetch('/api/tx/'+id, {method:'DELETE'});
  await loadData();
}

async function loadData() {
  try {
    const [r1,r2] = await Promise.all([fetch('/api/tx'), fetch('/api/tarjetas')]);
    txData = await r1.json();
    tarjetasData = await r2.json();
    setStatus(true);
    render();
  } catch(e) { setStatus(false); }
}

function setStatus(ok) {
  const el = document.getElementById('status-txt');
  if (ok) { el.textContent='Conectado'; el.className='status-ok'; document.getElementById('last-update').textContent=new Date().toLocaleTimeString('es-AR',{hour:'2-digit',minute:'2-digit',second:'2-digit'}); }
  else { el.textContent='Sin conexion...'; el.className='status-err'; }
}

function render() {
  renderPantalla();
  for(let c=1;c<=3;c++) renderCajaList(c);
  updateNamelists();
}

function renderPantalla() {
  const header = document.getElementById('rank-header');
  const rows = document.getElementById('rank-rows');
  const empty = document.getElementById('empty-msg');
  const totals={}, mesas={};
  txData.forEach(t => { totals[t.name]=(totals[t.name]||0)+t.amount; if(t.mesa&&!mesas[t.name]) mesas[t.name]=t.mesa; });
  const names = Object.keys(totals).sort((a,b)=>totals[b]-totals[a]).slice(0,5);
  if (!names.length) { header.style.display='none'; rows.innerHTML=''; empty.style.display='block'; return; }
  header.style.display='grid'; empty.style.display='none';
  rows.innerHTML = names.map((name,i) => {
    const pos=i+1, rc=pos<=3?'rank-'+pos:'';
    return `<div class="rank-row ${rc}">
      <div class="col-puesto">#${pos}</div>
      <div class="col-nombre">${name}</div>
      <div class="col-mesa">${mesas[name]||'—'}</div>
      <div class="col-total">${fmt(totals[name])}</div>
    </div>`;
  }).join('');
}

function renderCajaList(caja) {
  const txs = txData.filter(t=>t.caja===caja).slice().reverse();
  const total = txs.reduce((s,t)=>s+t.amount,0);
  const tel = document.getElementById('ctotal'+caja); if(tel) tel.textContent=fmt(total);
  const list = document.getElementById('txlist'+caja); if(!list) return;
  if (!txs.length) { list.innerHTML='<div class="no-tx">Sin operaciones aun</div>'; return; }
  list.innerHTML = txs.map(t=>`
    <div class="tx-item">
      <div class="tx-info">
        <div class="tx-name">${t.name} ${t.mesa?'<span style="color:#3a3a3a;font-size:11px">M'+t.mesa+'</span>':''}</div>
        <div class="tx-meta">${t.time}</div>
      </div>
      <div class="tx-right">
        <span class="tx-amount">${fmt(t.amount)}</span>
        <button class="btn-del" onclick="deleteTx(${t.id})">✕</button>
      </div>
    </div>`).join('');
}

function updateNamelists() {
  const names=[...new Set(txData.map(t=>t.name))];
  for(let c=1;c<=3;c++){const dl=document.getElementById('nl'+c);if(dl)dl.innerHTML=names.map(n=>`<option value="${n}">`).join('');}
}

// CONFIGURACION TARJETAS
function renderConfigTarjetas() {
  const grid = document.getElementById('tarjetas-grid');
  grid.innerHTML = confTarjetas.map((t,i) => {
    const configurada = t.codigo || t.mesa;
    const saldoInfo = tarjetasData[t.codigo];
    const saldoIni = parseFloat(t.saldo_inicial||0)*1000;
    const saldoAct = saldoInfo!==undefined ? saldoInfo.saldo_actual : saldoIni;
    const pct = saldoIni>0 ? Math.max(0,Math.round((saldoAct/saldoIni)*100)) : 0;
    return `<div class="tarjeta-conf ${configurada?'configurada':''}" id="tc-${i}">
      <div class="tc-header">
        <span class="tc-num">Tarjeta ${t.slot}</span>
        <div class="tc-btns">
          <span class="tc-status">${t.codigo?'vinculada':'sin vincular'}</span>
          <button class="tc-scan-btn" id="scan-btn-${i}" onclick="iniciarScan(${i})">LEER</button>
          ${t.codigo?`<button class="tc-clear-btn" onclick="clearSlot(${i})" title="Desvincular">✕</button>`:''}
        </div>
      </div>
      <div class="tc-fields">
        <div class="tc-field">
          <span class="tc-label">Mesa</span>
          <input class="tc-input" id="tc-mesa-${i}" placeholder="Ej: 5" value="${t.mesa}" oninput="confTarjetas[${i}].mesa=this.value" />
        </div>
        <div class="tc-field">
          <span class="tc-label">Saldo inicial (miles)</span>
          <input class="tc-input" id="tc-saldo-${i}" type="number" placeholder="50=$50.000" value="${t.saldo_inicial}" oninput="confTarjetas[${i}].saldo_inicial=this.value" />
        </div>
      </div>
      <div class="tc-code" id="tc-code-${i}">${t.codigo?'Cod: '+t.codigo:'Presiona LEER y pasa la tarjeta'}</div>
      ${saldoIni>0?`<div class="tc-saldo-bar">
        <div class="tc-saldo-info">
          <span class="tc-saldo-used">Gastado: ${fmt(saldoIni-saldoAct)}</span>
          <span class="tc-saldo-left">Disponible: ${fmt(saldoAct)}</span>
        </div>
        <div class="tc-bar-wrap"><div class="tc-bar-fill" style="width:${pct}%"></div></div>
      </div>`:''}
    </div>`;
  }).join('');
}

function iniciarScan(idx) {
  if (scanSlotActivo !== null) {
    const pb = document.getElementById('scan-btn-'+scanSlotActivo);
    if(pb){pb.textContent='LEER';pb.classList.remove('activo');}
  }
  scanSlotActivo = idx;
  const btn = document.getElementById('scan-btn-'+idx);
  btn.textContent='ESPERANDO...'; btn.classList.add('activo');
  showToast('Pasa la tarjeta por el lector ahora');
  setTimeout(()=>{
    if(scanSlotActivo===idx){
      scanSlotActivo=null;
      btn.textContent='LEER'; btn.classList.remove('activo');
    }
  }, 10000);
}

function clearSlot(idx) {
  confTarjetas[idx].codigo='';
  renderConfigTarjetas();
}

async function guardarTarjetas() {
  try {
    const res = await fetch('/api/tarjetas/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(confTarjetas)});
    if(res.ok){showToast('Configuracion guardada');await loadData();renderConfigTarjetas();}
  } catch(e){showToast('Error al guardar',true);}
}

async function limpiarTarjetas() {
  if(!confirm('Limpiar toda la configuracion de tarjetas?')) return;
  confTarjetas=Array.from({length:30},(_,i)=>({slot:i+1,codigo:'',mesa:'',saldo_inicial:''}));
  await fetch('/api/tarjetas/limpiar',{method:'POST'});
  renderConfigTarjetas();
  showToast('Tarjetas limpiadas');
}

async function cargarConfTarjetas() {
  try {
    const res = await fetch('/api/tarjetas/config');
    if(res.ok){const d=await res.json();if(d&&d.length)confTarjetas=d;}
  } catch(e){}
}

// Inicializar
for(let c=1;c<=3;c++) renderCajaInner(c);
cargarConfTarjetas().then(()=>{loadData();setInterval(loadData,2000);});
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/tx', methods=['GET'])
def get_tx():
    with lock:
        data = load_data()
    return jsonify(data['transactions'])

@app.route('/api/tx', methods=['POST'])
def add_tx():
    with lock:
        data = load_data()
        body = request.get_json()
        data['tx_id_counter'] += 1
        tx = {
            'id': data['tx_id_counter'],
            'name': str(body['name']),
            'amount': float(body['amount']),
            'caja': int(body['caja']),
            'mesa': str(body.get('mesa','')),
            'tarjeta_codigo': str(body.get('tarjeta_codigo','')),
            'time': datetime.now().strftime('%H:%M')
        }
        data['transactions'].append(tx)
        # Descontar saldo tarjeta
        codigo = tx['tarjeta_codigo']
        if codigo:
            if 'tarjetas' not in data: data['tarjetas'] = {}
            if codigo not in data['tarjetas']:
                conf_list = data.get('tarjetas_conf', [])
                conf = next((t for t in conf_list if t.get('codigo')==codigo), None)
                saldo_ini = float(conf['saldo_inicial'])*1000 if conf and conf.get('saldo_inicial') else 0
                data['tarjetas'][codigo] = {'saldo_actual': saldo_ini, 'nombre': tx['name']}
            data['tarjetas'][codigo]['saldo_actual'] -= tx['amount']
            data['tarjetas'][codigo]['nombre'] = tx['name']
        save_data(data)
    return jsonify({'ok': True})

@app.route('/api/tx/<int:tid>', methods=['DELETE'])
def delete_tx(tid):
    with lock:
        data = load_data()
        tx = next((t for t in data['transactions'] if t['id']==tid), None)
        if tx:
            codigo = tx.get('tarjeta_codigo','')
            if codigo and 'tarjetas' in data and codigo in data['tarjetas']:
                data['tarjetas'][codigo]['saldo_actual'] += tx['amount']
            data['transactions'] = [t for t in data['transactions'] if t['id']!=tid]
            save_data(data)
    return jsonify({'ok': True})

@app.route('/api/tarjetas', methods=['GET'])
def get_tarjetas():
    with lock:
        data = load_data()
    return jsonify(data.get('tarjetas', {}))

@app.route('/api/tarjetas/config', methods=['GET'])
def get_tarjetas_conf():
    with lock:
        data = load_data()
    return jsonify(data.get('tarjetas_conf', []))

@app.route('/api/tarjetas/config', methods=['POST'])
def set_tarjetas_conf():
    with lock:
        data = load_data()
        conf = request.get_json()
        data['tarjetas_conf'] = conf
        if 'tarjetas' not in data: data['tarjetas'] = {}
        for t in conf:
            codigo = t.get('codigo','')
            if codigo and codigo not in data['tarjetas'] and t.get('saldo_inicial'):
                data['tarjetas'][codigo] = {'saldo_actual': float(t['saldo_inicial'])*1000, 'nombre':''}
        save_data(data)
    return jsonify({'ok': True})

@app.route('/api/tarjetas/limpiar', methods=['POST'])
def limpiar_tarjetas():
    with lock:
        data = load_data()
        data['tarjetas_conf'] = []
        data['tarjetas'] = {}
        save_data(data)
    return jsonify({'ok': True})

@app.route('/api/reset', methods=['POST'])
def reset():
    with lock:
        data = load_data()
        data['transactions'] = []
        data['tx_id_counter'] = 0
        conf_list = data.get('tarjetas_conf', [])
        data['tarjetas'] = {}
        for t in conf_list:
            codigo = t.get('codigo','')
            if codigo and t.get('saldo_inicial'):
                data['tarjetas'][codigo] = {'saldo_actual': float(t['saldo_inicial'])*1000, 'nombre':''}
        save_data(data)
    return jsonify({'ok': True})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
