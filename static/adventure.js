// adventure.js - shared game state, login, screens, player panel and the Adventure map.
// arcade.js and store.js are loaded after this file and use the globals defined here.

let currentUsername = "";   // logged-in player
let currentQuestion = "";   // riddle on screen
let currentLocation = "";   // riddle location on screen
let currentPlayer = null;   // latest player data from Flask (public())

const RELICS_TO_UNLOCK = 3;

// Pictures for store items (files in /images)
const ITEM_IMAGES = {
    cap: "cap.png", hoodie: "hoodie.png", shoes: "shoes.png", shades: "shades.png",
    dark: "moon-theme.png", blue: "wave-theme.png", green: "leaf-theme.png"
};
const CLOTHES = ["cap", "hoodie", "shoes", "shades"];
const THEMES = ["neon", "dark", "blue", "green"];


// ---------- SCREENS ----------

function showScreen(screenId) {
    document.querySelectorAll(".screen").forEach(s => s.classList.add("hidden"));
    document.getElementById(screenId).classList.remove("hidden");
    window.scrollTo(0, 0);

    ["clueMessage", "locationMessage", "storeMessage"].forEach(id => {
        document.getElementById(id).textContent = "";
    });

    if (screenId === "clueBookScreen") loadClueBook();
    if (screenId === "locationScreen") refreshMap();
    if (screenId === "storeScreen" && typeof loadStore === "function") loadStore();
}


// ---------- HELPER: talk to Flask, returns {ok, data} ----------

async function sendRequest(url, method = "GET", body = null) {
    const options = { method: method, headers: {} };
    if (body) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }
    try {
        const response = await fetch(url, options);
        let data;
        try {
            data = await response.json();
        } catch (parseError) {
            // Flask crashed and sent an HTML error page instead of JSON
            data = { error: "Server error (" + response.status + "). Check the PowerShell window." };
        }
        return { ok: response.ok, data: data };
    } catch (error) {
        return { ok: false, data: { error: "Cannot reach the server. Please try again." } };
    }
}


// ---------- START SCREEN ----------

function startGame() {
    showScreen("loginScreen");
    document.getElementById("username").focus();
}

// ---------- LOGIN / REGISTER / LOGOUT ----------

async function login() {
    const result = await sendRequest("/api/login", "POST", {
        username: document.getElementById("username").value.trim(),
        password: document.getElementById("password").value
    });
    if (result.ok) {
        enterGame(result.data);
    } else {
        document.getElementById("message").textContent =
            result.data.error || "Login failed. Please try again.";
    }
}

async function register() {
    const result = await sendRequest("/api/register", "POST", {
        username: document.getElementById("username").value.trim(),
        password: document.getElementById("password").value
    });
    if (result.ok) {
        enterGame(result.data);
    } else {
        document.getElementById("message").textContent =
            result.data.error || "Registration failed. Please try again.";
    }
}

function enterGame(player) {
    currentUsername = player.username;
    document.getElementById("message").textContent = "";
    updatePlayer(player);
    showScreen("mainMenu");
}

function logout() {
    currentUsername = "";
    currentPlayer = null;
    document.getElementById("username").value = "";
    document.getElementById("password").value = "";
    applyTheme("neon");
    showScreen("loginScreen");
}

document.addEventListener("keydown", event => {
    if (event.key !== "Enter") return;
    if (!document.getElementById("loginScreen").classList.contains("hidden")) {
        login();
    } else if (!document.getElementById("startScreen").classList.contains("hidden")) {
        startGame();
    }
});


// ---------- PLAYER PANEL (coins, relics, theme, gear, arcade button) ----------

function applyTheme(theme) {
    document.body.dataset.theme = THEMES.includes(theme) ? theme : "neon";
}

function updatePlayer(player) {
    if (!player) return;
    currentPlayer = player;

    const relicCount = (player.relics || []).length;

    document.getElementById("playerName").textContent = currentUsername;
    document.querySelectorAll(".player-label").forEach(el => el.textContent = currentUsername);
    document.querySelectorAll(".coin-display").forEach(el => {
        el.textContent = player.coins !== undefined ? player.coins : 0;
    });
    document.getElementById("relicCount").textContent = relicCount;
    document.getElementById("relicProgress").style.width =
        Math.min(relicCount / RELICS_TO_UNLOCK, 1) * 100 + "%";

    const arcadeBtn = document.getElementById("arcadeBtn");
    arcadeBtn.disabled = relicCount < RELICS_TO_UNLOCK;
    arcadeBtn.textContent = relicCount >= RELICS_TO_UNLOCK ? "Enter Arcade" : "Arcade (Locked)";

    // Clothes the player owns
    const gear = document.getElementById("gearList");
    gear.replaceChildren();
    (player.inventory || []).filter(item => CLOTHES.includes(item)).forEach(item => {
        const img = document.createElement("img");
        img.src = "/images/" + ITEM_IMAGES[item];
        img.alt = item;
        img.title = item;
        gear.appendChild(img);
    });

    applyTheme(player.theme);
}


// ---------- ADVENTURE MAP ----------

const RELIC_AT_LOCATION = {
    jungle: "Sun Lantern",
    temple: "Ancient Coin",
    cave: "Crystal Drop",
    beach: "Ocean Pearl"
};

// Mark searched town places, locked locations and won relics
function refreshMap() {
    if (!currentPlayer) return;

    const clues = (currentPlayer.clues || []).filter(c => c && c.category);
    const relics = currentPlayer.relics || [];

    ["library", "market", "cafe", "beach"].forEach(category => {
        const card = document.getElementById("town-" + category);
        const found = clues.some(c => c.category === category);
        card.classList.toggle("done", found);
        card.querySelector(".map-badge").textContent = found ? "Clue found" : "";
    });

    Object.keys(RELIC_AT_LOCATION).forEach(location => {
        const card = document.getElementById("loc-" + location);
        const hasClue = clues.some(c => c.riddle_location === location);
        const hasRelic = relics.includes(RELIC_AT_LOCATION[location]);
        card.classList.toggle("locked", !hasClue);
        card.classList.toggle("done", hasRelic);
        card.querySelector(".map-badge").textContent =
            hasRelic ? "Relic won" : (hasClue ? "" : "Need clue");
    });
}

// POST /api/clue/<category>
async function collectClue(category) {
    const result = await sendRequest("/api/clue/" + category, "POST", {
        username: currentUsername
    });
    const box = document.getElementById("clueMessage");

    if (!result.ok) {
        box.textContent = result.data.error || "Could not collect clue.";
        return;
    }
    box.textContent = result.data.clue
        ? "Clue found: \"" + result.data.clue.text + "\" (Riddle: " + result.data.clue.riddle_location + ")"
        : result.data.message;

    updatePlayer(result.data.player);
    refreshMap();
}

// GET /api/clues/<username>
async function loadClueBook() {
    const list = document.getElementById("clueList");
    list.replaceChildren();

    const result = await sendRequest("/api/clues/" + encodeURIComponent(currentUsername));
    const addLine = text => {
        const item = document.createElement("li");
        item.textContent = text;
        list.appendChild(item);
    };

    if (!result.ok) {
        addLine(result.data.error || "Could not load clues.");
        return;
    }
    document.getElementById("clueCount").textContent = result.data.count;

    if (result.data.clues.length === 0) {
        addLine("No clues yet. Search the town to find some!");
        return;
    }
    result.data.clues.forEach(clue => {
        // Each clue is a card: picture of the place where it was found + the clue text
        const item = document.createElement("li");
        item.className = "clue-card";

        const img = document.createElement("img");
        img.src = "/images/" + clue.category + ".jpg";
        img.alt = clue.category;

        const box = document.createElement("div");
        const title = document.createElement("strong");
        title.textContent = clue.category.toUpperCase();
        const text = document.createElement("p");
        text.textContent = clue.text;
        const leads = document.createElement("small");
        leads.textContent = "Leads to: " + clue.riddle_location;

        box.append(title, text, leads);
        item.append(img, box);
        list.appendChild(item);
    });
}

// GET /api/riddle/<location>?username=...
async function openRiddle(location) {
    const result = await sendRequest(
        "/api/riddle/" + location + "?username=" + encodeURIComponent(currentUsername)
    );

    if (!result.ok) {
        showScreen("locationScreen");
        document.getElementById("locationMessage").textContent =
            result.data.error || "Could not open this location.";
        return;
    }

    currentLocation = result.data.location;
    currentQuestion = result.data.question;

    const image = document.getElementById("riddleImage");
    image.src = "/images/" + currentLocation + ".jpg";
    image.alt = currentLocation;

    document.getElementById("riddleLocation").textContent = currentLocation.toUpperCase();
    document.getElementById("riddleRelic").textContent = "Relic: " + result.data.relic;
    document.getElementById("riddleQuestion").textContent = currentQuestion;
    document.getElementById("riddleMessage").textContent = "";
    document.getElementById("nextRiddleBtn").classList.add("hidden");

    const container = document.getElementById("optionsContainer");
    container.replaceChildren();
    result.data.options.forEach(option => {
        const button = document.createElement("button");
        button.textContent = option;
        button.onclick = () => submitAnswer(option);
        container.appendChild(button);
    });

    showScreen("riddleScreen");
}

// POST /api/riddle/<location>
async function submitAnswer(answer) {
    const result = await sendRequest("/api/riddle/" + currentLocation, "POST", {
        username: currentUsername,
        question: currentQuestion,
        answer: answer
    });

    const box = document.getElementById("riddleMessage");
    box.textContent = result.data.message || result.data.error || "Something went wrong.";

    if (result.data.correct) {
        document.querySelectorAll("#optionsContainer button").forEach(b => b.disabled = true);
        updatePlayer(result.data.player);

        if ((currentPlayer.relics || []).length >= RELICS_TO_UNLOCK) {
            box.textContent += " The Arcade is unlocked!";
            setTimeout(showUnlock, 1800);
        }
    } else {
        document.getElementById("nextRiddleBtn").classList.remove("hidden");
    }
}

// Arcade unlocked celebration (eco badge + relic list)
function showUnlock() {
    const list = document.getElementById("relicList");
    list.replaceChildren();
    (currentPlayer.relics || []).forEach(relic => {
        const item = document.createElement("li");
        item.textContent = relic;
        list.appendChild(item);
    });
    showScreen("unlockScreen");
}
