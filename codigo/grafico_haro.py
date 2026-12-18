# Gráfico de la probabilidad de acierto
 
import sys
from pathlib import Path
 
HTML_CONTENT = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title> Gráfico de probabilidad de acierto </title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    background: #f7f7f5;
    color: #1a1a1a;
    margin: 0;
    padding: 2rem 1rem;
    display: flex;
    justify-content: center;
  }
  .card {
    background: #ffffff;
    border-radius: 16px;
    border: 1px solid #e4e3de;
    padding: 1.75rem 2rem 2rem;
    max-width: 640px;
    width: 100%;
  }
  h1 {
    font-size: 19px;
    font-weight: 600;
    margin: 0 0 0.25rem;
  }
  .formula {
    font-size: 14px;
    color: #56554f;
    margin: 0 0 1.5rem;
  }
  .controls {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 18px;
    margin-bottom: 1.5rem;
  }
  .control label {
    font-size: 13px;
    color: #56554f;
    display: flex;
    justify-content: space-between;
    margin-bottom: 4px;
  }
  .control .val {
    font-weight: 600;
    color: #1a1a1a;
  }
  input[type="range"] {
    width: 100%;
    accent-color: #2a78d6;
  }
  .result {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 1.25rem;
  }
  .result span:first-child {
    font-size: 14px;
    color: #56554f;
  }
  .result span:last-child {
    font-size: 24px;
    font-weight: 600;
    color: #2a78d6;
  }
  .chart-wrap {
    position: relative;
    width: 100%;
    height: 320px;
  }
  .footer-note {
    margin-top: 1.25rem;
    font-size: 12px;
    color: #8a8880;
  }
  .theta-toggle {
    display: flex;
    gap: 6px;
  }
  .theta-btn {
    flex: 1;
    font-family: inherit;
    font-size: 13px;
    padding: 7px 4px;
    border-radius: 8px;
    border: 1px solid #e4e3de;
    background: #f7f7f5;
    color: #56554f;
    cursor: pointer;
  }
  .theta-btn.active {
    background: #2a78d6;
    border-color: #2a78d6;
    color: #ffffff;
    font-weight: 600;
  }
</style>
</head>
<body>
  <div class="card">
    <h1> Gráfico de probabilidad de acierto </h1>
    <p class="formula">P(Acierto | θ) = c + (1 − c) · 1 / (1 + e^(−a(θ − b)))</p>
 
    <div class="controls">
      <div class="control">
        <label>a (discriminación) <span class="val" id="a-out">1.20</span></label>
        <input type="range" id="a" min="0.1" max="3" step="0.05" value="1.2" />
      </div>
      <div class="control">
        <label>b (dificultad) <span class="val" id="b-out">0.00</span></label>
        <input type="range" id="b" min="-1" max="1" step="0.05" value="0" />
      </div>
      <div class="control">
        <label>c (adivinación) <span class="val" id="c-out">0.20</span></label>
        <input type="range" id="c" min="0" max="0.5" step="0.01" value="0.2" />
      </div>
      <div class="control">
        <label>θ (nivel del alumno)</label>
        <div class="theta-toggle" id="theta-toggle">
          <button type="button" class="theta-btn" data-theta="-1">Básico</button>
          <button type="button" class="theta-btn" data-theta="0">Medio</button>
          <button type="button" class="theta-btn" data-theta="1">Avanzado</button>
        </div>
      </div>
    </div>
 
    <div class="result">
      <span>P(Acierto | θ) =</span>
      <span id="p-result">0.60</span>
    </div>
 
    <div class="chart-wrap">
      <canvas id="chart" role="img" aria-label="Curva característica del ítem: probabilidad de acierto en función de theta"></canvas>
    </div>
 
<script>
(function () {
  const aEl = document.getElementById('a');
  const bEl = document.getElementById('b');
  const cEl = document.getElementById('c');
  const thetaBtns = Array.from(document.querySelectorAll('.theta-btn'));
  let thetaActual = 0;
 
  function P(theta, a, b, c) {
    return c + (1 - c) * (1 / (1 + Math.exp(-a * (theta - b))));
  }
 
  const xs = [];
  for (let t = -2; t <= 2.0001; t += 0.04) xs.push(Math.round(t * 1000) / 1000);
 
  const ctx = document.getElementById('chart');
  const chart = new Chart(ctx, {
    type: 'line',
    data: {
      datasets: [
        {
          label: 'P(Acierto)',
          data: [],
          borderColor: '#2a78d6',
          backgroundColor: 'rgba(42,120,214,0.08)',
          fill: true,
          pointRadius: 0,
          borderWidth: 2,
          tension: 0.15,
          parsing: false
        },
        {
          type: 'scatter',
          label: 'θ actual',
          data: [],
          borderColor: '#e34948',
          backgroundColor: '#e34948',
          pointRadius: 6,
          pointHoverRadius: 6,
          showLine: false,
          parsing: false
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'nearest' },
      plugins: { legend: { display: false } },
      scales: {
        x: {
          type: 'linear',
          min: -2, max: 2,
          title: { display: true, text: 'θ (habilidad)' },
          ticks: { maxTicksLimit: 9 },
          grid: { display: false }
        },
        y: {
          min: 0, max: 1,
          title: { display: true, text: 'P(Acierto)' },
          grid: { color: 'rgba(0,0,0,0.06)' }
        }
      }
    }
  });
 
  function update() {
    const a = parseFloat(aEl.value);
    const b = parseFloat(bEl.value);
    const c = parseFloat(cEl.value);
    const theta = thetaActual;
 
    document.getElementById('a-out').textContent = a.toFixed(2);
    document.getElementById('b-out').textContent = b.toFixed(2);
    document.getElementById('c-out').textContent = c.toFixed(2);
 
    chart.data.datasets[0].data = xs.map(x => ({ x: x, y: P(x, a, b, c) }));
    chart.data.datasets[1].data = [{ x: theta, y: P(theta, a, b, c) }];
 
    document.getElementById('p-result').textContent = P(theta, a, b, c).toFixed(2);
 
    chart.update('none');
  }
 
  thetaBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      thetaActual = parseFloat(btn.dataset.theta);
      thetaBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      update();
    });
  });
  thetaBtns[1].classList.add('active'); // Medio (θ=0) por defecto
 
  [aEl, bEl, cEl].forEach(el => el.addEventListener('input', update));
  update();
})();
</script>
</body>
</html>
'''
 
 
def generar(nombre_salida: str = "modelo_3pl_irt.html") -> Path:
    """Escribe el HTML interactivo en disco y devuelve la ruta creada."""
    ruta = Path(nombre_salida)
    ruta.write_text(HTML_CONTENT, encoding="utf-8")
    return ruta
 
 
if __name__ == "__main__":
    salida = sys.argv[1] if len(sys.argv) > 1 else "grafico_probabilidad_acierto.html"
    ruta = generar(salida)
    print(f"html {ruta.resolve()}")