// arcade.js - Arcade hub, Number Guesser and Result screens (Member 3)
(function () {
  const $ = (id) => document.getElementById(id);
  let username = null;

  async function call(route, method = "GET", data = null) {
    const options = { method: method, headers: { "Content-Type": "application/json" } };
    if (data) options.body = JSON.stringify(data);
    try {
      const res = await fetch(route, options);
      return { ok: res.ok, data: await res.json() };
    } catch (err) {
      return { ok: false, data: { error: "Cannot reach the server" } };
    }
  }

  function show(name) {
    document.querySelectorAll("#arcade .screen").forEach((s) => s.classList.add("hidden"));
    $("screen-" + name).classList.remove("hidden");
  }

  // Test sign-in (Member 1's real sign-in will call Arcade.open instead)
  async function login() {
    const res = await call("/api/login", "POST", {
      username: $("a-username").value.trim(),
      password: $("a-password").value
    });
    if (!res.ok) { $("a-error").textContent = res.data.error; return; }
    username = res.data.username;
    openHub();
  }

  async function openHub() {
    const res = await call("/api/player/" + username);
    if (res.ok) $("hub-coins").textContent = res.data.coins;
    $("hub-name").textContent = username;
    show("hub");
  }

  async function startNumber() {
    const res = await call("/api/number/start", "POST", { username });
    if (!res.ok) { alert(res.data.error); return; }
    const d = res.data;
    $("g-level").textContent = d.level;
    $("g-streak").textContent = d.streak;
    $("g-info").textContent = d.message;
    $("g-tries").textContent = d.tries_left;
    $("g-hint").textContent = "";
    $("g-error").textContent = "";
    $("g-guess").min = 1;
    $("g-guess").max = d.max_number;
    $("g-guess").value = "";
    show("game");
    $("g-guess").focus();
  }

  async function submitGuess() {
    const guess = parseInt($("g-guess").value, 10);
    $("g-error").textContent = "";
    if (Number.isNaN(guess)) { $("g-error").textContent = "Type a number first"; return; }
    const res = await call("/api/number/guess", "POST", { username, guess });
    if (!res.ok) { $("g-error").textContent = res.data.error; return; }
    const d = res.data;
    if (d.result === "continue") {
      $("g-tries").textContent = d.tries_left;
      $("g-hint").textContent = guess + " is too " + (d.hint === "higher" ? "low" : "high") +
                                ". Go " + d.hint + "!";
      $("g-guess").value = "";
      $("g-guess").focus();
    } else {
      showResult(d);
    }
  }

  function showResult(d) {
    const win = d.result === "win";
    const lines = [];
    $("r-trophy").innerHTML = win ? "&#127942;" : "&#10060;";
    if (win) {
      $("r-title").textContent = "Correct! +" + d.reward + " coins";
      lines.push("Won on try " + d.tries_used + " (level " + d.level + "): +" + d.level_reward);
      lines.push("Streak of " + d.streak + ": +" + d.streak_bonus);
      if (d.fire_bonus) lines.push("ON FIRE bonus: +" + d.fire_bonus);
    } else {
      $("r-title").textContent = "Out of tries! The number was " + d.secret;
      lines.push("Streak reset to 0. You stay on level " + d.level + ".");
    }
    $("r-lines").replaceChildren(...lines.map((t) => {
      const li = document.createElement("li");
      li.textContent = t;
      return li;
    }));
    $("r-coins").textContent = d.coins;
    $("r-again").textContent = win ? "Play level " + d.next_level : "Try again";
    show("result");
  }

  $("a-login").addEventListener("click", login);
  $("card-number").addEventListener("click", startNumber);
  $("g-submit").addEventListener("click", submitGuess);
  $("g-guess").addEventListener("keydown", (e) => { if (e.key === "Enter") submitGuess(); });
  $("g-quit").addEventListener("click", openHub);
  $("r-again").addEventListener("click", startNumber);
  $("r-back").addEventListener("click", openHub);

  // For Member 1: after the real sign-in, call Arcade.open("username")
  window.Arcade = { open: (name) => { username = name; openHub(); } };
})();
