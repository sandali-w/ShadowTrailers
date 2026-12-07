# NEON QUEST

A small browser game about protecting the planet. Explore a neon fantasy world, collect clues,
solve eco riddles, win relics, unlock the Arcade, play mini-games for coins and spend them in
the Store. Suitable for ages 12+.

**Online Published Link:** https://users.metropolia.fi/~isharanw/neonquest/

**Source code:** https://github.com/sandali-w/ShadowTrailers.git

## 1. Game idea and objective

NEON QUEST is a single-player adventure + arcade game. Its theme is the
**UN Sustainable Development Goals**. Every riddle teaches one eco fact:

| Place | Relic | Theme | SDG |
|---|---|---|---|
| Jungle | Sun Lantern | solar (sun) energy | SDG 7 Affordable and clean energy |
| Temple | Ancient Coin | recycling old metal | SDG 12 Responsible consumption |
| Cave | Crystal Drop | saving and filtering water | SDG 6 Clean water and sanitation |
| Beach | Ocean Pearl | protecting the sea | SDG 14 Life below water |

**Objective**
1. **Adventure:** search the town for clues, then answer riddles at the locations. Collect
   **3 relics** to unlock the Arcade.
2. **Arcade:** win mini-games to earn coins.
3. **Store:** spend coins on clothes and colour themes. The final goal is to own every item
   (400 coins in total).

---

## 2. Main features

- **Accounts:** register and login. Passwords are stored hashed, never as plain text.
- **Start screen, login and main menu** with avatar, coins, relic progress bar and bought clothes.
- **Adventure map** with pictures of 4 town places (Library, Market, Cafe, Beach) and 4 locations
  (Jungle, Temple, Cave, Beach). A location stays locked until you hold a clue for it.
- **Clue Book:** every collected clue is saved with a picture of the place it came from.
- **Riddles:** multiple choice. The server checks the answer and awards the relic.
- **Arcade (unlocks after 3 relics):**
  - **Number Guesser:** 5 levels, higher/lower hints, win streaks and an "on fire" bonus.
  - **Word Heist:** unscramble an eco word in 3 tries.
  - **Math Blitz:** solve a sum in 3 tries.
  - **Memory Flip:** match all 8 pairs.
- **Store:** 4 clothes (cap 30, hoodie 60, shoes 45, shades 25 coins) and 3 themes
  (Moon, Wave, Leaf, 80 coins each). Equipping a theme changes the colours of the whole game.
- **Responsive design:** works on phones and larger screens.
- **Fair play:** secret answers (the number, the word, the card layout) stay on the server, so the
  browser cannot cheat for coins.

---

## Division of Responsibilities

### Member 1 – Sandali

**1. Backend / Flask**
- Developed the main Flask application.
- Implemented player registration and login.
- Developed shared backend functions and player data management.
- Implemented store and purchasing functionality.
- Developed Word Heist and Math Blitz backend logic.

**2. JavaScript / API Communication**
- Developed the store frontend functionality.
- Connected store interactions with backend APIs.

**Files:**
- `app.py`
- `common.py`
- `accounts.py`
- `word_math.py`
- `store.py`
- `store.js`

### Member 2 – Ishara

**1. Backend / Flask**
- Developed Adventure game backend functionality.
- Developed Arcade game backend functionality.

**2. HTML / UI Structure**
- Created the main HTML structure and game screens.
- Developed Adventure and Arcade interfaces.

**3. CSS / Visual Design**
- Designed the game layout, backgrounds, buttons and visual elements.
- Styled the game screens using CSS.

**4. JavaScript / API Communication**
- Developed Adventure and Arcade frontend functionality.
- Connected game interactions with backend APIs.

**Files:**
- `adventure.py`
- `arcade.py`
- `index.html`
- `style.css`
- `adventure.js`
- `arcade.js`

### Shared Responsibilities

Both members participated in:
- Testing and debugging.
- Git collaboration and version control.
- Integrating project components.
- Project documentation.
- Final presentation and demonstration.

### Shared Responsibilities

Both members participated in testing, debugging, integration, Git collaboration and project documentation.

## 4. Division of work

Fill in each member's own part. This is how the code is divided:

| Area | Files |
|---|---|
| Shared helpers, Flask app, accounts, store, Word Heist and Math Blitz | `common.py`, `app.py`, `accounts.py`, `store.py`, `word_math.py` |
| Adventure: clues, riddles, relics | `adventure.py`, `static/adventure.js` |
| Arcade: Number Guesser, Memory Flip, play routes | `arcade.py`, `static/arcade.js` |
| Interface: HTML structure, CSS design, store screen | `static/index.html`, `static/style.css`, `static/store.js` |

---

## 5. Technologies used

- **HTML**: structure of all screens (one page, screens are shown and hidden)
- **CSS**: styling, responsive layout, colour themes with CSS variables
- **Vanilla JavaScript**: screens, game interaction, `fetch` calls to the API (no frameworks)
- **Python + Flask**: backend and API (split into Blueprints: accounts, store, adventure, arcade)
- **Flask-CORS** and **Werkzeug** (password hashing)
- **HTTP / JSON API**: the browser and Flask exchange JSON
- **Server-side storage**: player data in `data/players.json`
- **Git** for version control

---

## 6. How to run the application

You need Python 3 installed.

1. Open the project folder (the one that contains `app.py`) in a terminal.
2. Install the packages: