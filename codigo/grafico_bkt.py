# Gráfico de BKT sin evidencia: curva de aprendizaje esperada

import sys
from pathlib import Path

HTML_CONTENT = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title> Gráfico de BKT </title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    background: #f7f7f5; color: #1a1a1a; margin: 0; padding: 2rem 1rem;
    display: flex; justify-content: center;
  }
  .card {
    background: #ffffff; border-radius: 16px; border: 1px solid #e4e3de;
    padding: 1.75rem 2rem 2rem; max-width: 680px; width: 100%;
  }
  h1 { font-size: 19px; font-weight: 600; margin: 0 0 0.25rem; }
  .formula { font-size: 13.5px; color: #56554f; margin: 0 0 0.35rem; line-height: 1.5; }
  .controls {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 18px; margin: 1.25rem 0 1.25rem;
  }
  .control label { font-size: 13px; color: #56554f; display: flex; justify-content: space-between; margin-bottom: 4px; }
  .control .val { font-weight: 600; color: #1a1a1a; }
  input[type="range"] { width: 100%; accent-color: #2a78d6; }
  .result { display: flex; flex-wrap: wrap; gap: 8px 28px; margin-bottom: 1rem; }
  .result .item span:first-child { display: block; font-size: 12.5px; color: #56554f; }
  .result .item span:last-child { font-size: 22px; font-weight: 600; color: #2a78d6; }
  .warn {
    display: none; margin-bottom: 1rem; padding: 9px 12px; border-radius: 10px;
    background: #fff4e0; border: 1px solid #f0d49b; color: #7a5200; font-size: 13px;
  }
  .chart-wrap { position: relative; width: 100%; height: 340px; }
  .legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 0.9rem; font-size: 12.5px; color: #56554f; }
  .legend i { display: inline-block; width: 18px; height: 0; border-top: 3px solid; vertical-align: middle; margin-right: 6px; }
  .footer-note { margin-top: 1rem; font-size: 12px; color: #8a8880; line-height: 1.5; }
</style>
</head>
<body>
  <div class="card">
    <h1> Gráfico de BKT </h1>
    <p class="formula">P(L<sub>t+1</sub>) = P(L<sub>t</sub>) + (1 − P(L<sub>t</sub>))·T &nbsp;&nbsp;⟺&nbsp;&nbsp; P(L<sub>t</sub>) = 1 − (1 − L0)(1 − T)<sup>t</sup></p>
    <p class="formula">P(acierto<sub>t</sub>) = P(L<sub>t</sub>)(1−S) + (1−P(L<sub>t</sub>))G</p>

    <div class="controls">
      <div class="control">
        <label>L0 (ya sabía) <span class="val" id="l0-out">0.30</span></label>
        <input type="range" id="l0" min="0" max="0.99" step="0.01" value="0.3" />
      </div>
      <div class="control">
        <label>T (aprender) <span class="val" id="t-out">0.10</span></label>
        <input type="range" id="t" min="0" max="0.5" step="0.01" value="0.1" />
      </div>
      <div class="control">
        <label>G (adivinar) <span class="val" id="g-out">0.25</span></label>
        <input type="range" id="g" min="0" max="0.6" step="0.01" value="0.25" />
      </div>
      <div class="control">
        <label>S (descuido) <span class="val" id="s-out">0.10</span></label>
        <input type="range" id="s" min="0" max="0.6" step="0.01" value="0.1" />
      </div>
    </div>

    <div class="warn" id="warn">G + S ≥ 1: un alumno que sabe no acierta más seguido que uno que no sabe.</div>

    <div class="result">
      <div class="item"><span>Intentos para llegar a 0,95</span><span id="tstar">—</span></div>
      <div class="item"><span>P(sabe) tras 5 intentos</span><span id="p5">—</span></div>
      <div class="item"><span>P(sabe) tras 10 intentos</span><span id="p10">—</span></div>
    </div>

    <div class="chart-wrap">
      <canvas id="chart" role="img" aria-label="Curva de aprendizaje esperada de BKT sin observar respuestas"></canvas>
    </div>
    <div class="legend">
      <span><i style="border-color:#2a78d6"></i>P(sabe)</span>
      <span><i style="border-color:#e08a1e"></i>P(acierto) esperada</span>
      <span><i style="border-color:#1b9a4b;border-top-style:dotted"></i>umbral (0,95)</span>
    </div>
    <p class="footer-note">Las dos fórmulas de arriba son la misma cuenta: la primera aplica la transición un intento por vez (es la que usa el notebook, porque entre un intento y otro hay una respuesta que actualiza la creencia), y la segunda la resume en una sola expresión. Esa forma resumida solo vale cuando no hay respuestas de por medio, como en este gráfico. Es lo que el modelo "espera" de un alumno que practica sin que se miren sus respuestas: la creencia sube solo porque cada intento es una oportunidad de aprender (T). La curva de P(acierto) siempre queda entre G y 1 − S: arranca más cerca de G cuanto menor sea L0 (al principio acierta sobre todo adivinando) y tiende a 1 − S a medida que el alumno aprende (acierta sobre todo sabiendo). Es la misma línea gris del gráfico de trayectoria.</p>
  </div>

<script>
(function () {
  const UMBRAL = 0.95, N = 30;
  const el = id => document.getElementById(id);
  const sl = { l0: el('l0'), t: el('t'), g: el('g'), s: el('s') };

  const chart = new Chart(el('chart'), {
    type: 'line',
    data: { datasets: [
      { label: 'P(sabe)', data: [], borderColor: '#2a78d6', backgroundColor: 'rgba(42,120,214,0.08)', fill: true,
        borderWidth: 2.5, pointRadius: 0, parsing: false, tension: 0.1 },
      { label: 'P(acierto)', data: [], borderColor: '#e08a1e', borderWidth: 2.2, pointRadius: 0, parsing: false, tension: 0.1 },
      { label: 'umbral', data: [{x:0,y:UMBRAL},{x:N,y:UMBRAL}], borderColor: '#1b9a4b', borderWidth: 1.5,
        borderDash: [2,3], pointRadius: 0, parsing: false },
      { type: 'scatter', label: 'cruce', data: [], backgroundColor: '#1b9a4b', borderColor: '#fff', borderWidth: 1.5,
        pointRadius: 6, parsing: false }
    ]},
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'nearest' },
      plugins: { legend: { display: false },
        tooltip: { callbacks: { title: i => 'intento ' + i[0].parsed.x,
                                label: c => c.dataset.label + ': ' + c.parsed.y.toFixed(3) } } },
      scales: {
        x: { type: 'linear', min: 0, max: N, title: { display: true, text: 'intento' }, ticks: { stepSize: 5 }, grid: { display: false } },
        y: { min: 0, max: 1, title: { display: true, text: 'probabilidad' }, grid: { color: 'rgba(0,0,0,0.06)' } }
      }
    }
  });

  const pL = (t, L0, T) => 1 - (1 - L0) * Math.pow(1 - T, t);

  function update() {
    const L0 = parseFloat(sl.l0.value), T = parseFloat(sl.t.value);
    const G = parseFloat(sl.g.value), S = parseFloat(sl.s.value);
    el('l0-out').textContent = L0.toFixed(2); el('t-out').textContent = T.toFixed(2);
    el('g-out').textContent = G.toFixed(2);  el('s-out').textContent = S.toFixed(2);
    el('warn').style.display = (G + S >= 1) ? 'block' : 'none';

    const sabe = [], ac = [];
    for (let t = 0; t <= N; t++) {
      const p = pL(t, L0, T);
      sabe.push({ x: t, y: p });
      ac.push({ x: t, y: p * (1 - S) + (1 - p) * G });
    }
    chart.data.datasets[0].data = sabe;
    chart.data.datasets[1].data = ac;

    let tstar = null;
    if (L0 >= UMBRAL) tstar = 0;
    else if (T > 0) tstar = Math.ceil(Math.log((1 - UMBRAL) / (1 - L0)) / Math.log(1 - T));
    el('tstar').textContent = tstar === null ? 'nunca (T = 0)' : tstar;
    chart.data.datasets[3].data = (tstar !== null && tstar <= N) ? [{ x: tstar, y: pL(tstar, L0, T) }] : [];

    el('p5').textContent = pL(5, L0, T).toFixed(3);
    el('p10').textContent = pL(10, L0, T).toFixed(3);
    chart.update('none');
  }
  Object.values(sl).forEach(s => s.addEventListener('input', update));
  update();
})();
</script>
</body>
</html>
'''


def generar(nombre_salida: str = "modelo_bkt_aprendizaje.html") -> Path:
    """Escribe el HTML interactivo en disco y devuelve la ruta creada."""
    ruta = Path(nombre_salida)
    ruta.write_text(HTML_CONTENT, encoding="utf-8")
    return ruta


if __name__ == "__main__":
    salida = sys.argv[1] if len(sys.argv) > 1 else "grafico_bkt_aprendizaje.html"
    ruta = generar(salida)
    print(f"html {ruta.resolve()}")
