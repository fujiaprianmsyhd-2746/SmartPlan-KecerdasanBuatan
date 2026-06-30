# ============================================================
#  SmartPlan Assistant — Flask Web App (Mobile UI)
# ============================================================

from flask import Flask, request, jsonify, render_template_string
from datetime import date
import sys, os
import google.generativeai as genai

# ============================================================
#  KONFIGURASI API KEY GEMINI
#  Silakan masukkan API Key Anda di dalam tanda kutip di bawah ini.
# ============================================================
API_KEY = "AQ.Ab8RN6JyH7HbG0m9O6zGS76z4Vjpgse1QZxVUhrSLXATCrF-qQ"
genai.configure(api_key=API_KEY)

sys.path.insert(0, os.path.dirname(__file__))
from rule_engine import proses_semua_tugas
from planner     import buat_jadwal_multihari

app = Flask(__name__)
store = {"tugas": [], "chat_history": []}

# ============================================================
HTML = r'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0"/>
<title>SmartPlan Assistant</title>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
:root {
  --bg:       #f0f4ff;
  --white:    #ffffff;
  --primary:  #4f6ef7;
  --primary-d:#3a55d4;
  --primary-l:#eef1ff;
  --accent:   #7c3aed;
  --success:  #10b981;
  --warning:  #f59e0b;
  --danger:   #ef4444;
  --gray1:    #f8fafc;
  --gray2:    #e2e8f0;
  --gray3:    #94a3b8;
  --gray4:    #64748b;
  --text:     #1e293b;
  --shadow:   0 2px 16px rgba(79,110,247,.10);
  --radius:   16px;
}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{background:var(--bg);font-family:'Segoe UI',system-ui,sans-serif;
  color:var(--text);min-height:100vh;max-width:430px;margin:0 auto;
  position:relative;overflow-x:hidden}

/* ── HEADER ── */
.header{
  background:var(--white);
  padding:14px 18px 10px;
  display:flex;align-items:center;justify-content:space-between;
  box-shadow:var(--shadow);
  position:sticky;top:0;z-index:200;
}
.header-brand{display:flex;align-items:center;gap:10px}
.brand-logo{
  width:38px;height:38px;border-radius:12px;
  background: url('/static/logo.png') center/cover no-repeat;
  display:flex;align-items:center;justify-content:center;
  box-shadow:0 3px 10px rgba(79,110,247,.3);
}
.brand-name{font-size:1.05rem;font-weight:800;color:var(--text)}
.brand-sub{font-size:.65rem;color:var(--gray3);margin-top:1px}
.header-btn{
  background:var(--primary-l);border:none;border-radius:10px;
  padding:7px 13px;font-size:.78rem;font-weight:600;color:var(--primary);
  cursor:pointer;display:flex;align-items:center;gap:5px;
}


/* ── TABS ── */
.tabs{
  display:flex;background:var(--white);
  border-bottom:2px solid var(--gray2);
  position:sticky;top:68px;z-index:150;
}
.tab{
  flex:1;padding:11px 6px;text-align:center;font-size:.78rem;
  font-weight:600;color:var(--gray3);cursor:pointer;
  border-bottom:2px solid transparent;margin-bottom:-2px;
  transition:.2s;display:flex;align-items:center;justify-content:center;gap:5px;
}
.tab.active{color:var(--primary);border-bottom-color:var(--primary)}

/* ── PAGES ── */
.page{display:none;padding:14px 14px 90px}
.page.active{display:block}

/* ── CHAT PAGE ── */
.chat-wrap{display:flex;flex-direction:column;gap:12px}

/* Summary cards */
.summary-row{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:4px}
.sum-card{
  background:var(--white);border-radius:14px;padding:12px 10px;
  text-align:center;box-shadow:var(--shadow);
}
.sum-num{font-size:1.4rem;font-weight:800;color:var(--primary)}
.sum-lbl{font-size:.62rem;color:var(--gray3);margin-top:2px;line-height:1.3}

/* Chat bubble area */
.chat-area{
  background:var(--white);border-radius:var(--radius);
  padding:14px;box-shadow:var(--shadow);min-height:320px;
  display:flex;flex-direction:column;gap:10px;
}
.chat-bubble{display:flex;gap:8px;align-items:flex-end}
.chat-bubble.user{flex-direction:row-reverse}
.bubble-avatar{
  width:30px;height:30px;border-radius:50%;flex-shrink:0;
  display:flex;align-items:center;justify-content:center;font-size:.9rem;
}
.av-bot{background: url('/static/logo.png') center/cover no-repeat}
.av-user{background:var(--gray2)}
.bubble-text{
  max-width:78%;padding:10px 13px;border-radius:16px;
  font-size:.82rem;line-height:1.5;
}
.bubble-bot .bubble-text{
  background:var(--gray1);border:1px solid var(--gray2);
  border-bottom-left-radius:4px;
}
.bubble-user .bubble-text{
  background:var(--primary);color:#fff;
  border-bottom-right-radius:4px;
}
.bubble-time{font-size:.6rem;color:var(--gray3);margin-top:3px;text-align:right}

/* Jadwal hasil di chat */
.chat-jadwal{
  background:var(--gray1);border:1px solid var(--gray2);
  border-radius:14px;padding:12px;margin-top:4px;
}
.chat-jadwal-title{
  font-size:.8rem;font-weight:700;color:var(--primary);
  margin-bottom:8px;display:flex;align-items:center;gap:5px;
}
.cj-row{
  display:flex;align-items:flex-start;gap:8px;
  padding:7px 8px;border-radius:10px;margin-bottom:4px;
  border-left:3px solid;font-size:.76rem;
}
.cj-tugas   {background:#eef1ff;border-color:var(--primary)}
.cj-istirahat{background:#f0fdf4;border-color:var(--success)}
.cj-rutin   {background:#f8fafc;border-color:var(--gray2)}
.cj-icon{font-size:.95rem;flex-shrink:0;margin-top:1px}
.cj-body{flex:1}
.cj-name{font-weight:600;color:var(--text)}
.cj-time{color:var(--primary);font-size:.7rem;margin-top:1px}
.cj-reason{color:var(--gray4);font-size:.68rem;margin-top:2px;line-height:1.3}
.prio-tag{
  font-size:.6rem;font-weight:700;padding:2px 6px;
  border-radius:999px;flex-shrink:0;margin-top:2px;
}
.p-darurat{background:#fee2e2;color:var(--danger)}
.p-tinggi  {background:#fef3c7;color:var(--warning)}
.p-sedang  {background:#dbeafe;color:#2563eb}
.p-rendah  {background:#d1fae5;color:var(--success)}

/* Day separator */
.day-sep{
  text-align:center;margin:8px 0 4px;
  font-size:.72rem;font-weight:700;color:var(--gray3);
  position:relative;
}
.day-sep::before,.day-sep::after{
  content:'';position:absolute;top:50%;width:30%;height:1px;
  background:var(--gray2);
}
.day-sep::before{left:0}.day-sep::after{right:0}

/* Chat input */
.chat-input-wrap{
  position:fixed;bottom:0;left:50%;transform:translateX(-50%);
  width:100%;max-width:430px;
  background:var(--white);padding:10px 14px 16px;
  box-shadow:0 -2px 16px rgba(0,0,0,.07);z-index:300;
}
.chat-input-row{display:flex;gap:8px;align-items:center}
.chat-input{
  flex:1;padding:11px 15px;border-radius:999px;
  border:1.5px solid var(--gray2);font-size:.85rem;
  background:var(--gray1);outline:none;color:var(--text);
  transition:.2s;
}
.chat-input:focus{border-color:var(--primary);background:#fff}
.send-btn{
  width:42px;height:42px;border-radius:50%;
  background:linear-gradient(135deg,var(--primary),var(--accent));
  border:none;color:#fff;font-size:1.1rem;cursor:pointer;
  display:flex;align-items:center;justify-content:center;
  box-shadow:0 3px 10px rgba(79,110,247,.3);flex-shrink:0;
}

/* ── TUGAS PAGE ── */
.section-title{
  font-size:.82rem;font-weight:700;color:var(--gray4);
  text-transform:uppercase;letter-spacing:.06em;
  margin-bottom:10px;display:flex;align-items:center;gap:6px;
}

/* Add task form */
.form-card{
  background:var(--white);border-radius:var(--radius);
  padding:16px;box-shadow:var(--shadow);margin-bottom:12px;
}
.form-row{margin-bottom:10px}
.form-label{font-size:.75rem;font-weight:600;color:var(--gray4);margin-bottom:5px;display:block}
.form-input,.form-select{
  width:100%;padding:10px 13px;border-radius:11px;
  border:1.5px solid var(--gray2);font-size:.85rem;
  background:var(--gray1);color:var(--text);outline:none;
  transition:.2s;appearance:none;
}
.form-input:focus,.form-select:focus{
  border-color:var(--primary);background:#fff;
  box-shadow:0 0 0 3px rgba(79,110,247,.1);
}
.form-row-2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.toggle-row{
  display:flex;align-items:center;justify-content:space-between;
  background:var(--gray1);border:1.5px solid var(--gray2);
  border-radius:11px;padding:10px 13px;
}
.toggle-lbl{font-size:.82rem;color:var(--text);font-weight:500}
.toggle{position:relative;width:42px;height:23px;cursor:pointer}
.toggle input{opacity:0;width:0;height:0}
.tslider{
  position:absolute;inset:0;background:#cbd5e1;
  border-radius:999px;transition:.3s;
}
.tslider:before{
  content:'';position:absolute;width:17px;height:17px;
  left:3px;top:3px;background:#fff;border-radius:50%;
  transition:.3s;box-shadow:0 1px 4px rgba(0,0,0,.2);
}
input:checked+.tslider{background:var(--primary)}
input:checked+.tslider:before{transform:translateX(19px)}

.btn-add{
  width:100%;padding:12px;border-radius:12px;border:none;
  background:linear-gradient(135deg,var(--primary),var(--accent));
  color:#fff;font-size:.9rem;font-weight:700;cursor:pointer;
  box-shadow:0 4px 14px rgba(79,110,247,.3);transition:.15s;
  display:flex;align-items:center;justify-content:center;gap:6px;
}
.btn-add:hover{transform:translateY(-1px)}
.btn-gen{
  width:100%;padding:13px;border-radius:12px;border:none;
  background:linear-gradient(135deg,#7c3aed,var(--primary));
  color:#fff;font-size:.9rem;font-weight:700;cursor:pointer;
  box-shadow:0 4px 14px rgba(124,58,237,.3);transition:.15s;
  display:flex;align-items:center;justify-content:center;gap:6px;
  margin-top:10px;
}
.btn-gen:disabled{opacity:.5;cursor:not-allowed;transform:none!important}
.btn-reset{
  width:100%;padding:11px;border-radius:12px;
  border:1.5px solid var(--gray2);background:var(--white);
  color:var(--gray4);font-size:.85rem;font-weight:600;
  cursor:pointer;margin-top:6px;
}

/* Task list */
.task-card{
  background:var(--white);border-radius:var(--radius);
  padding:16px;box-shadow:var(--shadow);margin-bottom:12px;
}
.task-item{
  display:flex;align-items:center;gap:10px;
  padding:10px 12px;border-radius:11px;
  background:var(--gray1);border:1px solid var(--gray2);
  margin-bottom:6px;animation:slideIn .2s ease;
}
@keyframes slideIn{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
.task-icon{font-size:1.1rem;flex-shrink:0}
.task-info{flex:1;min-width:0}
.task-name{font-weight:600;font-size:.84rem;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.task-meta{font-size:.7rem;color:var(--gray3);margin-top:2px}
.task-prio{
  font-size:.65rem;font-weight:700;padding:3px 7px;
  border-radius:999px;flex-shrink:0;
}
.del-btn{
  background:none;border:none;color:var(--gray3);
  font-size:.9rem;cursor:pointer;padding:4px;
  border-radius:6px;flex-shrink:0;
}
.del-btn:hover{color:var(--danger);background:#fee2e2}
.empty-box{
  text-align:center;padding:28px 16px;color:var(--gray3);
}
.empty-box .ei{font-size:2.2rem;margin-bottom:8px}
.empty-box p{font-size:.82rem}

/* ── PRIORITAS PAGE ── */
.prio-card{
  background:var(--white);border-radius:var(--radius);
  padding:16px;box-shadow:var(--shadow);
}
.prio-item{
  display:flex;align-items:flex-start;gap:12px;
  padding:12px;border-radius:12px;
  border-left:4px solid;margin-bottom:8px;
}
.pi-darurat{background:#fff5f5;border-color:var(--danger)}
.pi-tinggi {background:#fffbeb;border-color:var(--warning)}
.pi-sedang {background:#eff6ff;border-color:#3b82f6}
.pi-rendah {background:#f0fdf4;border-color:var(--success)}
.pi-rank{
  width:26px;height:26px;border-radius:50%;
  display:flex;align-items:center;justify-content:center;
  font-size:.75rem;font-weight:800;flex-shrink:0;color:#fff;
}
.pi-info{flex:1}
.pi-name{font-weight:700;font-size:.86rem}
.pi-meta{font-size:.72rem;color:var(--gray4);margin-top:3px;line-height:1.4}
.pi-badge{
  font-size:.65rem;font-weight:700;padding:3px 8px;
  border-radius:999px;flex-shrink:0;
}

/* ── JADWAL PAGE ── */
.jadwal-card{
  background:var(--white);border-radius:var(--radius);
  padding:14px;box-shadow:var(--shadow);margin-bottom:12px;
}
.day-header{
  display:flex;align-items:center;gap:8px;
  padding-bottom:8px;margin-bottom:10px;
  border-bottom:1.5px solid var(--gray2);
}
.day-name{font-weight:800;font-size:.92rem}
.day-badge{
  font-size:.65rem;padding:3px 9px;border-radius:999px;
  font-weight:600;
}
.db-kuliah{background:var(--primary-l);color:var(--primary)}
.db-weekend{background:#fdf4ff;color:var(--accent)}
.sched-row{
  display:flex;align-items:flex-start;gap:8px;
  padding:8px 10px;border-radius:10px;
  border-left:3px solid;margin-bottom:5px;
}
.sr-tugas    {background:#eef1ff;border-color:var(--primary)}
.sr-istirahat{background:#f0fdf4;border-color:var(--success)}
.sr-rutin    {background:#f8fafc;border-color:var(--gray2)}
.sr-icon{font-size:1rem;flex-shrink:0;margin-top:1px}
.sr-body{flex:1}
.sr-name{font-weight:600;font-size:.8rem}
.sr-time{font-size:.7rem;color:var(--primary);margin-top:1px}
.sr-reason{font-size:.68rem;color:var(--gray4);margin-top:2px;line-height:1.3}

/* ── TOAST ── */
.toast{
  position:fixed;bottom:80px;left:50%;transform:translateX(-50%) translateY(20px);
  background:var(--text);color:#fff;padding:10px 18px;border-radius:999px;
  font-size:.8rem;font-weight:600;opacity:0;transition:.25s;
  z-index:999;white-space:nowrap;box-shadow:0 4px 20px rgba(0,0,0,.25);
}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

/* ── LOADER ── */
.loader-wrap{
  display:none;align-items:center;justify-content:center;
  gap:8px;padding:16px;color:var(--gray3);font-size:.82rem;
}
.spinner{
  width:18px;height:18px;border:2.5px solid var(--gray2);
  border-top-color:var(--primary);border-radius:50%;
  animation:spin .7s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}

/* Not scheduled */
.not-sched{
  background:#fff5f5;border:1px dashed #fca5a5;
  border-radius:12px;padding:10px 13px;margin-top:8px;
}
.ns-title{font-size:.75rem;font-weight:700;color:var(--danger);margin-bottom:5px}
.ns-item{font-size:.73rem;color:var(--gray4);margin:2px 0}
</style>
</head>
<body>

<!-- HEADER -->
<div class="header">
  <div class="header-brand">
    <div class="brand-logo"></div>
    <div>
      <div class="brand-name">SmartPlan Assistant</div>
      <div class="brand-sub">Sistem Perencanaan Berbasis Rule-Based AI</div>
    </div>
  </div>
  <button class="header-btn" onclick="newChat()">New</button>
</div>


<!-- TABS -->
<div class="tabs">
  <div class="tab active" onclick="switchTab('chat')" id="tab-chat">Chat</div>
  <div class="tab" onclick="switchTab('tugas')" id="tab-tugas">Tugas</div>
  <div class="tab" onclick="switchTab('prioritas')" id="tab-prioritas">Prioritas</div>
  <div class="tab" onclick="switchTab('jadwal')" id="tab-jadwal">Jadwal</div>
</div>

<!-- ══════════ PAGE: CHAT ══════════ -->
<div class="page active" id="page-chat">

  <!-- Summary row -->
  <div class="summary-row" style="margin-top:4px">
    <div class="sum-card">
      <div class="sum-num" id="s-kegiatan">0</div>
      <div class="sum-lbl">Kegiatan</div>
    </div>
    <div class="sum-card">
      <div class="sum-num" id="s-deadline">0</div>
      <div class="sum-lbl">Tugas Deadline</div>
    </div>
    <div class="sum-card">
      <div class="sum-num" id="s-belajar">0j</div>
      <div class="sum-lbl">Total Belajar</div>
    </div>
  </div>

  <!-- Chat area -->
  <div class="chat-area" id="chatArea">
    <div class="chat-bubble bubble-bot">
      <div class="bubble-avatar av-bot"></div>
      <div>
        <div class="bubble-text">
          Halo! Saya <b>SmartPlan Assistant</b>, asisten perencanaan kegiatanmu.<br><br>
          Silakan masukkan tugas atau kegiatanmu. Contoh:<br>
          • Tugas AI – Deadline 20 Juni – Tipe Tugas<br>
          • Rapat Organisasi – 18 Juni – Rapat<br>
          • Belajar Ujian AI – 22 Juni – Belajar<br><br>
          Atau gunakan tab <b>Tugas</b> untuk menambah tugas, lalu klik <b>Generate Jadwal</b>!
        </div>
        <div class="bubble-time">Sekarang</div>
      </div>
    </div>
    <div id="chatMessages"></div>
    <div class="loader-wrap" id="chatLoader">
      <div class="spinner"></div> AI sedang memproses...
    </div>
  </div>
</div>

<!-- ══════════ PAGE: TUGAS ══════════ -->
<div class="page" id="page-tugas">

  <!-- Form tambah -->
  <div class="form-card">
    <div class="section-title">Tambah Tugas Baru</div>
    <div class="form-row">
      <label class="form-label">Nama Tugas / Kegiatan</label>
      <input class="form-input" id="f-nama" type="text" placeholder="Contoh: Laporan Praktikum"/>
    </div>
    <div class="form-row-2">
      <div class="form-row" style="margin-bottom:0">
        <label class="form-label">Deadline</label>
        <input class="form-input" id="f-deadline" type="date"/>
      </div>
      <div class="form-row" style="margin-bottom:0">
        <label class="form-label">Durasi (jam)</label>
        <input class="form-input" id="f-durasi" type="number" step="0.5" min="0.5" max="6" placeholder="Otomatis"/>
      </div>
    </div>
    <div class="form-row" style="margin-top:10px">
      <label class="form-label">Tipe Tugas</label>
      <select class="form-select" id="f-tipe">
        <option value="laporan">Laporan (est. 2 jam)</option>
        <option value="coding">Coding (est. 3 jam)</option>
        <option value="presentasi">Presentasi (est. 2 jam)</option>
        <option value="tugas_mandiri">Tugas Mandiri (est. 1 jam)</option>
      </select>
    </div>
    <button class="btn-add" onclick="tambahTugas()">+ Tambah Tugas</button>
  </div>

  <!-- Daftar tugas -->
  <div class="task-card">
    <div class="section-title">Daftar Tugas <span id="jml-tugas">(0)</span></div>
    <div id="taskList">
      <div class="empty-box">
        <div class="ei"></div>
        <p>Belum ada tugas.<br>Tambahkan di form atas.</p>
      </div>
    </div>
  </div>

  <!-- Opsi & generate -->
  <div class="form-card">
    <div class="section-title">Opsi Penjadwalan</div>
    <div class="form-row">
      <div class="toggle-row">
        <span class="toggle-lbl">Ada les / pelatihan hari ini?</span>
        <label class="toggle">
          <input type="checkbox" id="ada-les"/>
          <span class="tslider"></span>
        </label>
      </div>
    </div>
    <button class="btn-gen" id="btn-gen" onclick="buatJadwal()" disabled>
      Generate Jadwal AI
    </button>
    <button class="btn-reset" onclick="resetSemua()">Reset Semua Tugas</button>
  </div>
</div>

<!-- ══════════ PAGE: PRIORITAS ══════════ -->
<div class="page" id="page-prioritas">
  <div class="prio-card">
    <div class="section-title">Analisis Prioritas Tugas</div>
    <div id="prioList">
      <div class="empty-box">
        <div class="ei"></div>
        <p>Belum ada tugas untuk dianalisis.<br>Tambahkan tugas di tab Tugas.</p>
      </div>
    </div>
  </div>
</div>

<!-- ══════════ PAGE: JADWAL ══════════ -->
<div class="page" id="page-jadwal">
  <div id="jadwalOutput">
    <div class="empty-box" style="padding:40px 16px">
      <div class="ei"></div>
      <p><b>Jadwal akan muncul di sini</b><br>
      Tambahkan tugas lalu klik Generate Jadwal AI.</p>
    </div>
  </div>
</div>

<!-- Toast -->
<div class="toast" id="toast"></div>

<!-- Chat input (sticky bottom) -->
<div class="chat-input-wrap">
  <div class="chat-input-row">
    <input class="chat-input" id="chatInput"
      placeholder="Ketik pesan atau daftar tugasmu di sini..."
      onkeydown="if(event.key==='Enter')sendChat()"/>
    <button class="send-btn" onclick="sendChat()">➤</button>
  </div>
</div>

<script>
// ── STATE ──
let tasks = [];
let lastJadwal = null;
const TIPE_ICON = {laporan:'',coding:'',presentasi:'',tugas_mandiri:''};
const PRIO_CLS  = {DARURAT:'p-darurat',TINGGI:'p-tinggi',SEDANG:'p-sedang',RENDAH:'p-rendah'};
const PI_CLS    = {DARURAT:'pi-darurat',TINGGI:'pi-tinggi',SEDANG:'pi-sedang',RENDAH:'pi-rendah'};
const PI_COL    = {DARURAT:'#ef4444',TINGGI:'#f59e0b',SEDANG:'#3b82f6',RENDAH:'#10b981'};
const NAMA_HARI = ['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'];

// ── TABS ──
function switchTab(t){
  document.querySelectorAll('.tab').forEach(e=>e.classList.remove('active'));
  document.querySelectorAll('.page').forEach(e=>e.classList.remove('active'));
  document.getElementById('tab-'+t).classList.add('active');
  document.getElementById('page-'+t).classList.add('active');
  // Sembunyikan chat input kecuali di tab chat
  document.querySelector('.chat-input-wrap').style.display = t==='chat'?'block':'none';
}

// ── TOAST ──
function toast(msg,dur=2500){
  const el=document.getElementById('toast');
  el.textContent=msg; el.classList.add('show');
  setTimeout(()=>el.classList.remove('show'),dur);
}

// ── WAKTU ──
function now(){
  return new Date().toLocaleTimeString('id-ID',{hour:'2-digit',minute:'2-digit'});
}

// ── TAMBAH TUGAS ──
function tambahTugas(){
  const nama=document.getElementById('f-nama').value.trim();
  const deadline=document.getElementById('f-deadline').value;
  const tipe=document.getElementById('f-tipe').value;
  const dur=document.getElementById('f-durasi').value;
  if(!nama) return toast('❌ Nama tugas tidak boleh kosong');
  if(!deadline) return toast('❌ Deadline harus diisi');
  const tugas={nama,deadline,tipe,durasi:dur?parseFloat(dur):null};
  fetch('/api/tambah',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(tugas)})
  .then(r=>r.json()).then(d=>{
    tasks=d.tugas;
    renderTaskList(d.tugas);
    renderPrioList(d.tugas);
    updateSummary(d.tugas);
    document.getElementById('f-nama').value='';
    document.getElementById('f-durasi').value='';
    document.getElementById('btn-gen').disabled=false;
    toast('"'+nama+'" ditambahkan!');
    addChatBubble('bot','Tugas <b>'+nama+'</b> berhasil ditambahkan! Prioritas: <b>'+(d.tugas.find(t=>t.nama===nama)||{}).prioritas+'</b>');
  });
}

// ── RENDER TASK LIST ──
function renderTaskList(list){
  const el=document.getElementById('taskList');
  document.getElementById('jml-tugas').textContent='('+list.length+')';
  if(!list.length){
    el.innerHTML='<div class="empty-box"><div class="ei"></div><p>Belum ada tugas.</p></div>';
    return;
  }
  el.innerHTML=list.map((t,i)=>{
    const pc=PRIO_CLS[t.prioritas]||'';
    return`<div class="task-item">
      <div class="task-icon">${TIPE_ICON[t.tipe]||''}</div>
      <div class="task-info">
        <div class="task-name">${t.nama}</div>
        <div class="task-meta">${t.tipe} · ${t.deadline} · ${t.durasi||'?'} jam</div>
      </div>
      ${t.prioritas?`<span class="task-prio ${pc}">${t.prioritas}</span>`:''}
      <button class="del-btn" onclick="hapusTugas(${i})">✕</button>
    </div>`;
  }).join('');
}

// ── RENDER PRIORITAS ──
function renderPrioList(list){
  const el=document.getElementById('prioList');
  if(!list.length){
    el.innerHTML='<div class="empty-box"><div class="ei"></div><p>Belum ada tugas.</p></div>';
    return;
  }
  const sorted=[...list].sort((a,b)=>(b.skor||0)-(a.skor||0));
  el.innerHTML=sorted.map((t,i)=>{
    const pc=PI_CLS[t.prioritas]||'';
    const col=PI_COL[t.prioritas]||'#64748b';
    return`<div class="prio-item ${pc}">
      <div class="pi-rank" style="background:${col}">${i+1}</div>
      <div class="pi-info">
        <div class="pi-name">${TIPE_ICON[t.tipe]||''} ${t.nama}</div>
        <div class="pi-meta">
          Deadline: ${t.deadline} (${t.deadline_hari??'?'} hari lagi)<br>
          Durasi: ${t.durasi||'?'} jam · Tipe: ${t.tipe}<br>
          ${t.alasan||''}
        </div>
      </div>
      <span class="pi-badge ${PRIO_CLS[t.prioritas]||''}">${t.prioritas||''}</span>
    </div>`;
  }).join('');
}

// ── UPDATE SUMMARY ──
function updateSummary(list){
  document.getElementById('s-kegiatan').textContent=list.length;
  document.getElementById('s-deadline').textContent=list.filter(t=>t.deadline_hari<=3).length;
  const total=list.reduce((a,t)=>a+(t.durasi||0),0);
  document.getElementById('s-belajar').textContent=total+'j';
}

// ── HAPUS TUGAS ──
function hapusTugas(idx){
  fetch('/api/hapus',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({index:idx})})
  .then(r=>r.json()).then(d=>{
    tasks=d.tugas;
    renderTaskList(d.tugas);
    renderPrioList(d.tugas);
    updateSummary(d.tugas);
    if(!d.tugas.length) document.getElementById('btn-gen').disabled=true;
    toast('Tugas dihapus');
  });
}

// ── BUAT JADWAL ──
function buatJadwal(){
  const adaLes=document.getElementById('ada-les').checked;
  document.getElementById('chatLoader').style.display='flex';
  addChatBubble('user','Buatkan jadwal harian optimal untuk '+tasks.length+' tugas saya'+(adaLes?' (ada les hari ini)':''));
  fetch('/api/jadwal',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ada_les:adaLes})})
  .then(r=>r.json()).then(d=>{
    document.getElementById('chatLoader').style.display='none';
    if(d.error){toast(d.error);return;}
    lastJadwal=d.jadwal;
    renderJadwalPage(d.jadwal);
    renderJadwalChat(d.jadwal);
    toast('Jadwal berhasil dibuat!');
  }).catch(()=>{
    document.getElementById('chatLoader').style.display='none';
    toast('Gagal membuat jadwal');
  });
}

// ── RENDER JADWAL DI PAGE ──
function renderJadwalPage(jadwal){
  const el=document.getElementById('jadwalOutput');
  const keys=Object.keys(jadwal).filter(k=>k!=='tidak_terjadwal');
  let html='';
  keys.forEach(tgl=>{
    const items=jadwal[tgl];
    const d=new Date(tgl+'T00:00:00');
    const hari=NAMA_HARI[d.getDay()];
    const isWE=d.getDay()===0||d.getDay()===6;
    html+=`<div class="jadwal-card">
      <div class="day-header">
        <span class="day-name">${hari}, ${tgl}</span>
        <span class="day-badge ${isWE?'db-weekend':'db-kuliah'}">${isWE?'Akhir Pekan':'Hari Kuliah'}</span>
      </div>`;
    items.forEach(item=>{
      const cls='sr-'+item.tipe;
      const icon=item.tipe==='tugas'?'':item.tipe==='istirahat'?'':'';
      const prio=(item.prioritas&&item.prioritas!=='-'&&item.prioritas!=='FIXED')
        ?`<span class="task-prio ${PRIO_CLS[item.prioritas]||''}" style="font-size:.62rem">${item.prioritas}</span>`:'';
      html+=`<div class="sched-row ${cls}">
        <div class="sr-icon">${icon}</div>
        <div class="sr-body">
          <div class="sr-name">${item.nama} ${prio}</div>
          <div class="sr-time">${item.mulai} – ${item.selesai}</div>
          <div class="sr-reason">${item.alasan}</div>
        </div>
      </div>`;
    });
    html+='</div>';
  });
  if(jadwal.tidak_terjadwal?.length){
    html+=`<div class="not-sched">
      <div class="ns-title">Tidak Terjadwal</div>
      ${jadwal.tidak_terjadwal.map(t=>`<div class="ns-item">• ${t.nama}: ${t.alasan}</div>`).join('')}
    </div>`;
  }
  el.innerHTML=html;
}

// ── RENDER JADWAL DI CHAT ──
function renderJadwalChat(jadwal){
  const keys=Object.keys(jadwal).filter(k=>k!=='tidak_terjadwal');
  let totalTugas=0;
  let chatHtml='<div class="bubble-text" style="max-width:100%;padding:0;background:none;border:none">';
  chatHtml+='Berikut jadwal harian optimal kamu<br><br>';
  keys.forEach(tgl=>{
    const items=jadwal[tgl];
    const d=new Date(tgl+'T00:00:00');
    const hari=NAMA_HARI[d.getDay()];
    const isWE=d.getDay()===0||d.getDay()===6;
    chatHtml+=`<div class="day-sep">${hari}, ${tgl} </div>
    <div class="chat-jadwal">`;
    items.forEach(item=>{
      const cls='cj-'+item.tipe;
      const icon=item.tipe==='tugas'?'':item.tipe==='istirahat'?'':'';
      const prio=(item.prioritas&&item.prioritas!=='-'&&item.prioritas!=='FIXED')
        ?`<span class="prio-tag ${PRIO_CLS[item.prioritas]||''}">${item.prioritas}</span>`:'';
      chatHtml+=`<div class="cj-row ${cls}">
        <div class="cj-icon">${icon}</div>
        <div class="cj-body">
          <div class="cj-name">${item.nama}</div>
          <div class="cj-time">${item.mulai} – ${item.selesai}</div>
          <div class="cj-reason">${item.alasan}</div>
        </div>${prio}
      </div>`;
      if(item.tipe==='tugas') totalTugas++;
    });
    chatHtml+='</div>';
  });
  chatHtml+=`<br><b>${totalTugas} tugas</b> berhasil dijadwalkan dalam <b>${keys.length} hari</b>.<br>
  Lihat detail di tab <b>Jadwal</b></div>`;
  addChatBubbleRaw('bot', chatHtml);
  scrollChat();
}

// ── CHAT BUBBLES ──
function addChatBubble(role, html){
  const el=document.getElementById('chatMessages');
  const cls=role==='bot'?'bubble-bot':'bubble-user';
  const av=role==='bot'?'av-bot':'av-user';
  const ico=role==='bot'?'':'';
  const dir=role==='user'?'user':'';
  el.innerHTML+=`<div class="chat-bubble ${cls} ${dir}">
    <div class="bubble-avatar ${av}">${ico}</div>
    <div>
      <div class="bubble-text">${html}</div>
      <div class="bubble-time">${now()}</div>
    </div>
  </div>`;
  scrollChat();
}

function addChatBubbleRaw(role, innerHtml){
  const el=document.getElementById('chatMessages');
  const av=role==='bot'?'av-bot':'av-user';
  const ico=role==='bot'?'':'';
  el.innerHTML+=`<div class="chat-bubble bubble-${role}">
    <div class="bubble-avatar ${av}">${ico}</div>
    <div>${innerHtml}<div class="bubble-time">${now()}</div></div>
  </div>`;
  scrollChat();
}

function scrollChat(){
  setTimeout(()=>{
    const ca=document.getElementById('chatArea');
    ca.scrollTop=ca.scrollHeight;
  },100);
}

// ── SEND CHAT ──
async function sendChat(){
  const inp=document.getElementById('chatInput');
  const msg=inp.value.trim();
  if(!msg) return;
  inp.value='';
  addChatBubble('user',msg);
  const low=msg.toLowerCase();
  
  if(low.includes('jadwal')||low.includes('schedule')){
    if(!tasks.length){
      addChatBubble('bot','Belum ada tugas nih! Silakan tambahkan tugas dulu di tab <b>Tugas</b> ya.');
    } else { buatJadwal(); }
    return;
  } else if(low.includes('prioritas')){
    switchTab('prioritas');
    addChatBubble('bot','Saya tampilkan analisis prioritas tugas kamu! Cek tab <b>Prioritas</b>');
    return;
  } else if(low.includes('reset')||low.includes('hapus semua')){
    resetSemua();
    return;
  }
  
  document.getElementById('chatLoader').style.display='flex';
  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pesan: msg})
    });
    const data = await res.json();
    document.getElementById('chatLoader').style.display='none';
    if(data.error) {
      addChatBubble('bot', 'Maaf, terjadi kesalahan: ' + data.error);
    } else {
      addChatBubble('bot', marked.parse(data.respons));
    }
  } catch(e) {
    document.getElementById('chatLoader').style.display='none';
    addChatBubble('bot', 'Gagal menghubungi server AI.');
  }
}

// ── RESET ──
function resetSemua(){
  fetch('/api/reset',{method:'POST'}).then(()=>{
    tasks=[];
    renderTaskList([]);
    renderPrioList([]);
    updateSummary([]);
    document.getElementById('btn-gen').disabled=true;
    document.getElementById('jadwalOutput').innerHTML=
      '<div class="empty-box" style="padding:40px 16px"><div class="ei"></div><p><b>Jadwal akan muncul di sini</b></p></div>';
    toast('Semua tugas dihapus');
    addChatBubble('bot','Semua tugas telah dihapus. Silakan mulai dari awal!');
  });
}

function newChat(){
  fetch('/api/reset_chat', {method:'POST'}).then(()=>{
    document.getElementById('chatMessages').innerHTML='';
    addChatBubble('bot','Chat baru dimulai! Silakan masukkan tugas atau kegiatanmu.');
  });
}

// ── INIT ──
window.onload=function(){
  const today=new Date().toISOString().split('T')[0];
  document.getElementById('f-deadline').min=today;
  document.getElementById('f-deadline').value=today;
  // Sembunyikan chat input saat bukan di tab chat
  document.querySelector('.chat-input-wrap').style.display='block';
};
</script>
</body>
</html>'''

# ── API ──
@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/tambah', methods=['POST'])
def tambah():
    tugas = request.json
    store["tugas"].append(tugas)
    dari_rule = proses_semua_tugas(store["tugas"])
    nm = {t["nama"]: t for t in dari_rule}
    for t in store["tugas"]:
        info = nm.get(t["nama"], {})
        t["prioritas"]    = info.get("prioritas", "")
        t["skor"]         = info.get("skor", 0)
        t["deadline_hari"]= info.get("deadline_hari", 99)
        t["durasi"]       = info.get("durasi", t.get("durasi"))
        t["alasan"]       = info.get("alasan", "")
    return jsonify({"tugas": store["tugas"]})

@app.route('/api/hapus', methods=['POST'])
def hapus():
    idx = request.json.get("index", -1)
    if 0 <= idx < len(store["tugas"]):
        store["tugas"].pop(idx)
    return jsonify({"tugas": store["tugas"]})

@app.route('/api/jadwal', methods=['POST'])
def jadwal():
    ada_les = request.json.get("ada_les", False)
    if not store["tugas"]:
        return jsonify({"error": "Belum ada tugas!"}), 400
    hasil = buat_jadwal_multihari(store["tugas"], ada_les=ada_les, maks_hari=7)
    return jsonify({"jadwal": hasil})

@app.route('/api/chat', methods=['POST'])
def chat():
    pesan = request.json.get("pesan", "")
    if not pesan:
        return jsonify({"error": "Pesan kosong"}), 400
    try:
        system_prompt = (
            "Kamu adalah SmartPlan Assistant, asisten penjadwalan cerdas yang ramah, santai, dan sangat membantu. "
            "Gunakan bahasa Indonesia yang mengalir, natural, gaul yang sopan, tidak kaku, dan seperti berbicara dengan teman. "
            "ATURAN MUTLAK: JANGAN PERNAH MENGGUNAKAN EMOJI / EMOTICON APAPUN dalam setiap balasanmu. "
            "Bantu pengguna mengelola tugasnya, beri semangat, atau berikan saran. "
            f"Konteks saat ini: Daftar tugas pengguna adalah {store['tugas']}."
        )
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=system_prompt
        )
        history = store.get("chat_history", [])
        chat_session = model.start_chat(history=history)
        response = chat_session.send_message(pesan)
        store["chat_history"] = chat_session.history
        return jsonify({"respons": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/reset_chat', methods=['POST'])
def reset_chat():
    store["chat_history"] = []
    return jsonify({"ok": True})

@app.route('/api/reset', methods=['POST'])
def reset():
    store["tugas"] = []
    store["chat_history"] = []
    return jsonify({"ok": True})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("  SmartPlan Mobile — http://localhost:5000")
    print("="*50 + "\n")
    app.run(host='0.0.0.0', debug=True, port=5000)
