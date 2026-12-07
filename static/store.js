// store.js - Store screen: buy clothes, buy and equip themes.

let storeItems = null;

const THEME_LABELS = {
    neon: "Neon Night (free)",
    dark: "Moon Night",
    blue: "Wave Rider",
    green: "Leaf Forest"
};


async function loadStore() {
    const res = await sendRequest("/api/store");

    if (!res.ok) {
        document.getElementById("storeMessage").textContent =
            res.data.error || "Store is closed.";

        return;
    }

    storeItems = res.data;

    renderStore();
}


function makeStoreCard(imageSrc, title, priceText) {
    const card = document.createElement("div");

    card.className = "store-card";

    if (imageSrc) {
        const img = document.createElement("img");

        img.src = imageSrc;
        img.alt = title;

        card.appendChild(img);

    } else {
        const swatch = document.createElement("div");

        swatch.className = "neon-swatch";

        card.appendChild(swatch);
    }

    const name = document.createElement("strong");

    name.textContent = title;

    card.appendChild(name);

    const price = document.createElement("span");

    price.textContent = priceText;

    card.appendChild(price);

    return card;
}


function makeStoreButton(card, text, disabled, onClick) {
    const button = document.createElement("button");

    button.textContent = text;
    button.disabled = disabled;

    button.addEventListener("click", onClick);

    card.appendChild(button);
}


function renderStore() {
    if (!storeItems || !currentPlayer) return;

    const owned = currentPlayer.inventory || [];

    const clothes = document.getElementById("storeClothes");
    const themes = document.getElementById("storeThemes");

    clothes.replaceChildren();
    themes.replaceChildren();

    Object.entries(storeItems)
        .filter(([, item]) => item.type === "clothes")
        .forEach(([name, item]) => {

            const card = makeStoreCard(
                "/images/" + ITEM_IMAGES[name],
                name.toUpperCase(),
                item.price + " coins"
            );

            const has = owned.includes(name);

            makeStoreButton(
                card,
                has ? "Owned" : "Buy",
                has,
                () => buyItem(name)
            );

            clothes.appendChild(card);
        });


    const neon = makeStoreCard(
        null,
        THEME_LABELS.neon,
        "Default"
    );

    makeStoreButton(
        neon,
        currentPlayer.theme === "neon" ? "Equipped" : "Equip",
        currentPlayer.theme === "neon",
        () => equipTheme("neon")
    );

    themes.appendChild(neon);


    Object.entries(storeItems)
        .filter(([, item]) => item.type === "themes")
        .forEach(([name, item]) => {

            const card = makeStoreCard(
                "/images/" + ITEM_IMAGES[name],
                THEME_LABELS[name] || name,
                item.price + " coins"
            );

            if (!owned.includes(name)) {

                makeStoreButton(
                    card,
                    "Buy",
                    false,
                    () => buyItem(name)
                );

            } else {

                const equipped = currentPlayer.theme === name;

                makeStoreButton(
                    card,
                    equipped ? "Equipped" : "Equip",
                    equipped,
                    () => equipTheme(name)
                );
            }

            themes.appendChild(card);
        });
}


async function buyItem(name) {
    const box = document.getElementById("storeMessage");

    const res = await sendRequest(
        "/api/store/buy",
        "POST",
        {
            username: currentUsername,
            item: name
        }
    );

    if (!res.ok) {
        box.textContent = res.data.error || "Could not buy this item.";
        return;
    }

    updatePlayer(res.data.player);

    box.textContent = res.data.message;

    renderStore();
}


async function equipTheme(theme) {
    const box = document.getElementById("storeMessage");

    const res = await sendRequest(
        "/api/store/equip",
        "POST",
        {
            username: currentUsername,
            theme
        }
    );

    if (!res.ok) {
        box.textContent = res.data.error || "Could not equip this theme.";
        return;
    }

    updatePlayer(res.data.player);

    box.textContent = "Theme equipped!";

    renderStore();
}