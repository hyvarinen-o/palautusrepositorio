const modeSelect = document.querySelector('#mode');
const playerLabel = document.querySelector('#player-label');
const opponentLabel = document.querySelector('#opponent-label');
const playerScore = document.querySelector('#player-score');
const opponentScore = document.querySelector('#opponent-score');
const drawScore = document.querySelector('#draw-score');
const resultBox = document.querySelector('#round-result');
const resultIcon = document.querySelector('.result-icon');
const resultText = resultBox.querySelector('span:last-child');
const moveInstruction = document.querySelector('#move-instruction');
const playerMoves = document.querySelector('#player-moves');
const opponentMoveArea = document.querySelector('#opponent-move');
const moveButtons = document.querySelectorAll('[data-move], [data-opponent-move]');
const onlineStatus = document.querySelector('.online');
const winCondition = document.querySelector('#win-condition');
let selectedMove = null;
let gameOver = false;

const moveNames = { k: 'Kivi', p: 'Paperi', s: 'Sakset' };

async function request(data = null) {
  const response = await fetch('/api/game', data ? {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  } : {});
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || 'Pyyntö epäonnistui');
  return body;
}

function updateGame(game) {
  if (game.mode) modeSelect.value = game.mode;
  winCondition.textContent = `Vähintään ${game.roundsToWin} kierrosvoittoa ja ${game.winLead} pisteen johto voittaa`;
  const multiplayer = game.mode === 'a';
  gameOver = Boolean(game.winner);
  document.querySelector('#reset').classList.toggle('reset-button-prominent', gameOver);
  playerLabel.textContent = multiplayer ? 'PELAAJA 1' : 'SINÄ';
  opponentLabel.textContent = multiplayer ? 'PELAAJA 2' : 'TEKOÄLY';
  playerScore.textContent = game.score.player;
  opponentScore.textContent = game.score.opponent;
  drawScore.textContent = `${game.score.draws} TASAPELI${game.score.draws === 1 ? '' : 'Ä'}`;
  opponentMoveArea.hidden = !multiplayer;
  moveInstruction.textContent = multiplayer
    ? (selectedMove ? 'PELAAJA 2, VALITSE SIIRTOSI' : 'PELAAJA 1, VALITSE SIIRTOSI')
    : 'MIKÄ ON SIIRTOSI?';
  playerMoves.hidden = multiplayer && selectedMove !== null;
  moveButtons.forEach((button) => { button.disabled = gameOver; });
  onlineStatus.innerHTML = gameOver
    ? '<span class="online-dot"></span> PELI PÄÄTTYNYT'
    : '<span class="online-dot"></span> PELI VALMIINA';

  if (game.round) {
    const tone = game.round.result.includes('Tasapeli') ? 'draw'
      : game.round.result.includes('Sinä voitit') || game.round.result.includes('Pelaaja 1 voitti') ? 'win' : 'loss';
    resultBox.dataset.tone = tone;
    resultIcon.textContent = tone === 'draw' ? '＝' : tone === 'win' ? '✳' : '↗';
    if (game.winner) {
      const voittaja = game.winner === 'player'
        ? (multiplayer ? 'Pelaaja 1' : 'Sinä')
        : (multiplayer ? 'Pelaaja 2' : 'Tietokone');
      const loppuviesti = voittaja === 'Sinä'
        ? 'Sinä voitit pelin kahden pisteen erolla!'
        : `${voittaja} voitti pelin kahden pisteen erolla!`;
      resultIcon.textContent = '★';
      resultBox.dataset.tone = game.winner === 'player' ? 'win' : 'loss';
      resultText.textContent = loppuviesti;
    } else {
      resultText.textContent = `${game.round.result} ${moveNames[game.round.playerMove]} vastaan ${moveNames[game.round.opponentMove]}.`;
    }
  } else if (!selectedMove) {
    delete resultBox.dataset.tone;
    resultIcon.textContent = '✳';
    resultText.textContent = 'Valitse siirtosi aloittaaksesi';
  }
}

async function play(move, opponentMove = null) {
  if (gameOver) return;
  try {
    const game = await request({ playerMove: move, opponentMove });
    selectedMove = null;
    updateGame(game);
  } catch (error) {
    resultText.textContent = error.message;
  }
}

document.querySelectorAll('[data-move]').forEach((button) => {
  button.addEventListener('click', () => {
    if (modeSelect.value === 'a') {
      if (!selectedMove) {
        selectedMove = button.dataset.move;
        moveInstruction.textContent = 'PELAAJA 2, VALITSE SIIRTOSI';
        playerMoves.hidden = true;
        resultText.textContent = 'Pelaaja 1 on valinnut. Pelaaja 2, valitse siirtosi.';
        return;
      }
      play(selectedMove, button.dataset.move);
      return;
    }
    play(button.dataset.move);
  });
});

document.querySelectorAll('[data-opponent-move]').forEach((button) => {
  button.addEventListener('click', () => {
    if (!selectedMove) return;
    play(selectedMove, button.dataset.opponentMove);
  });
});

modeSelect.addEventListener('change', async () => {
  selectedMove = null;
  try {
    updateGame(await request({ action: 'start', mode: modeSelect.value }));
    resultBox.removeAttribute('data-tone');
    resultText.textContent = 'Uusi peli valmiina – valitse siirtosi!';
  } catch (error) {
    resultText.textContent = error.message;
  }
});

document.querySelector('#reset').addEventListener('click', async () => {
  selectedMove = null;
  gameOver = false;
  try {
    updateGame(await request({ action: 'reset' }));
    resultBox.removeAttribute('data-tone');
    resultText.textContent = 'Pisteet nollattu. Uusi peli valmiina!';
  } catch (error) {
    resultText.textContent = error.message;
  }
});

document.addEventListener('keydown', (event) => {
  if (gameOver || event.altKey || event.ctrlKey || event.metaKey || event.target.matches('input, select, textarea, button')) return;
  const move = { k: 'k', p: 'p', s: 's' }[event.key.toLowerCase()];
  if (!move) return;
  if (modeSelect.value === 'a' && selectedMove) {
    play(selectedMove, move);
  } else if (modeSelect.value === 'a') {
    selectedMove = move;
    playerMoves.hidden = true;
    moveInstruction.textContent = 'PELAAJA 2, VALITSE SIIRTOSI';
    resultText.textContent = 'Pelaaja 1 on valinnut. Pelaaja 2, valitse siirtosi.';
  } else {
    play(move);
  }
});

request().then(updateGame).catch((error) => { resultText.textContent = error.message; });
