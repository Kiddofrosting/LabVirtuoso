/**
 * LabVirtuoso — Canvas Simulation Engine
 * Provides real-time animated canvas simulations for every experiment.
 * Integrates with lab.html: called by Lab.runSimulation() after API response.
 *
 * Usage (called automatically by main.js Lab engine):
 *   LabCanvasSim.init(discipline, experimentType)   → sets up canvas panel
 *   LabCanvasSim.onResult(data, params)              → starts animation with sim data
 *   LabCanvasSim.reset()                             → stops animation, clears canvas
 */

'use strict';

const LabCanvasSim = (() => {

  // ── State ────────────────────────────────────────────────
  let _animId = null;
  let _currentStop = null;   // function to cleanly stop current animation
  let _discipline = null;
  let _expType = null;

  // ── Helpers ──────────────────────────────────────────────
  function stopAnim() {
    if (_animId) { cancelAnimationFrame(_animId); _animId = null; }
    if (_currentStop) { try { _currentStop(); } catch(e){} _currentStop = null; }
  }

  function getCanvas() { return document.getElementById('labSimCanvas'); }
  function getCtx() { const c = getCanvas(); return c ? c.getContext('2d') : null; }

  function clearCanvas() {
    const ctx = getCtx();
    if (ctx) { ctx.fillStyle = '#06080e'; ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height); }
  }

  function idlePlaceholder(label) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle = 'rgba(255,255,255,0.06)';
    ctx.font = '13px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillText('▶  Run simulation to start animation', W/2, H/2 - 8);
    ctx.font = '11px "JetBrains Mono", monospace';
    ctx.fillStyle = 'rgba(255,255,255,0.03)';
    ctx.fillText(label, W/2, H/2 + 16);
    ctx.textAlign = 'left';
  }

  function updateLive(id, val) {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  }

  function drawGrid(ctx, W, H) {
    ctx.strokeStyle = '#0e1320'; ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 60) { ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }
    for (let y = 0; y < H; y += 40) { ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }
  }

  function drawAxes(ctx, W, H, ml=45, mb=30) {
    ctx.strokeStyle = '#374151'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(ml, H-mb); ctx.lineTo(W-10, H-mb); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ml, 10); ctx.lineTo(ml, H-mb); ctx.stroke();
  }

  // Maps data point to canvas pixel
  function mapX(val, minV, maxV, W, ml=45) { return ml + (val - minV) / (maxV - minV) * (W - ml - 10); }
  function mapY(val, minV, maxV, H, mb=30) { return H - mb - (val - minV) / (maxV - minV) * (H - mb - 14); }

  function plotLine(ctx, pts, color, lw=2, dash=[]) {
    if (!pts || pts.length < 2) return;
    ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.setLineDash(dash);
    ctx.beginPath();
    pts.forEach((p, i) => i === 0 ? ctx.moveTo(p[0], p[1]) : ctx.lineTo(p[0], p[1]));
    ctx.stroke(); ctx.setLineDash([]);
  }

  // ── SIMULATIONS ──────────────────────────────────────────

  // ─ PROJECTILE MOTION ─────────────────────────────────────
  function simProjectile(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const traj = data.trajectory || [];
    if (traj.length < 2) { clearCanvas(); return; }

    const maxX = Math.max(...traj.map(p => p.x)) * 1.05;
    const maxY = Math.max(...traj.map(p => p.y), 1) * 1.15;
    const GND = H - 38;
    const scX = (W - 60) / (maxX || 1);
    const scY = (GND - 20) / (maxY || 1);
    const sc = Math.min(scX, scY);
    let idx = 0;

    function step() {
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);

      // Ground
      ctx.fillStyle = '#0c1018'; ctx.fillRect(0, GND, W, H - GND);
      ctx.strokeStyle = '#1c2535'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, GND); ctx.lineTo(W, GND); ctx.stroke();

      // Axis labels
      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      for (let xi = 0; xi <= maxX; xi += Math.ceil(maxX/6)) {
        const px = 30 + xi * sc;
        ctx.fillText(xi.toFixed(0)+'m', px - 6, GND + 14);
      }
      for (let yi = 0; yi <= maxY; yi += Math.ceil(maxY/5)) {
        const py = GND - yi * sc;
        ctx.fillText(yi.toFixed(0), 2, py + 3);
      }

      // Trail gradient
      for (let i = 1; i <= idx && i < traj.length; i++) {
        const a = i / traj.length;
        ctx.strokeStyle = `rgba(0,212,170,${a * 0.6})`;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(30 + traj[i-1].x * sc, GND - traj[i-1].y * sc);
        ctx.lineTo(30 + traj[i].x * sc, GND - traj[i].y * sc);
        ctx.stroke();
      }

      // Ball
      if (idx < traj.length) {
        const p = traj[idx];
        const bx = 30 + p.x * sc, by = GND - p.y * sc;
        ctx.shadowColor = '#00d4aa'; ctx.shadowBlur = 16;
        ctx.fillStyle = '#00d4aa';
        ctx.beginPath(); ctx.arc(bx, by, 8, 0, Math.PI * 2); ctx.fill();
        ctx.shadowBlur = 0;
        // velocity vector
        const vs = 1.8;
        ctx.strokeStyle = 'rgba(251,191,36,0.8)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + p.vx * vs, by - p.vy * vs); ctx.stroke();

        updateLive('cLiveX', p.x.toFixed(1)+' m');
        updateLive('cLiveY', Math.max(0, p.y).toFixed(1)+' m');
        updateLive('cLiveT', p.t.toFixed(2)+' s');
        updateLive('cLiveSpd', Math.sqrt(p.vx**2+p.vy**2).toFixed(1)+' m/s');
      } else {
        // Landing marker
        const lp = traj[traj.length - 1];
        const lx = 30 + lp.x * sc;
        ctx.strokeStyle = '#34d399'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(lx - 6, GND); ctx.lineTo(lx + 6, GND);
        ctx.moveTo(lx, GND - 8); ctx.lineTo(lx, GND + 4); ctx.stroke();
        updateLive('cLiveRange', lp.x.toFixed(1)+' m');
        return; // stop
      }

      idx += Math.max(1, Math.floor(traj.length / 80));
      if (idx >= traj.length) idx = traj.length; // land next frame
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ SIMPLE PENDULUM ───────────────────────────────────────
  function simPendulum(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const L = parseFloat(params.length || params.pendulum_length || 1.0);
    const angle0 = parseFloat(params.initial_angle || params.angle || 15) * Math.PI / 180;
    const g = 9.81, damp = 0.002;
    const cx = W / 2, pivotY = 30;
    const pxL = Math.min(H - 80, 220) * Math.min(1, L / 2.0);

    let th = angle0, om = 0, t = 0;
    const dt = 0.02;
    let trail = [];

    function rk4(th, om) {
      const f = (t2, w) => -(g / L) * Math.sin(t2) - damp * w;
      const k1w = f(th, om), k1t = om;
      const k2w = f(th + .5*dt*k1t, om + .5*dt*k1w), k2t = om + .5*dt*k1w;
      const k3w = f(th + .5*dt*k2t, om + .5*dt*k2w), k3t = om + .5*dt*k2w;
      const k4w = f(th + dt*k3t, om + dt*k3w), k4t = om + dt*k3w;
      return { th: th + dt/6*(k1t+2*k2t+2*k3t+k4t), om: om + dt/6*(k1w+2*k2w+2*k3w+k4w) };
    }

    function step() {
      const res = rk4(th, om); th = res.th; om = res.om; t += dt;
      const bx = cx + Math.sin(th) * pxL, by = pivotY + Math.cos(th) * pxL;
      trail.push({ x: bx, y: by });
      if (trail.length > 200) trail.shift();

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);

      // Trail
      for (let i = 1; i < trail.length; i++) {
        const a = i / trail.length;
        ctx.strokeStyle = `rgba(0,212,255,${a * 0.4})`; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(trail[i-1].x, trail[i-1].y);
        ctx.lineTo(trail[i].x, trail[i].y); ctx.stroke();
      }

      // Rod
      ctx.strokeStyle = '#6b7280'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(cx, pivotY); ctx.lineTo(bx, by); ctx.stroke();

      // Pivot
      ctx.fillStyle = '#9ca3af';
      ctx.beginPath(); ctx.arc(cx, pivotY, 5, 0, Math.PI * 2); ctx.fill();

      // Bob
      ctx.shadowColor = '#00d4ff'; ctx.shadowBlur = 18;
      ctx.fillStyle = '#00d4ff';
      ctx.beginPath(); ctx.arc(bx, by, 11, 0, Math.PI * 2); ctx.fill();
      ctx.shadowBlur = 0;

      // Energy bars
      const KE = 0.5 * L * L * om * om;
      const PE = g * L * (1 - Math.cos(th));
      const E0 = g * L * (1 - Math.cos(angle0));
      const barW = 100, bx0 = W - 130, byStart = 30;
      ctx.fillStyle = '#1f2937'; ctx.fillRect(bx0, byStart, barW + 8, 60);
      ctx.fillStyle = '#3b82f6'; ctx.fillRect(bx0 + 4, byStart + 4, (KE / E0) * barW, 24);
      ctx.fillStyle = '#f59e0b'; ctx.fillRect(bx0 + 4, byStart + 32, (PE / E0) * barW, 24);
      ctx.fillStyle = '#9ca3af'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('KE', bx0 + 4, byStart + 16);
      ctx.fillText('PE', bx0 + 4, byStart + 44);

      // Period display
      const T_approx = 2 * Math.PI * Math.sqrt(L / g);
      updateLive('cLiveAngle', (th * 180 / Math.PI).toFixed(1) + '°');
      updateLive('cLivePeriod', T_approx.toFixed(3) + ' s');
      updateLive('cLiveTime', t.toFixed(1) + ' s');

      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ OHM'S LAW ────────────────────────────────────────────
  function simOhmsLaw(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const R = parseFloat(params.resistance || 100);
    const V = parseFloat(params.voltage || 5);
    let t = 0;

    // Draw circuit with animated electrons
    function step() {
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      const cx = W/2, cy = H/2;
      const bw = 220, bh = 140;

      // Circuit rectangle
      ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2.5;
      ctx.strokeRect(cx - bw/2, cy - bh/2, bw, bh);

      // Battery (left side)
      const batX = cx - bw/2;
      ctx.strokeStyle = '#60a5fa'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(batX, cy - 18); ctx.lineTo(batX, cy + 18); ctx.stroke();
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(batX - 6, cy - 9); ctx.lineTo(batX - 6, cy + 9); ctx.stroke();
      ctx.fillStyle = '#60a5fa'; ctx.font = 'bold 11px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText(V.toFixed(1)+'V', batX - 20, cy + 4);

      // Resistor symbol (top)
      const rx = cx, ry = cy - bh/2;
      ctx.strokeStyle = '#f87171'; ctx.lineWidth = 2;
      ctx.beginPath();
      let rx0 = cx - 40;
      ctx.moveTo(rx0, ry);
      for (let i = 0; i < 6; i++) {
        ctx.lineTo(rx0 + i*13 + 7, ry - (i%2===0 ? 12 : -12));
      }
      ctx.lineTo(cx + 40, ry);
      ctx.stroke();
      ctx.fillStyle = '#f87171'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText(R.toFixed(0)+'Ω', cx, ry - 18);

      // Ammeter (right side)
      const amX = cx + bw/2;
      ctx.strokeStyle = '#34d399'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(amX, cy, 16, 0, Math.PI*2); ctx.stroke();
      ctx.fillStyle = '#34d399'; ctx.font = 'bold 10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText('A', amX, cy + 4);

      // Animated electrons
      const I = V / R;
      const nElec = 8;
      t += 0.016 * Math.sqrt(I * 10);
      const perimeter = 2 * (bw + bh);
      for (let i = 0; i < nElec; i++) {
        const frac = ((t * 0.4 + i / nElec) % 1);
        let ex, ey;
        const pos = frac * perimeter;
        if (pos < bw) { ex = cx - bw/2 + pos; ey = cy - bh/2; }
        else if (pos < bw + bh) { ex = cx + bw/2; ey = cy - bh/2 + (pos - bw); }
        else if (pos < 2*bw + bh) { ex = cx + bw/2 - (pos - bw - bh); ey = cy + bh/2; }
        else { ex = cx - bw/2; ey = cy + bh/2 - (pos - 2*bw - bh); }

        ctx.fillStyle = `rgba(251,191,36,${0.5 + 0.4 * Math.sin(t*4 + i)})`;
        ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 6;
        ctx.beginPath(); ctx.arc(ex, ey, 4, 0, Math.PI*2); ctx.fill();
      }
      ctx.shadowBlur = 0;

      // Live readings
      ctx.fillStyle = '#e2e8f0'; ctx.font = '11px JetBrains Mono'; ctx.textAlign = 'left';
      ctx.fillText(`I = ${(I * 1000).toFixed(2)} mA`, 14, H - 40);
      ctx.fillText(`P = ${(V * I * 1000).toFixed(2)} mW`, 14, H - 24);

      updateLive('cLiveCurrent', (I * 1000).toFixed(2) + ' mA');
      updateLive('cLivePower', (V * I * 1000).toFixed(2) + ' mW');
      updateLive('cLiveR', R.toFixed(1) + ' Ω');
      ctx.textAlign = 'left';

      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ SNELL'S LAW ──────────────────────────────────────────
  function simSnellsLaw(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const n = parseFloat(data.refractive_index || 1.5);
    const theta1 = parseFloat(params.incident_angle || 30) * Math.PI / 180;
    const theta2 = Math.asin(Math.sin(theta1) / n);
    const midY = H / 2;
    let t = 0;

    function step() {
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

      // Media labels
      ctx.fillStyle = 'rgba(59,130,246,0.06)'; ctx.fillRect(0, 0, W, midY);
      ctx.fillStyle = 'rgba(16,185,129,0.06)'; ctx.fillRect(0, midY, W, midY);

      ctx.fillStyle = '#3b82f6'; ctx.font = '11px JetBrains Mono'; ctx.textAlign = 'left';
      ctx.fillText('Medium 1 (n₁ = 1.00 air)', 12, 20);
      ctx.fillStyle = '#10b981';
      ctx.fillText(`Medium 2 (n₂ = ${n.toFixed(3)})`, 12, midY + 20);

      // Interface
      ctx.strokeStyle = '#374151'; ctx.lineWidth = 2; ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(0, midY); ctx.lineTo(W, midY); ctx.stroke();
      ctx.setLineDash([]);

      // Normal line
      ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 1; ctx.setLineDash([4,4]);
      ctx.beginPath(); ctx.moveTo(W/2, 10); ctx.lineTo(W/2, H - 10); ctx.stroke();
      ctx.setLineDash([]);

      // Animated photon on incident ray
      const rayLen = midY - 20;
      const frac = (t * 0.8) % 1;
      const phX = W/2 - Math.sin(theta1) * rayLen * frac;
      const phY = midY - Math.cos(theta1) * rayLen * frac;

      // Incident ray
      ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(W/2 - Math.sin(theta1) * rayLen, midY - Math.cos(theta1) * rayLen);
      ctx.lineTo(W/2, midY); ctx.stroke();

      // Refracted ray
      const refLen = H - midY - 20;
      ctx.strokeStyle = '#00d4ff'; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(W/2, midY);
      ctx.lineTo(W/2 + Math.sin(theta2) * refLen, midY + Math.cos(theta2) * refLen);
      ctx.stroke();

      // Reflected ray (faint)
      ctx.strokeStyle = 'rgba(251,191,36,0.3)'; ctx.lineWidth = 1.5; ctx.setLineDash([4,4]);
      ctx.beginPath(); ctx.moveTo(W/2, midY);
      ctx.lineTo(W/2 + Math.sin(theta1) * rayLen * 0.6, midY - Math.cos(theta1) * rayLen * 0.6);
      ctx.stroke(); ctx.setLineDash([]);

      // Photon
      ctx.fillStyle = '#fbbf24'; ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 12;
      ctx.beginPath(); ctx.arc(phX, phY, 5, 0, Math.PI*2); ctx.fill();
      ctx.shadowBlur = 0;

      // Angles arcs
      ctx.strokeStyle = 'rgba(251,191,36,0.5)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(W/2, midY, 40, -Math.PI/2 - theta1, -Math.PI/2); ctx.stroke();
      ctx.strokeStyle = 'rgba(0,212,255,0.5)';
      ctx.beginPath(); ctx.arc(W/2, midY, 40, Math.PI/2, Math.PI/2 + theta2); ctx.stroke();

      ctx.fillStyle = '#fbbf24'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText('θ₁='+Math.round(theta1*180/Math.PI)+'°', W/2 - 55, midY - 10);
      ctx.fillStyle = '#00d4ff';
      ctx.fillText('θ₂='+Math.round(theta2*180/Math.PI)+'°', W/2 + 55, midY + 18);

      t += 0.016;
      updateLive('cLiveTheta2', (theta2 * 180 / Math.PI).toFixed(2) + '°');
      updateLive('cLiveN', n.toFixed(4));
      ctx.textAlign = 'left';
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ PHOTOELECTRIC EFFECT ──────────────────────────────────
  function simPhotoelectric(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const KE = parseFloat(data.KE_max_eV || 0);
    const freq = parseFloat(params.frequency_THz || params.frequency || 600);
    let t = 0, photons = [], electrons = [];

    function addParticles() {
      if (Math.random() < 0.08) {
        photons.push({ x: W - 20, y: 30 + Math.random() * (H * 0.55), vx: -3, vy: 0.3 + Math.random() * 0.4, life: 1 });
      }
    }

    function step() {
      t += 0.016; addParticles();
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);

      // Metal plate
      ctx.fillStyle = '#1e3a5f'; ctx.fillRect(60, H*0.2, 60, H*0.6);
      ctx.strokeStyle = '#3b82f6'; ctx.lineWidth = 2; ctx.strokeRect(60, H*0.2, 60, H*0.6);
      ctx.fillStyle = '#60a5fa'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText('Metal', 90, H*0.5);

      // Collector plate
      ctx.fillStyle = '#1a3a2a'; ctx.fillRect(W - 80, H*0.2, 30, H*0.6);
      ctx.strokeStyle = '#10b981'; ctx.lineWidth = 1.5; ctx.strokeRect(W - 80, H*0.2, 30, H*0.6);

      // Update photons
      photons = photons.filter(p => p.x > 55 && p.life > 0);
      photons.forEach(p => {
        p.x += p.vx; p.y += p.vy;
        // Hit plate
        if (p.x <= 125 && p.x > 120 && KE > 0) {
          electrons.push({ x: 125, y: p.y, vx: 2.5 + KE * 0.8, vy: (Math.random()-0.5)*1.5, life: 1 });
          p.life = 0;
        } else if (p.x <= 125) { p.life = 0; }
        // Draw photon
        const wl = freq < 500 ? '#a78bfa' : freq < 600 ? '#3b82f6' : freq < 700 ? '#10b981' : '#f59e0b';
        ctx.fillStyle = wl; ctx.shadowColor = wl; ctx.shadowBlur = 8;
        ctx.beginPath(); ctx.arc(p.x, p.y, 5, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;
      });

      // Update electrons
      electrons = electrons.filter(e => e.x < W - 45 && e.life > 0);
      electrons.forEach(e => {
        e.x += e.vx; e.y += e.vy;
        ctx.fillStyle = '#fbbf24'; ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 6;
        ctx.beginPath(); ctx.arc(e.x, e.y, 4, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;
      });

      // Labels
      ctx.fillStyle = '#9ca3af'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillStyle = '#a78bfa'; ctx.fillText('→ Photons', W - 40, H*0.15);
      ctx.fillStyle = '#fbbf24'; ctx.fillText('e⁻ →', 200, H*0.45);

      updateLive('cLiveKE', KE.toFixed(3) + ' eV');
      updateLive('cLiveFreq', freq.toFixed(0) + ' THz');
      ctx.textAlign = 'left';
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ ACID-BASE TITRATION ───────────────────────────────────
  function simTitration(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const phCurve = data.ph_curve || [];
    let t = 0;

    const pKa = 4.74;
    const Va = 25, Cb = 0.1;
    const Ca = parseFloat(params.acid_concentration || 0.1);
    const epV = Va * Ca / Cb;

    function calcPH(v) {
      const Ka = 10**(-pKa);
      const ma = Ca * Va / 1000, mb = Cb * v / 1000;
      const ex = mb - ma;
      if (v === 0) return -Math.log10(Math.sqrt(Ka * Ca));
      if (ex < -1e-9) { const mA = mb, mHA = ma - mb; if (mA < 1e-10) return -Math.log10(Math.sqrt(Ka*Ca)); return pKa + Math.log10(mA/mHA); }
      if (Math.abs(ex) < 1e-9) return 8.72;
      const Vtot = (Va + v) / 1000; return 14 + Math.log10(ex / Vtot);
    }

    // Use the running volume from t animation
    let animVol = 0;

    function step() {
      animVol = Math.min(60, animVol + 0.15);
      t += 0.016;

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);

      const ML = 45, MB = 30, pW = W - ML - 10, pH_H = H - MB - 14;

      // Axes
      drawAxes(ctx, W, H);
      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      for (let ph2 = 0; ph2 <= 14; ph2 += 2) {
        const py2 = mapY(ph2, 0, 14, H); ctx.fillText(ph2, 2, py2 + 3);
      }
      for (let v2 = 0; v2 <= 60; v2 += 10) {
        const px2 = mapX(v2, 0, 60, W); ctx.fillText(v2, px2 - 4, H - 16);
      }
      ctx.fillText('pH', ML + 4, 18); ctx.fillText('V NaOH (mL) →', W - 120, H - 4);

      // pH zones
      ctx.fillStyle = 'rgba(255,107,53,0.04)'; ctx.fillRect(ML, mapY(7, 0, 14, H), pW, mapY(0, 0, 14, H) - mapY(7, 0, 14, H));
      ctx.fillStyle = 'rgba(0,212,255,0.04)'; ctx.fillRect(ML, mapY(14, 0, 14, H), pW, mapY(7, 0, 14, H) - mapY(14, 0, 14, H));

      // EP line
      const epX = mapX(epV, 0, 60, W);
      ctx.strokeStyle = 'rgba(52,211,153,0.4)'; ctx.setLineDash([4,4]); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(epX, 12); ctx.lineTo(epX, H - MB); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = 'rgba(52,211,153,0.8)'; ctx.fillText('EP', epX + 3, 20);

      // Full pH curve (faint)
      ctx.strokeStyle = 'rgba(255,107,53,0.25)'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      for (let v2 = 0; v2 <= 60; v2 += 0.5) {
        const ph2 = calcPH(v2), px2 = mapX(v2, 0, 60, W), py2 = mapY(ph2, 0, 14, H);
        v2 === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      }
      ctx.stroke();

      // Animated curve up to current vol
      ctx.strokeStyle = '#ff6b35'; ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let v2 = 0; v2 <= animVol; v2 += 0.3) {
        const ph2 = calcPH(v2), px2 = mapX(v2, 0, 60, W), py2 = mapY(ph2, 0, 14, H);
        v2 === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      }
      ctx.stroke();

      // Current dot
      const curPH = calcPH(animVol);
      const dx = mapX(animVol, 0, 60, W), dy = mapY(curPH, 0, 14, H);
      ctx.fillStyle = '#fff'; ctx.shadowColor = '#ff6b35'; ctx.shadowBlur = 12;
      ctx.beginPath(); ctx.arc(dx, dy, 6, 0, Math.PI*2); ctx.fill();
      ctx.shadowBlur = 0;

      // Flask color indicator
      const flaskColor = curPH < 8.2 ? 'rgba(251,191,36,0.6)' : 'rgba(233,101,200,0.7)';
      ctx.fillStyle = flaskColor;
      ctx.beginPath(); ctx.ellipse(W - 50, H - 55, 22, 28, 0, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = '#6b7280'; ctx.lineWidth = 1.5; ctx.strokeRect(W-65, H-85, 30, 8);

      updateLive('cLivePH', curPH.toFixed(2));
      updateLive('cLiveVol', animVol.toFixed(1) + ' mL');
      updateLive('cLiveInd', curPH < 8.2 ? 'Colorless' : curPH < 10 ? '🌸 Pink' : '🟣 Deep Pink');

      if (animVol < 60) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ ELECTROLYSIS ─────────────────────────────────────────
  function simElectrolysis(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const I = parseFloat(params.current || 1.0);
    const F = 96485, n_e = 2, MZn = 65.38, MCu = 63.55;
    let t = 0, znDep = 0, cuDep = 0;

    function step() {
      t += 0.016;
      znDep += MZn * I * 0.016 / (n_e * F);
      cuDep += MCu * I * 0.016 / (n_e * F);

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

      // Beakers
      ctx.strokeStyle = '#60a5fa'; ctx.lineWidth = 2; ctx.fillStyle = 'rgba(96,165,250,0.05)';
      ctx.fillRect(50, 90, 180, 220); ctx.strokeRect(50, 90, 180, 220);
      ctx.strokeStyle = '#f87171'; ctx.fillStyle = 'rgba(248,113,113,0.05)';
      ctx.fillRect(350, 90, 180, 220); ctx.strokeRect(350, 90, 180, 220);

      // Electrodes
      ctx.strokeStyle = '#9ca3af'; ctx.lineWidth = 7;
      ctx.beginPath(); ctx.moveTo(120, 45); ctx.lineTo(120, 280); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(460, 45); ctx.lineTo(460, 280); ctx.stroke();

      // Electrode labels
      ctx.fillStyle = '#9ca3af'; ctx.font = 'bold 11px Instrument Sans'; ctx.textAlign = 'center';
      ctx.fillText('Zn (−)', 120, 38); ctx.fillText('Cu (+)', 460, 38);

      // Wire
      ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(120, 45); ctx.lineTo(290, 22); ctx.lineTo(460, 45); ctx.stroke();

      // Voltmeter
      ctx.fillStyle = '#1f2937'; ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(290, 22, 20, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#fbbf24'; ctx.font = 'bold 9px JetBrains Mono';
      ctx.fillText('1.10V', 290, 26);

      // Electron animation
      for (let i = 0; i < 6; i++) {
        const frac = ((t * 0.45 + i / 6) % 1);
        const ex = 120 + (460 - 120) * frac;
        const ey = 22 + Math.sin(frac * Math.PI) * (-16);
        ctx.fillStyle = `rgba(251,191,36,${0.35 + 0.5 * Math.sin(t * 3 + i)})`;
        ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 5;
        ctx.beginPath(); ctx.arc(ex, ey, 4, 0, Math.PI*2); ctx.fill();
      }
      ctx.shadowBlur = 0;

      // Salt bridge
      ctx.fillStyle = 'rgba(52,211,153,0.12)'; ctx.strokeStyle = '#34d399'; ctx.lineWidth = 1.5;
      ctx.fillRect(228, 155, 124, 24); ctx.strokeRect(228, 155, 124, 24);
      ctx.fillStyle = '#34d399'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Salt Bridge', 248, 170);

      // Bubbles at cathode
      for (let b = 0; b < 4; b++) {
        const by2 = 280 - ((t * 35 + b * 28) % 200);
        ctx.fillStyle = `rgba(248,113,113,${0.45 + 0.2 * Math.sin(t * 2 + b)})`;
        ctx.beginPath(); ctx.arc(470 + b * 7, by2, 4, 0, Math.PI*2); ctx.fill();
      }

      // Labels
      ctx.fillStyle = '#60a5fa'; ctx.font = '11px Instrument Sans';
      ctx.fillText('ZnSO₄(aq)', 95, H - 55);
      ctx.fillStyle = '#f87171'; ctx.fillText('CuSO₄(aq)', 390, H - 55);

      ctx.textAlign = 'left';
      updateLive('cLiveZn', (znDep * 1000).toFixed(4) + ' g');
      updateLive('cLiveCu', (cuDep * 1000).toFixed(4) + ' g');
      updateLive('cLiveCharge', (I * t).toFixed(2) + ' C');
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ ENTHALPY OF NEUTRALISATION ────────────────────────────
  function simEnthalpy(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const tempData = data.temp_time_data || [];
    let idx = 0;

    if (tempData.length < 2) { clearCanvas(); return; }
    const maxT = Math.max(...tempData.map(d => d.time_min)) || 10;
    const minTemp = Math.min(...tempData.map(d => d.temp_C)) - 1;
    const maxTemp = Math.max(...tempData.map(d => d.temp_C)) + 1;
    let trail = [];

    function step() {
      if (idx < tempData.length) {
        trail.push(tempData[idx]);
        idx += Math.max(1, Math.floor(tempData.length / 90));
      }

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Temp (°C)', 48, 18); ctx.fillText('Time (min) →', W - 100, H - 4);

      // Axes labels
      for (let temp2 = Math.ceil(minTemp); temp2 <= maxTemp; temp2 += Math.ceil((maxTemp - minTemp) / 5)) {
        const py2 = mapY(temp2, minTemp, maxTemp, H);
        ctx.fillText(temp2.toFixed(0), 2, py2 + 3);
      }

      // Temp curve
      if (trail.length > 1) {
        ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        trail.forEach((d, i) => {
          const px2 = mapX(d.time_min, 0, maxT, W);
          const py2 = mapY(d.temp_C, minTemp, maxTemp, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        // Dot
        const last = trail[trail.length - 1];
        const dx2 = mapX(last.time_min, 0, maxT, W);
        const dy2 = mapY(last.temp_C, minTemp, maxTemp, H);
        ctx.fillStyle = '#ef4444'; ctx.shadowColor = '#ef4444'; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(dx2, dy2, 6, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;

        updateLive('cLiveTemp', last.temp_C.toFixed(2) + ' °C');
        updateLive('cLiveTime', last.time_min.toFixed(1) + ' min');
      }

      // Flask animation
      const curTemp = trail.length ? trail[trail.length-1].temp_C : minTemp;
      const heat = (curTemp - minTemp) / (maxTemp - minTemp);
      ctx.fillStyle = `rgba(239,68,68,${0.15 + heat * 0.5})`;
      ctx.beginPath(); ctx.ellipse(W - 55, H - 60, 25, 35, 0, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = '#6b7280'; ctx.lineWidth = 1.5; ctx.strokeRect(W-62, H-95, 14, 10);

      if (idx < tempData.length) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ RATE OF REACTION ─────────────────────────────────────
  function simRateOfReaction(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const rateData = data.rate_data || [];
    let t = 0, opacity = 1.0;

    // Cross disappearance animation
    const conc = parseFloat(params.concentration || 0.1);
    const timeS = parseFloat(data.time_to_disappear_s || 30);

    function step() {
      t += 0.016;
      opacity = Math.max(0, 1 - (t / timeS));

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

      // Conical flask
      ctx.fillStyle = `rgba(255,255,255,${opacity * 0.1})`;
      ctx.beginPath();
      ctx.moveTo(W/2 - 80, 80); ctx.lineTo(W/2 - 40, H - 60);
      ctx.lineTo(W/2 + 40, H - 60); ctx.lineTo(W/2 + 80, 80); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#6b7280'; ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(W/2 - 80, 80); ctx.lineTo(W/2 - 40, H - 60);
      ctx.lineTo(W/2 + 40, H - 60); ctx.lineTo(W/2 + 80, 80); ctx.closePath(); ctx.stroke();

      // Cross symbol inside flask
      const crossOpacity = opacity;
      ctx.strokeStyle = `rgba(239,68,68,${crossOpacity})`; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(W/2 - 25, H/2 - 25); ctx.lineTo(W/2 + 25, H/2 + 25); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(W/2 + 25, H/2 - 25); ctx.lineTo(W/2 - 25, H/2 + 25); ctx.stroke();

      // Timer
      ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 14px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText(`t = ${t.toFixed(1)} s`, W/2, 40);
      ctx.fillStyle = '#9ca3af'; ctx.font = '11px JetBrains Mono';
      ctx.fillText(`[Na₂S₂O₃] = ${conc.toFixed(3)} mol/dm³`, W/2, 60);

      if (opacity <= 0) {
        ctx.fillStyle = '#34d399'; ctx.font = 'bold 13px JetBrains Mono';
        ctx.fillText('✓ Cross disappeared!', W/2, H/2 + 55);
      }

      // Rate bar graph (right side)
      if (rateData.length > 0) {
        const barX = W - 180;
        ctx.fillStyle = '#374151'; ctx.fillRect(barX, 30, 170, H - 50);
        ctx.fillStyle = '#9ca3af'; ctx.font = '9px JetBrains Mono'; ctx.textAlign = 'left';
        ctx.fillText('Rate vs [Conc]', barX + 5, 45);
        const maxRate = Math.max(...rateData.map(r => r.rate_1_t));
        rateData.forEach((r, i) => {
          const bh = ((r.rate_1_t / maxRate) * (H - 100));
          const bx2 = barX + 10 + i * (140 / rateData.length);
          const bw = (140 / rateData.length) - 2;
          const highlight = Math.abs(r.conc - conc) < 0.01;
          ctx.fillStyle = highlight ? '#00d4aa' : '#3b82f6';
          ctx.fillRect(bx2, H - 40 - bh, bw, bh);
        });
      }

      updateLive('cLiveTime', t.toFixed(1) + ' s');
      updateLive('cLiveRate', (1 / Math.max(0.01, t)).toExponential(2));
      updateLive('cLiveOpacity', (opacity * 100).toFixed(0) + '%');
      ctx.textAlign = 'left';

      if (opacity > 0 || t < timeS + 3) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ OSMOSIS ──────────────────────────────────────────────
  function simOsmosis(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const conc = parseFloat(params.sucrose_concentration || 0.5);
    const massChange = parseFloat(data.percentage_change || 0);
    const isHyper = massChange < 0; // shrinking
    let t = 0;
    const particles = [];
    const memX = W / 2;

    // Init particles: left = cell interior (water-rich), right = sucrose solution
    for (let i = 0; i < 50; i++) {
      particles.push({ x: 40 + Math.random() * (memX - 80), y: 50 + Math.random() * (H - 100), vx: (Math.random() - 0.5) * 2, vy: (Math.random() - 0.5) * 2, side: 'L', col: '#34d399' });
    }
    for (let i = 0; i < 20; i++) {
      particles.push({ x: memX + 20 + Math.random() * (W - memX - 60), y: 50 + Math.random() * (H - 100), vx: (Math.random() - 0.5) * 2, vy: (Math.random() - 0.5) * 2, side: 'R', col: '#a78bfa' });
    }

    const pores = [0.25, 0.5, 0.75].map(f => 50 + f * (H - 100));
    const xferRate = isHyper ? 0.12 : 0.04; // net direction depends on osmolarity

    function step() {
      t += 0.016;
      particles.forEach(p => {
        p.x += p.vx; p.y += p.vy;
        if (p.y < 52) { p.y = 52; p.vy *= -1; }
        if (p.y > H - 52) { p.y = H - 52; p.vy *= -1; }
        if (p.side === 'L') {
          if (p.x < 38) { p.x = 38; p.vx *= -1; }
          if (p.x >= memX - 3) {
            if (pores.some(py => Math.abs(p.y - py) < 16) && Math.random() < xferRate) {
              p.side = 'R'; p.col = '#a78bfa';
            } else { p.x = memX - 4; p.vx *= -1; }
          }
        } else {
          if (p.x > W - 38) { p.x = W - 38; p.vx *= -1; }
          if (p.x <= memX + 3) {
            if (pores.some(py => Math.abs(p.y - py) < 16) && Math.random() < xferRate * 0.2) {
              p.side = 'L'; p.col = '#34d399';
            } else { p.x = memX + 4; p.vx *= -1; }
          }
        }
        if (Math.random() < 0.01) { p.vx += (Math.random() - 0.5) * 0.4; p.vy += (Math.random() - 0.5) * 0.4; p.vx = Math.max(-3, Math.min(3, p.vx)); p.vy = Math.max(-3, Math.min(3, p.vy)); }
      });

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      const L = particles.filter(p => p.side === 'L').length;
      const R = particles.filter(p => p.side === 'R').length;

      ctx.fillStyle = 'rgba(52,211,153,0.05)'; ctx.fillRect(20, 45, memX - 25, H - 90);
      ctx.fillStyle = 'rgba(167,139,250,0.05)'; ctx.fillRect(memX, 45, W - memX - 20, H - 90);

      // Membrane
      ctx.strokeStyle = '#4b5563'; ctx.lineWidth = 7;
      ctx.beginPath(); ctx.moveTo(memX, 45); ctx.lineTo(memX, H - 45); ctx.stroke();
      pores.forEach(py => {
        ctx.fillStyle = '#06080e'; ctx.fillRect(memX - 4, py - 14, 8, 28);
        ctx.strokeStyle = 'rgba(52,211,153,0.3)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(memX - 4, py - 14); ctx.lineTo(memX - 4, py + 14); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(memX + 4, py - 14); ctx.lineTo(memX + 4, py + 14); ctx.stroke();
      });

      particles.forEach(p => {
        ctx.fillStyle = p.col; ctx.shadowColor = p.col; ctx.shadowBlur = 5;
        ctx.beginPath(); ctx.arc(p.x, p.y, 5, 0, Math.PI*2); ctx.fill();
      });
      ctx.shadowBlur = 0;

      ctx.fillStyle = '#34d399'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText('Cell Interior', memX / 2, 32);
      ctx.fillStyle = '#a78bfa';
      ctx.fillText(`Sucrose ${conc.toFixed(2)} M`, memX + (W - memX) / 2, 32);

      const netFlux = L > R ? '→ Net outflow (shrinking)' : '← Net inflow (swelling)';
      ctx.fillStyle = '#9ca3af'; ctx.font = '10px JetBrains Mono';
      ctx.fillText(netFlux, W/2, H - 10);

      updateLive('cLiveL', L + ' H₂O');
      updateLive('cLiveR', R + ' H₂O');
      updateLive('cLiveFlux', L > R ? 'Outflow' : 'Inflow');
      ctx.textAlign = 'left';
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ PHOTOSYNTHESIS ───────────────────────────────────────
  function simPhotosynthesis(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const dist = parseFloat(params.distance || params.light_distance || 10);
    const rate = parseFloat(data.rate_bubbles_per_min || 20);
    const bubbleFreq = Math.max(0.02, rate / 120);
    let t = 0, bubbles = [];

    function step() {
      t += 0.016;
      if (Math.random() < bubbleFreq) {
        bubbles.push({ x: W/2 + (Math.random()-0.5)*60, y: H*0.6, vy: -(1 + Math.random()*1.5), life: 1, r: 3 + Math.random()*4 });
      }
      bubbles = bubbles.filter(b => b.y > 30 && b.life > 0);
      bubbles.forEach(b => { b.y += b.vy; b.x += (Math.random()-0.5)*0.5; b.r += 0.02; });

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

      // Water
      ctx.fillStyle = 'rgba(59,130,246,0.08)'; ctx.fillRect(W/2 - 100, 80, 200, H - 120);
      ctx.strokeStyle = '#3b82f6'; ctx.lineWidth = 1.5; ctx.strokeRect(W/2 - 100, 80, 200, H - 120);

      // Leaf/plant
      ctx.fillStyle = '#10b981';
      ctx.beginPath(); ctx.ellipse(W/2, H*0.65, 55, 28, -0.3, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = '#065f46'; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.strokeStyle = '#065f46'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(W/2, H*0.65 + 10); ctx.lineTo(W/2, H*0.65 - 10);
      ctx.moveTo(W/2 - 20, H*0.65 + 5); ctx.lineTo(W/2 + 20, H*0.65 - 5);
      ctx.stroke();

      // Bubbles (O₂)
      bubbles.forEach(b => {
        ctx.fillStyle = `rgba(0,212,255,0.4)`;
        ctx.strokeStyle = `rgba(0,212,255,0.7)`; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, Math.PI*2);
        ctx.fill(); ctx.stroke();
      });

      // Light source
      const lightX = 60, lightY = H / 2;
      ctx.fillStyle = `rgba(251,191,36,${0.5 + 0.1 * Math.sin(t*3)})`;
      ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 20;
      ctx.beginPath(); ctx.arc(lightX, lightY, 18, 0, Math.PI*2); ctx.fill();
      ctx.shadowBlur = 0;
      // Light rays
      for (let r2 = 0; r2 < 6; r2++) {
        const a = (r2 / 6) * Math.PI * 2 + t;
        ctx.strokeStyle = `rgba(251,191,36,0.25)`; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(lightX + Math.cos(a)*20, lightY + Math.sin(a)*20);
        ctx.lineTo(lightX + Math.cos(a)*50, lightY + Math.sin(a)*50); ctx.stroke();
      }

      // Distance indicator
      ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 1; ctx.setLineDash([4,4]);
      ctx.beginPath(); ctx.moveTo(lightX + 20, H*0.8); ctx.lineTo(W/2 - 100, H*0.8); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#9ca3af'; ctx.font = '10px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText(`d = ${dist} cm`, (lightX + W/2) / 2, H*0.8 - 6);

      updateLive('cLiveDist', dist + ' cm');
      updateLive('cLiveRate', rate.toFixed(1) + ' bub/min');
      updateLive('cLiveBubs', bubbles.length + ' visible');
      ctx.textAlign = 'left';
      _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ POPULATION GROWTH ────────────────────────────────────
  function simPopulationGrowth(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const popData = data.population_data || [];
    let idx = 0;

    if (popData.length < 2) { clearCanvas(); return; }
    const maxY2 = Math.max(...popData.map(d => d.N)) * 1.1;
    const maxX2 = Math.max(...popData.map(d => d.year));

    function step() {
      if (idx < popData.length) idx += Math.max(1, Math.floor(popData.length / 70));

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Population N', 48, 18); ctx.fillText('Year →', W - 60, H - 4);

      const shown = popData.slice(0, idx);
      if (shown.length > 1) {
        ctx.strokeStyle = '#8b5cf6'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.year, 0, maxX2, W);
          const py2 = mapY(d.N, 0, maxY2, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        // Fill area
        ctx.fillStyle = 'rgba(139,92,246,0.08)';
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.year, 0, maxX2, W);
          const py2 = mapY(d.N, 0, maxY2, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        const lastP = shown[shown.length - 1];
        ctx.lineTo(mapX(lastP.year, 0, maxX2, W), H - 30);
        ctx.lineTo(mapX(shown[0].year, 0, maxX2, W), H - 30);
        ctx.closePath(); ctx.fill();

        // Dot
        const last2 = shown[shown.length - 1];
        ctx.fillStyle = '#8b5cf6'; ctx.shadowColor = '#8b5cf6'; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(mapX(last2.year, 0, maxX2, W), mapY(last2.N, 0, maxY2, H), 6, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;

        updateLive('cLiveN', last2.N.toFixed(0));
        updateLive('cLiveYear', last2.year.toFixed(0));
      }

      if (idx < popData.length) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ ENZYME ACTIVITY (Michaelis-Menten) ────────────────────
  function simEnzymeActivity(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const seriesData = data.series_data || [];
    // Draw the MM curve with animated dot
    const Vmax = parseFloat(data.Vmax || 100);
    const Km = parseFloat(data.Km || 30);
    const maxS = 300;
    let sVal = 0;

    function step() {
      sVal = Math.min(maxS, sVal + 2);
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('v (μM/s)', 48, 18); ctx.fillText('[S] (μM) →', W - 90, H - 4);

      // Vmax line
      const vmY = mapY(Vmax, 0, Vmax * 1.1, H);
      ctx.strokeStyle = 'rgba(52,211,153,0.3)'; ctx.setLineDash([5,5]); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(45, vmY); ctx.lineTo(W - 10, vmY); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = 'rgba(52,211,153,0.7)'; ctx.fillText('Vmax=' + Vmax, W - 90, vmY - 4);

      // Vmax/2 line
      const vm2Y = mapY(Vmax/2, 0, Vmax * 1.1, H);
      ctx.strokeStyle = 'rgba(251,191,36,0.2)'; ctx.setLineDash([3,5]); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(45, vm2Y); ctx.lineTo(W - 10, vm2Y); ctx.stroke();
      ctx.setLineDash([]);

      // MM curve up to sVal
      ctx.strokeStyle = '#34d399'; ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let s = 0; s <= sVal; s += 2) {
        const v2 = Vmax * s / (Km + s);
        const px2 = mapX(s, 0, maxS, W), py2 = mapY(v2, 0, Vmax * 1.1, H);
        s === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      }
      ctx.stroke();

      // Full curve (ghost)
      ctx.strokeStyle = 'rgba(52,211,153,0.15)'; ctx.lineWidth = 1.5;
      ctx.beginPath();
      for (let s = sVal; s <= maxS; s += 2) {
        const v2 = Vmax * s / (Km + s);
        const px2 = mapX(s, 0, maxS, W), py2 = mapY(v2, 0, Vmax * 1.1, H);
        s === sVal ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      }
      ctx.stroke();

      // Km marker
      const kmX = mapX(Km, 0, maxS, W);
      ctx.strokeStyle = 'rgba(251,191,36,0.4)'; ctx.lineWidth = 1; ctx.setLineDash([4,4]);
      ctx.beginPath(); ctx.moveTo(kmX, vm2Y); ctx.lineTo(kmX, H - 30); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#fbbf24'; ctx.font = '9px JetBrains Mono'; ctx.textAlign = 'center';
      ctx.fillText('Km='+Km, kmX, H - 16);

      // Animated dot
      if (sVal < maxS) {
        const curV = Vmax * sVal / (Km + sVal);
        const dx2 = mapX(sVal, 0, maxS, W), dy2 = mapY(curV, 0, Vmax * 1.1, H);
        ctx.fillStyle = '#34d399'; ctx.shadowColor = '#34d399'; ctx.shadowBlur = 12;
        ctx.beginPath(); ctx.arc(dx2, dy2, 7, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;
        updateLive('cLiveRate', curV.toFixed(1) + ' μM/s');
        updateLive('cLiveS', sVal.toFixed(0) + ' μM');
      }
      ctx.textAlign = 'left';
      if (sVal < maxS) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ SORTING ALGORITHMS ───────────────────────────────────
  function simSorting(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const n = parseInt(params.array_size || 30);
    const alg = params.algorithm || 'bubble';
    let arr = Array.from({ length: n }, () => Math.floor(Math.random() * (H - 60)) + 10);
    let hl = {}, cmps = 0, swps = 0, sorting = true;

    function drawBars() {
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      const bw = Math.max(2, (W - 20) / n - 1);
      arr.forEach((v, i) => {
        const x = 10 + i * (bw + 1), h2 = (v / H) * H * 0.92;
        ctx.fillStyle = hl[i] === 'cmp' ? '#fbbf24' : hl[i] === 'swp' ? '#f87171' : hl[i] === 'done' ? '#34d399' : '#8b5cf6';
        ctx.shadowBlur = hl[i] ? 4 : 0; ctx.shadowColor = ctx.fillStyle;
        ctx.fillRect(x, H - h2, bw, h2);
      });
      ctx.shadowBlur = 0;
      ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.fillRect(W-160, 0, 160, 28);
      ctx.fillStyle = '#9ca3af'; ctx.font = '9px monospace';
      ctx.fillText(`Cmp:${cmps}  Swp:${swps}`, W - 155, 16);
      updateLive('cLiveCmps', cmps.toString());
      updateLive('cLiveSwps', swps.toString());
    }

    const sleep = ms => ms > 0 ? new Promise(r => setTimeout(r, ms)) : Promise.resolve();
    const delay = 12;

    async function bubble() {
      for (let i = 0; i < arr.length - 1; i++) {
        for (let j = 0; j < arr.length - i - 1; j++) {
          hl = { [j]: 'cmp', [j+1]: 'cmp' }; cmps++; drawBars();
          if (arr[j] > arr[j+1]) { [arr[j], arr[j+1]] = [arr[j+1], arr[j]]; swps++; hl = { [j]: 'swp', [j+1]: 'swp' }; drawBars(); }
          await sleep(delay); if (!sorting) return;
        }
        hl = { ...hl, [arr.length-1-i]: 'done' };
      }
      hl = {}; arr.forEach((_, i) => { hl[i] = 'done'; }); drawBars();
    }

    async function selection() {
      for (let i = 0; i < arr.length - 1; i++) {
        let minIdx = i;
        for (let j = i + 1; j < arr.length; j++) {
          hl = { [j]: 'cmp', [minIdx]: 'cmp' }; cmps++; drawBars();
          if (arr[j] < arr[minIdx]) minIdx = j;
          await sleep(delay); if (!sorting) return;
        }
        if (minIdx !== i) { [arr[i], arr[minIdx]] = [arr[minIdx], arr[i]]; swps++; hl = { [i]: 'swp', [minIdx]: 'swp' }; drawBars(); }
        hl = { ...hl, [i]: 'done' }; await sleep(delay);
      }
      hl = {}; arr.forEach((_, i) => { hl[i] = 'done'; }); drawBars();
    }

    async function insertion() {
      for (let i = 1; i < arr.length; i++) {
        let key = arr[i], j = i - 1;
        hl = { [i]: 'cmp' };
        while (j >= 0 && arr[j] > key) {
          cmps++; arr[j+1] = arr[j]; swps++; hl = { [j]: 'swp', [j+1]: 'swp' }; drawBars();
          await sleep(delay); if (!sorting) return; j--;
        }
        arr[j+1] = key; hl = { [j+1]: 'done' }; drawBars(); await sleep(delay);
      }
      hl = {}; arr.forEach((_, i) => { hl[i] = 'done'; }); drawBars();
    }

    _currentStop = () => { sorting = false; };
    const fn = alg === 'selection' ? selection : alg === 'insertion' ? insertion : bubble;
    fn().then(() => { sorting = false; updateLive('cLiveStatus', 'Done!'); });
    drawBars();
  }

  // ─ RC CIRCUIT ───────────────────────────────────────────
  function simRCCircuit(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const R = parseFloat(params.resistance || 10);
    const C = parseFloat(params.capacitance || 100) * 1e-6;
    const Vs = parseFloat(params.supply_voltage || 10);
    const tau = R * C * 1000; // ms
    let t = 0, vtData = [];

    function step() {
      t += 0.5; // ms per frame
      const Vc = Vs * (1 - Math.exp(-t / (tau)));
      const Ic = (Vs / R) * Math.exp(-t / (tau));
      vtData.push({ t, Vc, Ic: Ic * 1000 });
      if (vtData.length > 300) vtData.shift();

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('V/I', 48, 18); ctx.fillText('Time (ms) →', W - 100, H - 4);

      const maxT = Math.max(tau * 5, t);

      if (vtData.length > 1) {
        // Vc line
        ctx.strokeStyle = '#3b82f6'; ctx.lineWidth = 2;
        ctx.beginPath();
        vtData.forEach((d, i) => {
          const px2 = mapX(d.t, 0, maxT, W), py2 = mapY(d.Vc, 0, Vs * 1.1, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        // Ic line (mA)
        const maxI = (Vs / R) * 1000 * 1.1;
        ctx.strokeStyle = '#f59e0b'; ctx.lineWidth = 1.5; ctx.setLineDash([5,3]);
        ctx.beginPath();
        vtData.forEach((d, i) => {
          const px2 = mapX(d.t, 0, maxT, W), py2 = mapY(d.Ic, 0, maxI, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke(); ctx.setLineDash([]);

        // Tau marker
        const tauX = mapX(tau, 0, maxT, W);
        ctx.strokeStyle = 'rgba(52,211,153,0.4)'; ctx.lineWidth = 1; ctx.setLineDash([4,4]);
        ctx.beginPath(); ctx.moveTo(tauX, 12); ctx.lineTo(tauX, H-30); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = '#34d399'; ctx.font = '9px JetBrains Mono';
        ctx.fillText('τ', tauX + 3, 22);

        // Legend
        ctx.fillStyle = '#3b82f6'; ctx.fillRect(W-100, 18, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Vc', W-86, 22);
        ctx.fillStyle = '#f59e0b'; ctx.fillRect(W-100, 28, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Ic(mA)', W-86, 32);
      }

      updateLive('cLiveVc', Vc.toFixed(3) + ' V');
      updateLive('cLiveTau', tau.toFixed(1) + ' ms');
      updateLive('cLiveTime', t.toFixed(0) + ' ms');

      if (t < tau * 6) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ DIODE CHARACTERISTICS ────────────────────────────────
  function simDiode(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const ivCurve = data.iv_curve || [];
    let idx = 0;

    if (ivCurve.length < 2) { clearCanvas(); return; }
    const maxV = Math.max(...ivCurve.map(d => d.V));
    const minV = Math.min(...ivCurve.map(d => d.V));
    const maxI = Math.max(...ivCurve.map(d => d.I_mA)) * 1.05;
    const minI = Math.min(...ivCurve.map(d => d.I_mA)) * 1.05;

    function step() {
      idx += Math.max(1, Math.floor(ivCurve.length / 60));
      if (idx > ivCurve.length) idx = ivCurve.length;

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('I (mA)', 48, 18); ctx.fillText('Voltage (V) →', W - 100, H - 4);

      // Zero lines
      const zeroY = mapY(0, minI, maxI, H), zeroX = mapX(0, minV, maxV, W);
      ctx.strokeStyle = 'rgba(255,255,255,0.1)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(45, zeroY); ctx.lineTo(W-10, zeroY); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(zeroX, 12); ctx.lineTo(zeroX, H-30); ctx.stroke();

      const shown = ivCurve.slice(0, idx);
      if (shown.length > 1) {
        ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.V, minV, maxV, W), py2 = mapY(d.I_mA, minI, maxI, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        const last = shown[shown.length - 1];
        ctx.fillStyle = '#ef4444'; ctx.shadowColor = '#ef4444'; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(mapX(last.V, minV, maxV, W), mapY(last.I_mA, minI, maxI, H), 6, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;
        updateLive('cLiveV', last.V.toFixed(2) + ' V');
        updateLive('cLiveI', last.I_mA.toFixed(2) + ' mA');
      }

      if (idx < ivCurve.length) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ OP-AMP INVERTING ─────────────────────────────────────
  function simOpAmp(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const sweepData = data.sweep_data || [];
    let t = 0;

    if (sweepData.length < 2) { clearCanvas(); return; }
    const maxVin = Math.max(...sweepData.map(d => Math.abs(d.Vin)));
    const maxVout = Math.max(...sweepData.map(d => Math.abs(d.Vout_actual))) * 1.1;
    const gain = parseFloat(data.gain || 1);

    function step() {
      t += 0.016;
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Vout (V)', 48, 18); ctx.fillText('Vin (V) →', W - 80, H - 4);

      // Zero lines
      const zeroY = mapY(0, -maxVout, maxVout, H), zeroX = mapX(0, -maxVin, maxVin, W);
      ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(45, zeroY); ctx.lineTo(W-10, zeroY); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(zeroX, 12); ctx.lineTo(zeroX, H-30); ctx.stroke();

      // Ideal line (dashed)
      ctx.strokeStyle = 'rgba(139,92,246,0.4)'; ctx.lineWidth = 1.5; ctx.setLineDash([5,5]);
      ctx.beginPath();
      sweepData.forEach((d, i) => {
        const px2 = mapX(d.Vin, -maxVin, maxVin, W), py2 = mapY(d.Vout_ideal, -maxVout, maxVout, H);
        i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      });
      ctx.stroke(); ctx.setLineDash([]);

      // Actual line
      ctx.strokeStyle = '#00d4aa'; ctx.lineWidth = 2.5;
      ctx.beginPath();
      sweepData.forEach((d, i) => {
        const px2 = mapX(d.Vin, -maxVin, maxVin, W), py2 = mapY(d.Vout_actual, -maxVout, maxVout, H);
        i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      });
      ctx.stroke();

      // Legend
      ctx.fillStyle = '#8b5cf6'; ctx.fillRect(W-120, 18, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.font = '9px JetBrains Mono'; ctx.fillText('Ideal', W-106, 22);
      ctx.fillStyle = '#00d4aa'; ctx.fillRect(W-120, 28, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Actual (clipped)', W-106, 32);

      updateLive('cLiveGain', gain.toFixed(1));
      _animId = null; // static — no animation needed
    }
    step(); // draw once
  }

  // ─ RECTIFIER ────────────────────────────────────────────
  function simRectifier(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const waveform = data.waveform || [];
    let t = 0;

    if (waveform.length < 2) { clearCanvas(); return; }
    const maxV2 = Math.max(...waveform.map(d => Math.abs(d.Vin))) * 1.1;

    function step() {
      t += 0.016;
      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('V (V)', 48, 18); ctx.fillText('Time (ms) →', W - 100, H - 4);

      const maxT2 = Math.max(...waveform.map(d => d.t_ms));
      const zeroY2 = mapY(0, -maxV2, maxV2, H);
      ctx.strokeStyle = 'rgba(255,255,255,0.07)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(45, zeroY2); ctx.lineTo(W-10, zeroY2); ctx.stroke();

      // AC input
      ctx.strokeStyle = 'rgba(124,133,158,0.6)'; ctx.lineWidth = 1.5; ctx.setLineDash([5,5]);
      ctx.beginPath();
      waveform.forEach((d, i) => {
        const px2 = mapX(d.t_ms, 0, maxT2, W), py2 = mapY(d.Vin, -maxV2, maxV2, H);
        i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      });
      ctx.stroke(); ctx.setLineDash([]);

      // Rectified output
      ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 2.5;
      ctx.beginPath();
      waveform.forEach((d, i) => {
        const px2 = mapX(d.t_ms, 0, maxT2, W), py2 = mapY(d.Vout, -maxV2, maxV2, H);
        i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
      });
      ctx.stroke();

      // Legend
      ctx.fillStyle = '#7c859e'; ctx.fillRect(W-120, 18, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.font = '9px JetBrains Mono'; ctx.fillText('AC Input', W-106, 22);
      ctx.fillStyle = '#ef4444'; ctx.fillRect(W-120, 28, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Rectified', W-106, 32);

      updateLive('cLiveVdc', (data.Vdc_V || 0).toFixed(3) + ' V');
      updateLive('cLiveRipple', (data.ripple_frequency_Hz || 0).toFixed(0) + ' Hz');
      _animId = null; // static
    }
    step();
  }

  // ─ MOLAR MASS ───────────────────────────────────────────
  function simMolarMass(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const pvData = data.pv_data || [];
    let idx = 0;

    if (pvData.length < 2) { clearCanvas(); return; }
    const maxMass = Math.max(...pvData.map(d => d.mass_g));
    const maxVol = Math.max(...pvData.map(d => d.V_dm3)) * 1.1;

    function step() {
      idx += Math.max(1, Math.floor(pvData.length / 60));
      if (idx > pvData.length) idx = pvData.length;

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Volume (dm³)', 48, 18); ctx.fillText('Mass (g) →', W-80, H-4);

      const shown = pvData.slice(0, idx);
      if (shown.length > 1) {
        ctx.strokeStyle = '#3b82f6'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.mass_g, 0, maxMass, W), py2 = mapY(d.V_dm3, 0, maxVol, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        const last = shown[shown.length-1];
        ctx.fillStyle = '#3b82f6'; ctx.shadowColor = '#3b82f6'; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(mapX(last.mass_g, 0, maxMass, W), mapY(last.V_dm3, 0, maxVol, H), 6, 0, Math.PI*2); ctx.fill();
        ctx.shadowBlur = 0;

        updateLive('cLiveMass', last.mass_g.toFixed(2) + ' g');
        updateLive('cLiveVol', last.V_dm3.toFixed(4) + ' dm³');
      }
      if (idx < pvData.length) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ GENETICS ─────────────────────────────────────────────
  function simGenetics(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const dom = parseFloat(data.dominant_ratio || 75);
    const rec = parseFloat(data.recessive_ratio || 25);
    let t = 0, squares = [];

    // Build punnett-style animation
    const colors = { dominant: '#8b5cf6', recessive: '#f59e0b' };
    const total = Math.round(dom + rec);
    squares = Array.from({ length: Math.min(total, 16) }, (_, i) => ({
      x: (i % 4) * (W/4 - 10) + 10,
      y: Math.floor(i / 4) * 70 + 60,
      type: i < Math.round(dom / (dom + rec) * 16) ? 'dominant' : 'recessive',
      scale: 0
    }));

    function step() {
      t += 0.02;
      squares.forEach((s, i) => { s.scale = Math.min(1, s.scale + 0.05 - i * 0.002); });

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

      ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 13px Instrument Sans'; ctx.textAlign = 'center';
      ctx.fillText('Punnett Square Offspring', W/2, 30);

      squares.forEach(s => {
        const sz = 55 * Math.max(0, s.scale);
        const cx2 = s.x + 35, cy2 = s.y + 25;
        ctx.fillStyle = s.type === 'dominant' ? 'rgba(139,92,246,0.3)' : 'rgba(245,158,11,0.3)';
        ctx.strokeStyle = s.type === 'dominant' ? '#8b5cf6' : '#f59e0b';
        ctx.lineWidth = 2;
        ctx.fillRect(cx2 - sz/2, cy2 - sz/2, sz, sz);
        ctx.strokeRect(cx2 - sz/2, cy2 - sz/2, sz, sz);
        if (s.scale > 0.7) {
          ctx.fillStyle = s.type === 'dominant' ? '#8b5cf6' : '#f59e0b';
          ctx.font = 'bold 14px JetBrains Mono';
          ctx.fillText(s.type === 'dominant' ? 'T' : 'tt', cx2, cy2 + 5);
        }
      });

      // Ratio bar
      const barY = H - 55, barW = W - 80;
      ctx.fillStyle = '#8b5cf6'; ctx.fillRect(40, barY, barW * (dom/100), 22);
      ctx.fillStyle = '#f59e0b'; ctx.fillRect(40 + barW * (dom/100), barY, barW * (rec/100), 22);
      ctx.strokeStyle = '#374151'; ctx.lineWidth = 1; ctx.strokeRect(40, barY, barW, 22);
      ctx.fillStyle = '#fff'; ctx.font = '10px JetBrains Mono';
      ctx.fillText(`Dominant: ${dom.toFixed(0)}%`, 44, barY + 15);
      ctx.fillText(`Recessive: ${rec.toFixed(0)}%`, 40 + barW * (dom/100) + 4, barY + 15);

      updateLive('cLiveDom', dom.toFixed(1) + '%');
      updateLive('cLiveRec', rec.toFixed(1) + '%');
      ctx.textAlign = 'left';

      if (squares.some(s => s.scale < 1)) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ BINARY SEARCH ────────────────────────────────────────
  function simBinarySearch(data, params) {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const compData = data.comparison_data || [];
    let idx = 0;

    if (compData.length < 2) { clearCanvas(); return; }
    const maxN = Math.max(...compData.map(d => d.n));
    const maxC = Math.max(...compData.map(d => d.linear_avg)) * 1.1;

    function step() {
      idx += Math.max(1, Math.floor(compData.length / 60));
      if (idx > compData.length) idx = compData.length;

      ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);
      drawGrid(ctx, W, H);
      drawAxes(ctx, W, H);

      ctx.fillStyle = '#4b5563'; ctx.font = '9px JetBrains Mono';
      ctx.fillText('Comparisons', 48, 18); ctx.fillText('n (Array size) →', W-130, H-4);

      const shown = compData.slice(0, idx);
      if (shown.length > 1) {
        // Linear
        ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 2; ctx.setLineDash([5,5]);
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.n, 0, maxN, W), py2 = mapY(d.linear_avg, 0, maxC, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke(); ctx.setLineDash([]);

        // Binary
        ctx.strokeStyle = '#00d4aa'; ctx.lineWidth = 2.5;
        ctx.beginPath();
        shown.forEach((d, i) => {
          const px2 = mapX(d.n, 0, maxN, W), py2 = mapY(d.binary_max, 0, maxC, H);
          i === 0 ? ctx.moveTo(px2, py2) : ctx.lineTo(px2, py2);
        });
        ctx.stroke();

        ctx.fillStyle = '#ef4444'; ctx.fillRect(W-120, 18, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Linear O(n)', W-106, 22);
        ctx.fillStyle = '#00d4aa'; ctx.fillRect(W-120, 28, 10, 3); ctx.fillStyle = '#9ca3af'; ctx.fillText('Binary O(log n)', W-106, 32);
      }
      if (idx < compData.length) _animId = requestAnimationFrame(step);
    }
    _animId = requestAnimationFrame(step);
  }

  // ─ LOGIC GATES / NETWORK / CPU — generic graph ──────────
  function simGenericMeasurements(data, params, color='#00d4aa') {
    const ctx = getCtx(); if (!ctx) return;
    const W = ctx.canvas.width, H = ctx.canvas.height;
    ctx.fillStyle = '#06080e'; ctx.fillRect(0,0,W,H);

    ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 13px Instrument Sans'; ctx.textAlign = 'center';
    ctx.fillText('Simulation Results', W/2, 35);

    const measurements = data.measurements || {};
    const keys = Object.keys(measurements);
    const itemH = Math.min(55, (H - 80) / Math.max(keys.length, 1));
    keys.forEach((k, i) => {
      const v = measurements[k];
      const y2 = 65 + i * itemH;
      const label = k.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
      const val = typeof v === 'number' ? (Math.abs(v) > 1e4 || (Math.abs(v) < 0.001 && v !== 0) ? v.toExponential(3) : parseFloat(v.toPrecision(5)).toString()) : String(v);

      ctx.fillStyle = '#1f2937'; ctx.fillRect(30, y2, W - 60, itemH - 4);
      ctx.strokeStyle = color + '40'; ctx.lineWidth = 1; ctx.strokeRect(30, y2, W - 60, itemH - 4);

      // Bar fill
      const numV = parseFloat(val);
      if (!isNaN(numV)) {
        const maxV2 = Math.max(...keys.map(k2 => Math.abs(measurements[k2] || 0))) || 1;
        ctx.fillStyle = color + '1a';
        ctx.fillRect(30, y2, (Math.abs(numV) / maxV2) * (W - 60), itemH - 4);
      }

      ctx.fillStyle = '#9ca3af'; ctx.font = '11px Instrument Sans'; ctx.textAlign = 'left';
      ctx.fillText(label, 44, y2 + itemH * 0.62);
      ctx.fillStyle = color; ctx.font = 'bold 12px JetBrains Mono'; ctx.textAlign = 'right';
      ctx.fillText(val, W - 44, y2 + itemH * 0.62);
    });
    ctx.textAlign = 'left';
  }

  // ── DISPATCH TABLE ────────────────────────────────────────
  const SIMS = {
    projectile_motion: simProjectile,
    simple_pendulum: simPendulum,
    ohms_law: simOhmsLaw,
    snells_law: simSnellsLaw,
    photoelectric_effect: simPhotoelectric,
    acid_base_titration: simTitration,
    electrolysis: simElectrolysis,
    enthalpy_neutralisation: simEnthalpy,
    rate_of_reaction: simRateOfReaction,
    molar_mass: simMolarMass,
    osmosis: simOsmosis,
    photosynthesis: simPhotosynthesis,
    population_growth: simPopulationGrowth,
    genetics: simGenetics,
    enzyme_activity: simEnzymeActivity,
    sorting_algorithms: simSorting,
    binary_search: simBinarySearch,
    rc_circuit: simRCCircuit,
    diode_characteristics: simDiode,
    opamp_inverting: simOpAmp,
    rectifier: simRectifier,
  };

  // ── PUBLIC API ────────────────────────────────────────────
  function init(discipline, experimentType) {
    _discipline = discipline;
    _expType = experimentType;
    stopAnim();
    idlePlaceholder(experimentType.replace(/_/g, ' '));
  }

  function onResult(data, params) {
    stopAnim();
    const fn = SIMS[_expType];
    if (fn) {
      fn(data, params || {});
    } else {
      // Fallback: display measurements as animated bars
      simGenericMeasurements(data, params || {});
    }
  }

  function reset() {
    stopAnim();
    clearCanvas();
    idlePlaceholder(_expType ? _expType.replace(/_/g, ' ') : '');
  }

  return { init, onResult, reset };

})();

window.LabCanvasSim = LabCanvasSim;
