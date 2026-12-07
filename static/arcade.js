// arcade.js - Arcade hub, Number Guesser, Word Heist, Math Blitz, Memory Flip and Results.
// Uses sendRequest, showScreen, updatePlayer, currentUsername and currentPlayer from adventure.js.

let resultAgain = null;   // what the "play again" button on the result screen does

// ---------- HUB ----------

async function openHub() {
    const res = await sendRequest("/api/player/" + encodeURIComponent(currentUsername));
    if (res.ok) updatePlayer(res.data);
    showScreen("hubScreen");
}

// Coins changed on the server: update the screens
function setCoins(coins) {
    currentPlayer.coins = coins;
    updatePlayer(currentPlayer);
}

// ---------- RESULT SCREEN (all games) ----------

function showResult(win, title, lines, againText, againFn) {
    const trophy = document.getElementById("r-trophy");
    if (win) {
        trophy.innerHTML = '<img class="badge-big" src="/images/eco-badge.png" alt="Winner">';
    } else {
        trophy.textContent = "\u274C";
    }
    document.getElementById("r-title").textContent = title;
    document.getElementById("r-lines").replaceChildren(...lines.map(text => {
        const li = document.createElement("li");
        li.textContent = text;
        return li;
    }));
    document.getElementById("r-coins").textContent = currentPlayer.coins;
    document.getElementById("r-again").textContent = againText;
    resultAgain = againFn;
    showScreen("resultScreen");
}

document.getElementById("r-again").addEventListener("click", () => resultAgain && resultAgain());
document.getElementById("r-back").addEventListener("click", openHub);


// ---------- NUMBER GUESSER ----------

async function startNumber() {
    const res = await sendRequest("/api/number/start", "POST", { username: currentUsername });
    if (!res.ok) { alert(res.data.error); return; }
    const d = res.data;
    document.getElementById("g-level").textContent = d.level;
    document.getElementById("g-streak").textContent = d.streak;
    document.getElementById("g-info").textContent = d.message;
    document.getElementById("g-tries").textContent = d.tries_left;
    document.getElementById("g-hint").textContent = "";
    document.getElementById("g-error").textContent = "";
    const input = document.getElementById("g-guess");
    input.min = 1;
    input.max = d.max_number;
    input.value = "";
    showScreen("numberScreen");
    input.focus();
}

async function submitGuess() {
    const input = document.getElementById("g-guess");
    const error = document.getElementById("g-error");
    const guess = parseInt(input.value, 10);
    error.textContent = "";
    if (Number.isNaN(guess)) { error.textContent = "Type a number first"; return; }

    const res = await sendRequest("/api/number/guess", "POST", { username: currentUsername, guess });
    if (!res.ok) { error.textContent = res.data.error; return; }

    const d = res.data;
    if (d.result === "continue") {
        document.getElementById("g-tries").textContent = d.tries_left;
        document.getElementById("g-hint").textContent =
            guess + " is too " + (d.hint === "higher" ? "low" : "high") + ". Go " + d.hint + "!";
        input.value = "";
        input.focus();
    } else {
        showNumberResult(d);
    }
}

function showNumberResult(d) {
    const win = d.result === "win";
    const lines = [];
    setCoins(d.coins);

    if (win) {
        lines.push("Won on try " + d.tries_used + " (level " + d.level + "): +" + d.level_reward);
        lines.push("Streak of " + d.streak + ": +" + d.streak_bonus);
        if (d.fire_bonus) lines.push("ON FIRE bonus: +" + d.fire_bonus);
    } else {
        lines.push("Streak reset to 0. You stay on level " + d.level + ".");
    }
    showResult(
        win,
        win ? "Correct! +" + d.reward + " coins" : "Out of tries! The number was " + d.secret,
        lines,
        win ? "Play level " + d.next_level : "Try again",
        startNumber
    );
}

document.getElementById("card-number").addEventListener("click", startNumber);
document.getElementById("g-submit").addEventListener("click", submitGuess);
document.getElementById("g-guess").addEventListener("keydown", e => { if (e.key === "Enter") submitGuess(); });
document.getElementById("g-quit").addEventListener("click", openHub);


// ---------- WORD HEIST and MATH BLITZ (/api/play/...) ----------

let currentPlayGame = "";
const PLAY_TITLES = { word: "Word Heist", math: "Math Blitz" };
const PLAY_IMAGES = { word: "/images/word-heist.jpg", math: "/images/math-blitz.jpg" };

async function startPlay(game) {
    const res = await sendRequest("/api/play/start", "POST", { username: currentUsername, game });
    if (!res.ok) { alert(res.data.error); return; }

    currentPlayGame = game;
    document.getElementById("p-title").textContent = PLAY_TITLES[game];
    const banner = document.getElementById("p-banner");
    banner.src = PLAY_IMAGES[game];
    banner.alt = PLAY_TITLES[game];
    document.getElementById("p-prompt").textContent = res.data.prompt;
    document.getElementById("p-tries").textContent = res.data.tries;
    document.getElementById("p-hint").textContent = "";
    document.getElementById("p-error").textContent = "";

    const input = document.getElementById("p-guess");
    input.type = game === "math" ? "number" : "text";
    input.value = "";
    showScreen("promptScreen");
    input.focus();
}

async function submitPlay() {
    const input = document.getElementById("p-guess");
    const error = document.getElementById("p-error");
    error.textContent = "";
    if (input.value.trim() === "") { error.textContent = "Type your answer first"; return; }

    const res = await sendRequest("/api/play/guess", "POST", {
        username: currentUsername, value: input.value
    });
    if (!res.ok) { error.textContent = res.data.error; return; }

    const d = res.data;
    if (!d.done) {
        document.getElementById("p-tries").textContent = d.tries;
        document.getElementById("p-hint").textContent = d.hint + ". Try again!";
        input.value = "";
        input.focus();
        return;
    }

    if (d.won) updatePlayer(d.player);
    const game = currentPlayGame;
    showResult(
        d.won,
        d.won ? "Correct! +" + d.earned + " coins" : "Out of tries! The answer was " + d.answer,
        [PLAY_TITLES[game] + (d.won ? " solved!" : " failed.")],
        "Play again",
        () => startPlay(game)
    );
}

document.getElementById("card-word").addEventListener("click", () => startPlay("word"));
document.getElementById("card-math").addEventListener("click", () => startPlay("math"));
document.getElementById("p-submit").addEventListener("click", submitPlay);
document.getElementById("p-guess").addEventListener("keydown", e => { if (e.key === "Enter") submitPlay(); });
document.getElementById("p-quit").addEventListener("click", openHub);


// ---------- MEMORY FLIP (/api/memory/...) ----------

// Card pictures live in /images/memory/ (sun.svg, water.svg, ... back.svg).
// To use your own pictures, replace those files and keep the same names.
function cardImage(file, altText) {
    const img = document.createElement("img");
    img.src = "/images/memory/" + file;
    img.alt = altText;
    return img;
}

function showCardFace(card, symbol) {
    card.replaceChildren(cardImage(symbol.toLowerCase() + ".png", symbol));
}

function showCardBack(card) {
    card.replaceChildren(cardImage("back.png", "Hidden card"));
}

let memoryBusy = false;    // true while waiting for the server or flipping cards back
let memoryFirst = null;    // first card of the pair being tried
let pairsFound = 0;        // matched pairs so far

async function startMemory() {
    const res = await sendRequest("/api/memory/start", "POST", { username: currentUsername });
    if (!res.ok) { alert(res.data.error); return; }

    memoryBusy = false;
    memoryFirst = null;
    pairsFound = 0;
    document.getElementById("m-pairs").textContent = "0";
    document.getElementById("m-error").textContent = "";

    const grid = document.getElementById("m-grid");
    grid.replaceChildren();
    for (let i = 0; i < res.data.count; i++) {
        const card = document.createElement("button");
        card.className = "mem-card";
        showCardBack(card);
        card.addEventListener("click", () => flipCard(i, card));
        grid.appendChild(card);
    }
    showScreen("memoryScreen");
}

function hideCard(card) {
    card.classList.remove("up");
    showCardBack(card);
}

async function flipCard(index, card) {
    if (memoryBusy || card.classList.contains("up")) return;
    memoryBusy = true;

    const res = await sendRequest("/api/memory/flip", "POST", { username: currentUsername, index });
    if (!res.ok) {
        document.getElementById("m-error").textContent = res.data.error;
        memoryBusy = false;
        return;
    }
    const d = res.data;
    showCardFace(card, d.symbol);
    card.classList.add("up");

    if (d.match === null) {                       // first card of a pair
        memoryFirst = card;
        memoryBusy = false;
    } else if (d.match) {                         // pair found
        card.classList.add("matched");
        memoryFirst.classList.add("matched");   // matched cards stay open for the whole game
        memoryFirst = null;
        pairsFound++;
        document.getElementById("m-pairs").textContent = pairsFound;
        memoryBusy = false;
        if (d.won) {
            setCoins(d.coins);
            showResult(true, "All pairs found! +" + d.earned + " coins",
                       ["Memory Flip cleared!"], "Play again", startMemory);
        }
    } else {                                      // no match: flip both back
        const first = memoryFirst;
        memoryFirst = null;
        setTimeout(() => {
            hideCard(first);
            hideCard(card);
            memoryBusy = false;
        }, 1200);
    }
}

document.getElementById("card-memory").addEventListener("click", startMemory);
document.getElementById("m-quit").addEventListener("click", openHub);
