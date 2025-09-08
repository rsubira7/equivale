const $ = (sel) => document.querySelector(sel);
const byId = (id) => document.getElementById(id);

const PROD_API = 'https://equivale.onrender.com'; // <-- troque pela sua URL da Render
const isLocal = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
const API_URL = isLocal ? 'http://127.0.0.1:8000' : PROD_API;
const STORAGE_KEY = 'equivale.history.v1';
const MAX_TRIES = 3;

// UI
const startBtn = byId('start');
const categorySelect = byId('category');
const setupSection = byId('setup');
const roundSection = byId('round');
const promptEl = byId('prompt');
const guessInput = byId('guess');
const optionsList = byId('item-options');
const submitBtn = byId('submit');
const feedbackEl = byId('feedback');
const newRoundBtn = byId('new-round');
const revealBtn = byId('reveal');
const triesBadge = byId('tries-badge');
const bestBadge = byId('best-badge');
const scoreFill = byId('score-fill');
const historyList = byId('history-list');

let currentTargetId = null;
let currentCategory = 'music';
let triesLeft = MAX_TRIES;
let bestScore = 0;
let currentTargetTitle = '';

function labelFor(cat) { return cat === 'movie' ? 'Filme' : 'Música'; }

function loadHistory() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []; }
  catch { return []; }
}
function saveHistory(h) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(h.slice(-50))); // mantém últimas 50
}
function addToHistory(entry) {
  const h = loadHistory();
  h.push(entry);
  saveHistory(h);
  renderHistory();
}
function renderHistory() {
  const h = loadHistory().slice().reverse(); // mais recentes primeiro
  if (!h.length) { historyList.innerHTML = '<li>Nenhuma jogada ainda.</li>'; return; }
  historyList.innerHTML = h.map(e => `
    <li>
      <strong>${e.category === 'movie' ? '🎬' : '🎵'} ${e.category}</strong> — alvo “${e.targetTitle}”, palpite “${e.guessTitle}”: <strong>${e.score}</strong>
      <br><time>${new Date(e.ts).toLocaleString()}</time>
    </li>
  `).join('');
}
renderHistory();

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

async function loadOptions(cat) {
  const titles = await fetchJSON(`${API_URL}/options?category=${cat}`);
  optionsList.innerHTML = titles.map(t => `<option value="${t}"></option>`).join('');
}

function resetRoundState() {
  triesLeft = MAX_TRIES;
  bestScore = 0;
  scoreFill.style.width = '0%';
  triesBadge.textContent = `Tentativas: ${triesLeft}/${MAX_TRIES}`;
  bestBadge.textContent = `Melhor: ${bestScore}`;
  feedbackEl.textContent = '';
  revealBtn.hidden = true;
  newRoundBtn.hidden = true;
  guessInput.disabled = false;
  submitBtn.disabled = false;
}

async function startRound() {
  currentCategory = categorySelect.value;
  if (!['music','movie'].includes(currentCategory)) {
    alert('Categoria ainda não disponível.');
    return;
  }
  setupSection.hidden = true;
  roundSection.hidden = false;
  resetRoundState();

  feedbackEl.textContent = 'Carregando rodada...';
  await loadOptions(currentCategory);

  const data = await fetchJSON(`${API_URL}/round`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ category: currentCategory })
  });

  currentTargetId = data.target.id;
  currentTargetTitle = data.target.title;
  promptEl.textContent = `${labelFor(currentCategory)}: “${data.target.title}” — busque algo equivalente (gênero, ano, popularidade, ${currentCategory==='movie'?'diretor':'artista'}...).`;
  feedbackEl.textContent = `Você tem ${MAX_TRIES} tentativas. Boa!`;
  guessInput.placeholder = `Digite o título de ${labelFor(currentCategory).toLowerCase()}...`;
  guessInput.focus();
}

function updateStatusAfterGuess(score) {
  triesLeft -= 1;
  if (score > bestScore) bestScore = score;
  triesBadge.textContent = `Tentativas: ${triesLeft}/${MAX_TRIES}`;
  bestBadge.textContent = `Melhor: ${bestScore}`;
  scoreFill.style.width = `${score}%`;
}

function endRound(reason) {
  // reason: 'out-of-tries' | 'perfect' | 'reveal'
  guessInput.disabled = true;
  submitBtn.disabled = true;
  revealBtn.hidden = false;
  newRoundBtn.hidden = false;

  const endMsg = reason === 'perfect'
    ? 'Mandou bem! Acertou em cheio (100).'
    : reason === 'reveal'
      ? `O alvo era: “${currentTargetTitle}”.`
      : `Fim das tentativas. O alvo era: “${currentTargetTitle}”.`;

  const extra = bestScore >= 80 ? '🔥' : bestScore >= 60 ? '👍' : '🤔';
  feedbackEl.innerHTML = `<strong>${endMsg}</strong> Melhor score nesta rodada: <strong>${bestScore}</strong> ${extra}`;
}

async function onSubmitGuess() {
  const raw = guessInput.value.trim();
  if (!raw) { feedbackEl.textContent = 'Digite um título antes de enviar.'; return; }
  if (triesLeft <= 0) { feedbackEl.textContent = 'Rodada encerrada. Clique “Nova rodada”.'; return; }

  submitBtn.disabled = true;
  feedbackEl.textContent = 'Calculando score...';

  try {
    const resp = await fetchJSON(`${API_URL}/score`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: currentCategory,
        target_id: currentTargetId,
        guess_title: raw
      })
    });

    const b = resp.breakdown;
    const role = currentCategory==='movie' ? 'diretor' : 'artista';

    feedbackEl.innerHTML = `
      <div><strong>Seu palpite:</strong> ${resp.guess.title} — ${resp.guess.artist} (${resp.guess.year}, ${resp.guess.genre}, pop ${resp.guess.popularity})</div>
      <div><strong>Score:</strong> <span style="font-size:1.25rem">${resp.score}</span> / 100</div>
      <div class="hint">Contribuição: gênero ${b.genre}, ano ${b.year}, popularidade ${b.popularity}, ${role} ${b.director ?? b.artist}</div>
    `;

    // histórico (por tentativa)
    addToHistory({
      ts: Date.now(),
      category: currentCategory,
      targetTitle: currentTargetTitle,
      guessTitle: resp.guess.title,
      score: resp.score
    });

    updateStatusAfterGuess(resp.score);

    if (resp.score === 100) {
      endRound('perfect');
      return;
    }
    if (triesLeft === 0) {
      endRound('out-of-tries');
      return;
    }
  } catch (err) {
    feedbackEl.textContent = err.message;
  } finally {
    submitBtn.disabled = false;
    guessInput.value = '';
    guessInput.focus();
  }
}

function onReveal() {
  endRound('reveal');
}

function newRound() {
  // recomeça mantendo a categoria selecionada
  startRound();
}

startBtn.addEventListener('click', startRound);
submitBtn.addEventListener('click', onSubmitGuess);
newRoundBtn.addEventListener('click', newRound);
revealBtn.addEventListener('click', onReveal);
guessInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') onSubmitGuess(); });
