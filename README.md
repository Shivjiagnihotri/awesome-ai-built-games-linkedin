# Awesome AI-Built Games Shared on LinkedIn

A curated list of playable browser games built with AI tools (Claude, Cursor, v0, Lovable, Replit, ChatGPT, and Gemini) and shared by creators on LinkedIn.

> **Note:** Because LinkedIn limits automated scraping and search indexing of live feeds, this repository uses an automated daily discovery & verification pipeline to expand the list from publicly indexed LinkedIn posts—no fabricated or placeholder links are included. Every URL is verified live before being added. Contributions and pull requests to expand this list toward 100–1,000+ games are welcome!

## Playable Games Directory

<!-- GAMES_TABLE_START -->
| # | Creator | Game | Playable URL |
| :--- | :--- | :--- | :--- |
| 1 | Jeremiah Daws | Grand Theft Nacho | [https://grand-theft-nacho.vercel.app](https://grand-theft-nacho.vercel.app) |
| 2 | Ralph White | Bedroom Brawls | [https://bedroon-brawls.tech-cafe-an-1590.chatgpt.site](https://bedroon-brawls.tech-cafe-an-1590.chatgpt.site) |
| 3 | Ralph White | Shred Rivals | [https://shred-rivals-skate.tech-cafe-an-1590.chatgpt.site](https://shred-rivals-skate.tech-cafe-an-1590.chatgpt.site) |
| 4 | Ralph White | Doodle Duel | [https://doodle-duel.tech-cafe-an-1590.chatgpt.site](https://doodle-duel.tech-cafe-an-1590.chatgpt.site) |
| 5 | Ralph White | Turbo Trails World Tour | [https://turbo-trails-world-tour.tech-cafe-an-1590.chatgpt.site](https://turbo-trails-world-tour.tech-cafe-an-1590.chatgpt.site) |
| 6 | Ralph White | Jellybean Knockout | [https://jellybean-knockout.tech-cafe-an-1590.chatgpt.site](https://jellybean-knockout.tech-cafe-an-1590.chatgpt.site) |
| 7 | Ralph White | MathQuest: The Numberlands | [https://mathquest-the-numberlands.tech-cafe-an-1590.chatgpt.site](https://mathquest-the-numberlands.tech-cafe-an-1590.chatgpt.site) |
| 8 | Jeremiah Stewart | Bike Warz | [https://bikewarz.netlify.app](https://bikewarz.netlify.app) |
| 9 | Pavneet Grewal | Siege | [https://seige.vercel.app](https://seige.vercel.app) |
| 10 | Paul Weng | DK Phonics | [https://dk-phonics-card-game.vercel.app](https://dk-phonics-card-game.vercel.app) |
| 11 | Chand Malu | PlayHub Games (26 Games) | [https://playhubgames.ai](https://playhubgames.ai) |
| 12 | Josh Lannin | Reveal Haven | [https://revealhaven.com](https://revealhaven.com) |
| 13 | Tanvi Shah | Space Shooter | [https://space-shooter-game-mu.vercel.app](https://space-shooter-game-mu.vercel.app) |
| 14 | Rana Harshraj Singh & Ankush Nag | MathVox | [https://lnkd.in/gVkV4UnJ](https://lnkd.in/gVkV4UnJ) |
| 15 | Shincy C B | Egg-Catcher Mini Game | [https://lnkd.in/gffntr8V](https://lnkd.in/gffntr8V) |
| 16 | Amichay Even Chen | Startup Game (S4S) | [https://s4s-game.vercel.app](https://s4s-game.vercel.app) |
| 17 | Pranav Mailarpawar | KrashKarts | [https://krash-karts.vercel.app](https://krash-karts.vercel.app) |
| 18 | Guillermo Rauch | Infinite AI Chess | [https://v0-chess-match.vercel.app](https://v0-chess-match.vercel.app) |
| 19 | Madison McIlwain | 4P Mahjong AI Arena | [https://mahjong-ai-arena.vercel.app/game](https://mahjong-ai-arena.vercel.app/game) |
| 20 | Janardan Kartikeya Agnihotram | Project DROP | [https://npw-game.netlify.app](https://npw-game.netlify.app) |
| 21 | Preety Rao | DROP (Timing Game) | [https://lnkd.in/gXp2HC6b](https://lnkd.in/gXp2HC6b) |
| 22 | Bhavesh Ram G V | Runner Game | [https://lnkd.in/grh4XJ_Z](https://lnkd.in/grh4XJ_Z) |
| 23 | Eric Lam (lamshiuchingeric) | Infinite Elevator | [https://lnkd.in/ggd9u9Ev](https://lnkd.in/ggd9u9Ev) |
| 24 | Eric Lam (lamshiuchingeric) | Tanks! | [https://lnkd.in/gq7EbftF](https://lnkd.in/gq7EbftF) |
| 25 | Eric Lam (lamshiuchingeric) | Monochrome Rush | [https://lnkd.in/em6KhTQ2](https://lnkd.in/em6KhTQ2) |
| 26 | Atul Kamath | 3D Driving Game | [https://lnkd.in/eN_AcuQS](https://lnkd.in/eN_AcuQS) |
| 27 | Venkatesh Yarramsetti | 3D Tesla Racing Game | [https://tesla-ride.vercel.app](https://tesla-ride.vercel.app) |
| 28 | Anmol Agarwal | THWIP (Web-Swinging Game) | [https://ianmolagarwal.github.io/thwip/](https://ianmolagarwal.github.io/thwip/) |
| 29 | Peter Yang | 3D Plane Simulator / UFO Defense | [https://petergyang.github.io/plane-simulator/](https://petergyang.github.io/plane-simulator/) |
| 30 | Prahllad Roy | LAST STAND — Tactical Arena | [https://royprahllad3-glitch.github.io](https://royprahllad3-glitch.github.io) |
| 31 | Sam Yap | Tofu Run | [https://tofu-run99.vercel.app](https://tofu-run99.vercel.app) |
<!-- GAMES_TABLE_END -->

## How It Works

1. A daily GitHub Actions workflow runs [`scripts/update_games.py`](scripts/update_games.py).
2. The script queries search APIs for publicly indexed LinkedIn posts sharing AI-built browser games.
3. Extracted URLs are resolved (including `lnkd.in` shortlinks), filtered against non-game domains, health-checked via HTTP `HEAD`/`GET`, and deduplicated against [`data/games.json`](data/games.json).
4. Verified entries are appended to `data/games.json` and the table above is deterministically regenerated.

## Contributing

Found another AI-built game shared on LinkedIn? Feel free to open a Pull Request with the **Creator Name**, **Game Title**, and **Live Playable URL** (or add an entry to `data/games.json` and run `python scripts/update_games.py --render-only`).
