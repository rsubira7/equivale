const $ = (sel) => document.querySelector(sel);
const byId = (id) => document.getElementById(id);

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

// Dataset didático
const songs = [
  { title: "Sextou com S de Saudade", artist: "Luan Santana", genre: "sertanejo", year: 2019, popularity: 85 },
  { title: "Lençol Dobrado", artist: "João Gustavo & Murilo", genre: "sertanejo", year: 2019, popularity: 82 },
  { title: "Evidências", artist: "Chitãozinho & Xororó", genre: "sertanejo", year: 1990, popularity: 90 },
  { title: "Cheirosa", artist: "Jorge & Mateus", genre: "sertanejo", year: 2020, popularity: 80 },
  { title: "Ai Se Eu Te Pego", artist: "Michel Teló", genre: "sertanejo/pop", year: 2011, popularity: 95 },
  { title: "Tá Rocheda", artist: "Os Barões da Pisadinha", genre: "piseiro", year: 2020, popularity: 88 },
];

let currentTarget = null;

function normalize(str) {
  return str.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase().trim();
}

function fillDatalist() {
  optionsList.innerHTML = songs
    .map(s => `<option value="${s.title}"></option>`)
    .join('');
}

function pickTarget() {
  // por ora, previsível: a primeira
  currentTarget = songs[0];
  promptEl.textContent = `Música: “${currentTarget.title}” — busque algo equivalente (gênero, ano, popularidade, artista...).`;
}

function startRound() {
  if (categorySelect.value !== 'music') {
    alert('Por enquanto só “Música” está habilitado 🙂');
    return;
  }
  setupSection.hidden = true;
  roundSection.hidden = false;
  fillDatalist();
  pickTarget();
  feedbackEl.textContent = 'Escolha um título da lista para garantir comparação.';
  guessInput.focus();
}

function findSongByTitle(input) {
  const n = normalize(input);
  return songs.find(s => normalize(s.title) === n) || null;
}

// Score 0–100: genero(40) + ano(30) + pop(20) + artista(10)
function scoreMusic(target, guess) {
  let score = 0;

  // Gênero (exato)
  if (normalize(target.genre) === normalize(guess.genre)) {
    score += 40;
  } else {
    // tolerância: se contém parte do gênero (ex.: "sertanejo/pop")
    const t = normalize(target.genre), g = normalize(guess.genre);
    if (t.includes(g) || g.includes(t)) score += 25;
  }

  // Ano (quanto mais perto, melhor).
  // 30 pontos se igual; -3 por ano de distância, mínimo 0.
  const yearDiff = Math.abs(target.year - guess.year);
  const yearScore = Math.max(0, 30 - yearDiff * 3);
  score += yearScore;

  // Popularidade (0–100). 20 pontos se igual; -0.5 por ponto de distância.
  const popDiff = Math.abs(target.popularity - guess.popularity);
  const popScore = Math.max(0, 20 - popDiff * 0.5);
  score += popScore;

  // Mesmo artista
  if (normalize(target.artist) === normalize(guess.artist)) score += 10;

  return Math.round(score);
}

function onSubmitGuess() {
  const raw = guessInput.value.trim();
  if (!raw) {
    feedbackEl.textContent = 'Digite um título antes de enviar.';
    return;
  }
  const guessed = findSongByTitle(raw);
  if (!guessed) {
    const options = songs.map(s => s.title).join(' • ');
    feedbackEl.innerHTML = `Não encontrei “${raw}” no dataset didático. Tente um destes: ${options}.`;
    return;
  }

  const pts = scoreMusic(currentTarget, guessed);

  feedbackEl.innerHTML = `
    <div><strong>Seu palpite:</strong> ${guessed.title} — ${guessed.artist} (${guessed.year}, ${guessed.genre}, pop ${guessed.popularity})</div>
    <div><strong>Score de equivalência:</strong> <span style="font-size:1.25rem">${pts}</span> / 100</div>
    <div class="hint">Critérios: gênero (40), ano (30), popularidade (20), artista (10)</div>
  `;
  newRoundBtn.hidden = false;
}

function newRound() {
  // Em breve: aleatório. Manter previsível ajuda os testes no começo.
  guessInput.value = '';
  feedbackEl.textContent = 'Nova rodada pronta. Envie seu palpite.';
  pickTarget();
  guessInput.focus();
}

startBtn.addEventListener('click', startRound);
submitBtn.addEventListener('click', onSubmitGuess);
newRoundBtn.addEventListener('click', newRound);
guessInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') onSubmitGuess(); });
