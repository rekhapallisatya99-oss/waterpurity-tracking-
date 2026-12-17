/* -------------------------------------------------------------
   Water Purity Tracker - Frontend Dynamic Rule Engine Controller
   (rule_engine.js)
   Listens to live parameter input changes and updates UI dynamically.
   ------------------------------------------------------------- */

document.addEventListener('DOMContentLoaded', () => {
  const phInput = document.getElementById('inputPh');
  const tdsInput = document.getElementById('inputTds');
  const turbidityInput = document.getElementById('inputTurbidity');
  const tempInput = document.getElementById('inputTemp');

  if (phInput && tdsInput && turbidityInput && tempInput) {
    const inputs = [phInput, tdsInput, turbidityInput, tempInput];
    inputs.forEach(input => {
      input.addEventListener('input', debounce(triggerLiveAnalysis, 150));
      input.addEventListener('change', triggerLiveAnalysis);
    });

    // Run initial dynamic preview
    triggerLiveAnalysis();
  }
});

async function triggerLiveAnalysis() {
  const ph = parseFloat(document.getElementById('inputPh')?.value) || 7.0;
  const tds = parseFloat(document.getElementById('inputTds')?.value) || 300;
  const turbidity = parseFloat(document.getElementById('inputTurbidity')?.value) || 1.0;
  const temp = parseFloat(document.getElementById('inputTemp')?.value) || 25.0;

  try {
    const res = await fetch(`/api/analyze?_t=${Date.now()}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-cache' },
      body: JSON.stringify({ ph, tds, turbidity, temperature: temp })
    });

    const data = await res.json();
    updateLivePreviewUI(data);
  } catch (err) {
    console.error("Live dynamic analysis preview error:", err);
  }
}

function updateLivePreviewUI(data) {
  const scoreEl = document.getElementById('liveScoreNumber');
  const statusEl = document.getElementById('liveStatusBadge');
  const riskChip = document.getElementById('liveRiskChip');
  const recEl = document.getElementById('liveRecommendationText');
  const chemExplanationEl = document.getElementById('liveChemicalExplanation');
  const circleBar = document.getElementById('liveScoreCircleBar');

  if (scoreEl) scoreEl.innerText = data.score;

  if (statusEl) {
    statusEl.innerText = data.status;
    if (data.status === 'SAFE') {
      statusEl.className = 'status-badge safe';
    } else if (data.status === 'WARNING') {
      statusEl.className = 'status-badge warning';
    } else {
      statusEl.className = 'status-badge unsafe';
    }
  }

  if (riskChip) {
    riskChip.innerText = `${data.risk_level} Risk`;
    const riskMap = {
      'Excellent': 'low',
      'Good': 'low',
      'Moderate': 'medium',
      'Poor': 'high',
      'Critical': 'high'
    };
    riskChip.className = `priority-chip ${riskMap[data.risk_level] || 'medium'}`;
  }

  if (recEl && data.ai_diagnosis) {
    recEl.innerText = data.ai_diagnosis.summary;
  }

  if (chemExplanationEl && data.ai_diagnosis) {
    chemExplanationEl.innerText = data.ai_diagnosis.chemical_explanation;
  }

  if (circleBar) {
    // 440 is stroke-dasharray max circle length
    const offset = 440 - (440 * data.score) / 100;
    circleBar.style.strokeDashoffset = offset;

    let colorClass = 'safe';
    if (data.status === 'WARNING') colorClass = 'warning';
    if (data.status === 'UNSAFE') colorClass = 'unsafe';
    circleBar.setAttribute('class', `circular-score-bar ${colorClass}`);
  }
}

function debounce(func, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => func.apply(this, args), delay);
  };
}
