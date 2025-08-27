const $ = (sel) => document.querySelector(sel);
const byId = (id) => document.getElementById(id);

const API_URL = 'http://127.0.0.1:8000';

// UI
const startBtn = byId('start');
const categorySelect = byId('category');
const setupSection = byId('setup');
const roundSection = byId('round');
const promptEl = byId('prompt');
const guessInput = byId('guess');
const optionsList = byId('song-options');
const submitBtn = byId('submit');
const feedbackEl = byId('feedback');
const newRoundBtn = byId('new-round');

let currentTargetId = null;

async function fetchJSON(url, opts) {
  const res = await fetch(url, opts);
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch {}
  if (!res.ok) {
    const detail = data && (data.detail?.message || data.detail || data.message);
    throw new Error(detail || `${res.status} ${res.statusText}`);
  }
  return data;
}

async function loadOptions() {
  const titles = await fetchJSON(`${API_URL}/options?category=music`);
  optionsList.innerHTML = titles.map(t => `<option value="${t}"></option>`).join('');
}

async function startRound() {
  if (categorySelect.value !== 'music') {
    alert('Por enquanto só “Música” está habilitado 🙂'); return;
  }
  setupSection.hidden = true;
  roundSection.hidden = false;
  feedbackEl.textContent = 'Carregando rodada...';

  await loadOptions();

  const data = await fetchJSON(`${API_URL}/round`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ category: 'music' })
  });

  currentTargetId = data.target.id;
  promptEl.textContent = `Música: “${data.target.title}” — busque algo equivalente (gênero, ano, popularidade, artista...).`;
  feedbackEl.textContent = 'Dica: use o campo com sugestões de títulos.';
  guessInput.focus();
}

async function onSubmitGuess() {
  const raw = guessInput.value.trim();
  if (!raw) { feedbackEl.textContent = 'Digite um título antes de enviar.'; return; }
  submitBtn.disabled = true; feedbackEl.textContent = 'Calculando score...';

  try {
    const resp = await fetchJSON(`${API_URL}/score`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: 'music',
        target_id: currentTargetId,
        guess_title: raw
      })
    });
    const b = resp.breakdown;
    feedbackEl.innerHTML = `
      <div><strong>Seu palpite:</strong> ${resp.guess.title} — ${resp.guess.artist} (${resp.guess.year}, ${resp.guess.genre}, pop ${resp.guess.popularity})</div>
      <div><strong>Score:</strong> <span style="font-size:1.25rem">${resp.score}</span> / 100</div>
      <div class="hint">Contribuição: gênero ${b.genre}, ano ${b.year}, popularidade ${b.popularity}, artista ${b.artist}</div>
    `;
    newRoundBtn.hidden = false;
  } catch (err) {
    feedbackEl.textContent = err.message;
  } finally {
    submitBtn.disabled = false;
  }
}

function newRound() {
  guessInput.value = '';
  feedbackEl.textContent = 'Nova rodada pronta. Envie seu palpite.';
  startRound(); // pede novo alvo ao back (por ora, ainda determinístico)
}

startBtn.addEventListener('click', startRound);
submitBtn.addEventListener('click', onSubmitGuess);
newRoundBtn.addEventListener('click', newRound);
guessInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') onSubmitGuess(); });
