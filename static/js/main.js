/* LabVirtuoso — Main JS
   Lab simulation engine + Chart.js rendering + UI helpers
*/

'use strict';

// ============================================================
// SIDEBAR TOGGLE
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  if (toggle && sidebar) {
    toggle.addEventListener('click', () => sidebar.classList.toggle('open'));
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 900 && !sidebar.contains(e.target) && !toggle.contains(e.target)) {
        sidebar.classList.remove('open');
      }
    });
  }
});

// ============================================================
// COLOUR MAP
// ============================================================
const DISC_COLORS = {
  physics: '#3b82f6', chemistry: '#10b981', biology: '#f59e0b',
  computer_science: '#8b5cf6', electronics: '#ef4444'
};

// ============================================================
// CHART DEFAULTS
// ============================================================
Chart.defaults.color = '#7c859e';
Chart.defaults.font.family = "'JetBrains Mono', monospace";
Chart.defaults.font.size = 11;

function chartDefaults(color = '#00d4aa') {
  return {
    borderColor: color,
    backgroundColor: color + '18',
    borderWidth: 2,
    pointRadius: 2,
    pointHoverRadius: 5,
    tension: 0.4,
    fill: true,
  };
}

function makeGridOpts() {
  return {
    color: 'rgba(255,255,255,0.05)',
    drawBorder: false,
  };
}

// ============================================================
// LAB ENGINE
// ============================================================
const Lab = {
  discipline: null,
  experiment_type: null,
  simResults: null,
  charts: {},
  startTime: null,

  init(discipline, experimentType) {
    this.discipline = discipline;
    this.experiment_type = experimentType;
    this.startTime = Date.now();
    this.bindParams();
    if (window.LabCanvasSim) LabCanvasSim.init(discipline, experimentType);
    console.log(`Lab initialized: ${discipline}/${experimentType}`);
  },

  bindParams() {
    document.querySelectorAll('.param-range').forEach(input => {
      const valueEl = document.getElementById(`val_${input.name}`);
      if (valueEl) {
        valueEl.textContent = input.value;
        input.addEventListener('input', () => { valueEl.textContent = input.value; });
      }
    });
  },

  getParams() {
    const params = {};
    document.querySelectorAll('.param-range, .param-select').forEach(el => {
      const v = parseFloat(el.value);
      params[el.name] = isNaN(v) ? el.value : v;
    });
    return params;
  },

  async runSimulation() {
    const btn = document.getElementById('btnRun');
    const loader = document.getElementById('labLoader');
    if (btn) btn.disabled = true;
    if (loader) loader.classList.add('active');

    try {
      const res = await fetch('/api/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrf() },
        body: JSON.stringify({
          discipline: this.discipline,
          experiment_type: this.experiment_type,
          parameters: this.getParams()
        })
      });
      const data = await res.json();
      if (data.success) {
        this.simResults = data;
        this._lastParams = this.getParams();
        this.renderResults(data);
      } else {
        showToast('Simulation error: ' + (data.error || 'Unknown'), 'danger');
      }
    } catch (e) {
      showToast('Network error. Please try again.', 'danger');
    } finally {
      if (btn) btn.disabled = false;
      if (loader) loader.classList.remove('active');
    }
  },

  renderResults(data) {
    // Show results panel
    const panel = document.getElementById('resultsPanel');
    if (panel) panel.style.display = 'block';
    const empty = document.getElementById('resultsEmpty');
    if (empty) empty.style.display = 'none';

    // Measurements
    const measurements = data.measurements || {};
    const measGrid = document.getElementById('measurementGrid');
    if (measGrid && Object.keys(measurements).length) {
      measGrid.innerHTML = Object.entries(measurements).map(([k, v]) => {
        if (v === null || v === undefined) return '';
        const label = k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
        const isNum = typeof v === 'number';
        return `<div class="measurement-item">
          <div class="measurement-value">${isNum ? formatNum(v) : v}</div>
          <div class="measurement-label">${label}</div>
        </div>`;
      }).join('');
    }

    // Equations
    const equations = data.equations || {};
    const eqBox = document.getElementById('equationsBox');
    if (eqBox && Object.keys(equations).length) {
      eqBox.innerHTML = Object.entries(equations).map(([k, v]) => `
        <div class="equation-label">${k.replace(/_/g, ' ')}</div>
        <div class="equation-box">${v}</div>
      `).join('');
    }

    // Dispatch to discipline-specific renderer
    const renderer = LabRenderers[this.experiment_type];
    if (renderer) renderer(data, this.charts);

    // Canvas simulation
    if (window.LabCanvasSim) LabCanvasSim.onResult(data, this._lastParams || {});
  },

  async submitAnswers() {
    if (!this.simResults) {
      showToast('Please run the simulation first!', 'warning');
      return;
    }
    const answers = {};
    document.querySelectorAll('.answer-input').forEach(el => {
      const v = parseFloat(el.value);
      answers[el.name] = isNaN(v) ? el.value : v;
    });
    const timeSpent = Math.round((Date.now() - this.startTime) / 1000);

    try {
      const res = await fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrf() },
        body: JSON.stringify({
          discipline: this.discipline,
          experiment_type: this.experiment_type,
          parameters: this.getParams(),
          submission_data: answers,
          sim_results: this.simResults,
          time_spent: timeSpent
        })
      });
      const data = await res.json();
      if (data.success) this.renderScore(data.evaluation);
      else showToast('Submission error: ' + data.error, 'danger');
    } catch (e) {
      showToast('Network error.', 'danger');
    }
  },

  renderScore(eval_data) {
    const score = eval_data.score || 0;
    const grade = scoreGrade(score);
    const scorePanel = document.getElementById('scorePanel');
    if (!scorePanel) return;
    scorePanel.style.display = 'block';
    const circle = scorePanel.querySelector('.score-circle');
    if (circle) {
      circle.className = `score-circle grade-${grade}`;
      circle.innerHTML = `<div class="score-num">${Math.round(score)}</div><div class="score-max">/100</div>`;
    }
    const gradeEl = scorePanel.querySelector('.grade-label');
    if (gradeEl) gradeEl.textContent = grade;
    const feedbackEl = document.getElementById('feedbackList');
    if (feedbackEl) {
      feedbackEl.innerHTML = (eval_data.feedback || []).map(f => {
        const cls = f.startsWith('✅') ? 'correct' : f.startsWith('⚠️') ? 'warning' : 'wrong';
        return `<div class="feedback-item feedback-${cls}">${f}</div>`;
      }).join('');
    }
    scorePanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  },

  reset() {
    document.querySelectorAll('.param-range').forEach(el => {
      el.value = el.defaultValue;
      const valEl = document.getElementById(`val_${el.name}`);
      if (valEl) valEl.textContent = el.defaultValue;
    });
    const p = document.getElementById('resultsPanel');
    if (p) p.style.display = 'none';
    const e = document.getElementById('resultsEmpty');
    if (e) e.style.display = 'flex';
    const sp = document.getElementById('scorePanel');
    if (sp) sp.style.display = 'none';
    document.querySelectorAll('.answer-input').forEach(el => el.value = '');
    Object.values(this.charts).forEach(c => c.destroy && c.destroy());
    this.charts = {};
    this.simResults = null;
    if (window.LabCanvasSim) LabCanvasSim.reset();
  }
};

// ============================================================
// DISCIPLINE-SPECIFIC RENDERERS
// ============================================================
const LabRenderers = {

  projectile_motion(data, charts) {
    const traj = data.trajectory || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Trajectory',
          data: traj.map(p => ({ x: p.x, y: p.y })),
          ...chartDefaults('#00d4aa'),
          fill: true,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Horizontal Distance (m)' }, grid: makeGridOpts() },
          y: { type: 'linear', title: { display: true, text: 'Height (m)' }, grid: makeGridOpts(), min: 0 }
        },
        plugins: { legend: { display: false } }
      }
    });
  },

  simple_pendulum(data, charts) {
    const t2Data = data.t2_vs_L_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          {
            label: 'T² vs L',
            data: t2Data.map(d => ({ x: d.L, y: d.T2 })),
            ...chartDefaults('#f59e0b'),
          }
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Length L (m)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'T² (s²)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  ohms_law(data, charts) {
    const iv = data.iv_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'I (mA) vs V',
          data: iv.map(d => ({ x: d.V, y: d.I_mA })),
          ...chartDefaults('#3b82f6'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Voltage V (V)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Current I (mA)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  snells_law(data, charts) {
    const sinTable = data.sin_table || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'sin(r) vs sin(i)',
          data: sinTable.map(d => ({ x: d.sin_i, y: d.sin_r })),
          ...chartDefaults('#10b981'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'sin(i)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'sin(r)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  photoelectric_effect(data, charts) {
    const freqData = data.freq_vs_Vs_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Stopping Potential Vs (V)',
          data: freqData.map(d => ({ x: d.f_THz, y: d.Vs })),
          ...chartDefaults('#8b5cf6'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Frequency (THz)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Stopping Potential Vs (V)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  acid_base_titration(data, charts) {
    const ph = data.ph_curve || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'pH vs Volume Acid Added',
          data: ph.map(d => ({ x: d.V_acid, y: d.pH })),
          ...chartDefaults('#10b981'),
          tension: 0.5,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Volume of Acid (cm³)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'pH' }, min: 0, max: 14, grid: makeGridOpts() }
        }
      }
    });
  },

  electrolysis(data, charts) {
    const tm = data.time_mass_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Mass Deposited (g)',
          data: tm.map(d => ({ x: d.time_min, y: d.mass_g })),
          ...chartDefaults('#f59e0b'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Time (min)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Mass (g)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  enthalpy_neutralisation(data, charts) {
    const tt = data.temp_time_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Temperature (°C)',
          data: tt.map(d => ({ x: d.time_min, y: d.temp_C })),
          ...chartDefaults('#ef4444'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Time (min)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Temperature (°C)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  rate_of_reaction(data, charts) {
    const rd = data.rate_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Rate (1/t)', data: rd.map(d => ({ x: d.conc, y: d.rate_1_t })), ...chartDefaults('#00d4aa') },
          { label: 'Time (s)', data: rd.map(d => ({ x: d.conc, y: d.time_s / 1000 })), ...chartDefaults('#8b5cf6'), borderDash: [5,5] }
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: '[Na₂S₂O₃] (mol/dm³)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Rate / Time' }, grid: makeGridOpts() }
        }
      }
    });
  },

  molar_mass(data, charts) {
    const pv = data.pv_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Volume (dm³) vs Mass (g)',
          data: pv.map(d => ({ x: d.mass_g, y: d.V_dm3 })),
          ...chartDefaults('#3b82f6'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Mass (g)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Volume (dm³)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  osmosis(data, charts) {
    const md = data.mass_vs_concentration || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: '% Mass Change',
          data: md.map(d => ({ x: d.conc, y: d.pct_change })),
          ...chartDefaults('#f59e0b'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: '[Sucrose] (mol/dm³)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: '% Mass Change' }, grid: makeGridOpts() }
        },
        plugins: {
          annotation: { annotations: { line1: { type: 'line', yMin: 0, yMax: 0, borderColor: '#00d4aa', borderDash: [5,5] } } }
        }
      }
    });
  },

  photosynthesis(data, charts) {
    const dd = data.distance_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Rate (bubbles/min)', data: dd.map(d => ({ x: d.distance_cm, y: d.rate_bubbles_min })), ...chartDefaults('#10b981') },
          { label: 'Light Intensity', data: dd.map(d => ({ x: d.distance_cm, y: d.light_intensity })), ...chartDefaults('#fbbf24'), borderDash: [5,5] }
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Distance (cm)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Rate / Intensity' }, grid: makeGridOpts() }
        }
      }
    });
  },

  population_growth(data, charts) {
    const pd = data.population_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Population N',
          data: pd.map(d => ({ x: d.year, y: d.N })),
          ...chartDefaults('#8b5cf6'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Time (years)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Population (N)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  enzyme_activity(data, charts) {
    const sd = data.series_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Reaction Rate',
          data: sd.map(d => ({ x: d.x, y: d.y })),
          ...chartDefaults('#ef4444'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Variable' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Reaction Rate' }, grid: makeGridOpts() }
        }
      }
    });
  },

  sorting_algorithms(data, charts) {
    const cd = data.complexity_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Actual Comparisons', data: cd.map(d => ({ x: d.n, y: d.comparisons })), ...chartDefaults('#8b5cf6') },
          { label: 'n²', data: cd.map(d => ({ x: d.n, y: d.n_squared })), ...chartDefaults('#ef4444'), borderDash: [6,3], fill: false },
          { label: 'n·log₂n', data: cd.map(d => ({ x: d.n, y: d.n_log_n })), ...chartDefaults('#10b981'), borderDash: [3,3], fill: false },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Array Size n' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Operations' }, grid: makeGridOpts() }
        }
      }
    });
  },

  binary_search(data, charts) {
    const cd = data.comparison_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Binary Search (max)', data: cd.map(d => ({ x: d.n, y: d.binary_max })), ...chartDefaults('#00d4aa') },
          { label: 'Linear Search (avg)', data: cd.map(d => ({ x: d.n, y: d.linear_avg })), ...chartDefaults('#ef4444'), borderDash: [5,5] },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Array Size n' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Comparisons' }, grid: makeGridOpts() }
        }
      }
    });
  },

  rc_circuit(data, charts) {
    const vt = data.vt_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Vc (V)', data: vt.map(d => ({ x: d.t_ms, y: d.Vc })), ...chartDefaults('#3b82f6') },
          { label: 'Ic (mA)', data: vt.map(d => ({ x: d.t_ms, y: d.Ic_mA })), ...chartDefaults('#f59e0b'), borderDash: [5,5] },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Time (ms)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Vc (V) / Ic (mA)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  diode_characteristics(data, charts) {
    const iv = data.iv_curve || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'I (mA) vs V',
          data: iv.map(d => ({ x: d.V, y: d.I_mA })),
          ...chartDefaults('#ef4444'),
          tension: 0.2,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Voltage V (V)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Current (mA)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  opamp_inverting(data, charts) {
    const sd = data.sweep_data || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Vout Ideal', data: sd.map(d => ({ x: d.Vin, y: d.Vout_ideal })), ...chartDefaults('#8b5cf6'), borderDash: [5,5], fill: false },
          { label: 'Vout Actual', data: sd.map(d => ({ x: d.Vin, y: d.Vout_actual })), ...chartDefaults('#00d4aa') },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Vin (V)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Vout (V)' }, grid: makeGridOpts() }
        }
      }
    });
  },

  rectifier(data, charts) {
    const wf = data.waveform || [];
    const ctx = getCtx('chartMain');
    if (!ctx) return;
    if (charts.main) charts.main.destroy();
    charts.main = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [
          { label: 'Vin (AC)', data: wf.map(d => ({ x: d.t_ms, y: d.Vin })), ...chartDefaults('#7c859e'), borderDash: [5,5], fill: false },
          { label: 'Vout (Rectified)', data: wf.map(d => ({ x: d.t_ms, y: d.Vout })), ...chartDefaults('#ef4444') },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { type: 'linear', title: { display: true, text: 'Time (ms)' }, grid: makeGridOpts() },
          y: { title: { display: true, text: 'Voltage (V)' }, grid: makeGridOpts() }
        }
      }
    });
  },
};

// ============================================================
// UTILITIES
// ============================================================
function getCtx(id) {
  const el = document.getElementById(id);
  return el ? el.getContext('2d') : null;
}

function formatNum(n) {
  if (Math.abs(n) >= 1e6 || (Math.abs(n) < 0.001 && n !== 0)) {
    return n.toExponential(3);
  }
  return parseFloat(n.toPrecision(6)).toString();
}

function scoreGrade(score) {
  if (score >= 80) return 'A';
  if (score >= 70) return 'B';
  if (score >= 60) return 'C';
  if (score >= 50) return 'D';
  return 'E';
}

function getCsrf() {
  const el = document.querySelector('meta[name="csrf-token"]');
  return el ? el.content : '';
}

function showToast(msg, type = 'info') {
  const container = document.getElementById('toastContainer') || (() => {
    const d = document.createElement('div');
    d.id = 'toastContainer';
    d.style.cssText = 'position:fixed;top:70px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:8px;';
    document.body.appendChild(d);
    return d;
  })();
  const t = document.createElement('div');
  t.className = `alert alert-${type}`;
  t.style.cssText = 'min-width:260px;max-width:380px;animation:fadeIn 0.3s ease;box-shadow:0 4px 20px rgba(0,0,0,0.4);';
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => t.remove(), 4000);
}

// ============================================================
// DASHBOARD ANALYTICS CHARTS
// ============================================================
function initDashboardCharts(historyData) {
  const discMap = {};
  historyData.forEach(h => {
    const d = h.discipline || 'unknown';
    if (!discMap[d]) discMap[d] = { count: 0, total: 0 };
    discMap[d].count++;
    discMap[d].total += h.score || 0;
  });

  const ctx = getCtx('dashDiscChart');
  if (ctx && Object.keys(discMap).length) {
    new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: Object.keys(discMap).map(k => k.replace(/_/g, ' ')),
        datasets: [{
          data: Object.values(discMap).map(v => v.count),
          backgroundColor: Object.keys(discMap).map(k => DISC_COLORS[k] || '#7c859e'),
          borderWidth: 0,
          hoverOffset: 6,
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: 'bottom', labels: { padding: 14, boxWidth: 10 } } }
      }
    });
  }

  const ctx2 = getCtx('dashScoreChart');
  if (ctx2 && historyData.length > 1) {
    const recent = historyData.slice(0, 10).reverse();
    new Chart(ctx2, {
      type: 'line',
      data: {
        labels: recent.map((_, i) => `#${i+1}`),
        datasets: [{
          label: 'Score',
          data: recent.map(h => h.score || 0),
          ...chartDefaults('#00d4aa'),
        }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: {
          x: { grid: makeGridOpts() },
          y: { min: 0, max: 100, grid: makeGridOpts() }
        },
        plugins: { legend: { display: false } }
      }
    });
  }
}

// Expose globally
window.Lab = Lab;
window.initDashboardCharts = initDashboardCharts;
