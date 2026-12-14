# SteppersWorld

An invite-only shoe store: a gated static site on GitHub Pages, with client vetting done through a Telegram bot.

## How the gate works

- `catalog.js` holds the catalog XOR-encoded with the invite code. Without the code the page shows only a lock screen: competitors scraping the site or the source code see no products and no prices.
- Vetted clients get the invite code from the Telegram bot and stay unlocked in their browser (`localStorage`).
- Orders are placed by a deep link that opens the Telegram bot with a prefilled order message.

## Deploy the site

1. Upload these files to the repo root (bot files stay in `bot/`).
2. On GitHub: **Settings > Pages > Source: Deploy from a branch > main / (root)**.
3. The store goes live at `https://cookumber.github.io/steppers-world/`.

## Run the vetting bot

```bash
pip install "python-telegram-bot==21.*"
export BOT_TOKEN="123:ABC..."      # from @BotFather
export ADMIN_CHAT_ID="123456789"   # send /id to the bot to get yours
export STORE_URL="https://cookumber.github.io/steppers-world/"
export INVITE_CODE="STEP2026"
python bot/telegram_bot.py
```

Client flow: `/start` -> name + referral -> you get notified -> `/approve <id>` -> bot sends them the invite code and store link.

## Rotating the invite code

Anyone with a valid code can view the catalog, so rotate it whenever you want to lock people out:

1. Choose a new code (uppercase letters/digits, e.g. `SW-A7X2Q`).
2. Re-encode `catalog.js` with the new key and set `INVITE_CODE` in the bot's environment.
3. Clients already unlocked stay unlocked until their `localStorage` is cleared; to force everyone to re-enter, also rename the `sw_session` key in `app.js`.

## Updating stock / prices / photos

Edit the products list, re-encode the catalog, commit. Ask Vibe to regenerate `catalog.js` with your new list.
