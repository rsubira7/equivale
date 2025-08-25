// util
const $ = (sel) => document.querySelector(sel);
const byId = (id) => document.getElementById(id);

// Elementos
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

// Dataset mínimo só pra tela inicial funcionar
// (No Exercício 2 a gente expande e cria um score de verdade)
const songs = [
  { title: "Sextou com S de Saudade", artist: "Luan Santana", genre: "sertanejo", year: 2019, popularity: 85 },
  { title: "Lençol Dobrado", artist: "João Gustavo & Murilo", genre: "sertanejo", year: 2019, popularity: 82 },
  { title: "Evidências", artist: "Chitãozinho & Xororó", genre: "sertanejo", year: 1990, popularity: 90 },
  { title: "Cheirosa", artist: "Jorge & Mateus", genre: "sertanejo", year: 2020, popularity: 80 },
  { title: "Ai Se Eu Te Pego", artist: "Michel Teló", genre: "sertanejo/pop", year: 2011, popularity: 95 },
  { title: "Tá Rocheda", artist: "Os Barões da Pisadinha", genre: "piseiro", year: 2020, popularity: 88 },
];

let currentTarget = null;

function fillDatalist() {
  optionsList.innerHTML = songs
    .map(s => `<option value="${s.title}"></option>`)
    .join('');
}

function pickTarget() {
  // Por ora, escolhemos sempre a primeira pra ficar previsível
  // (no próximo passo sorteamos e mostramos vários alvos)
  currentTarget = songs[0];
  promptEl.textContent = `Música: “${currentTarget.title}” — pense em algo equivalente considerando gênero, ano, popularidade etc.`;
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
  guessInput.focus();
  feedbackEl.textContent = 'Dica: use o campo com sugestões de títulos.';
}

function onSubmitGuess() {
  const raw = guessInput.value.trim();
  if (!raw) {
    feedbackEl.textContent = 'Digite um título antes de enviar.';
    return;
  }
  // Placeholder: no Exercício 2 trocamos por score real
  feedbackEl.innerHTML = `Recebi seu palpite: <strong>${raw}</strong>. Vamos calcular o score no próximo passo.`;
  newRoundBtn.hidden = false;
}

function newRound() {
  // Em breve: aleatório. Hoje mantemos previsível pra facilitar testes.
  guessInput.value = '';
  feedbackEl.textContent = 'Nova rodada pronta. Envie seu palpite.';
  pickTarget();
  guessInput.focus();
}

startBtn.addEventListener('click', startRound);
submitBtn.addEventListener('click', onSubmitGuess);
newRoundBtn.addEventListener('click', newRound);

// Acessibilidade: Enter para enviar
guessInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') onSubmitGuess();
});
