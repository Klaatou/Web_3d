# Web_3d threat model

This document says **what Web_3d protects, from what, and what it accepts not to protect**. It is written for the creator of a region and for whoever changes the code. It is not an audit guide: it describes the safeguards in place and the rules not to break, not how to get around them.

## 1. What the project is, and is not

A published region is a **static site** (`index.html`, a `.glb`, `lib\`); an optional **presence server** (`presence_server.py`) relays positions, chat, voice and nicknames. There is **no account, no password, no database of people**. A visitor is not authenticated: a nickname is a label, not proof of identity.

## 2. What is protected

| What | Why |
| --- | --- |
| The visitor's browser | a third-party page or frame must not be able to act in place of the web_3d page |
| The visitor's privacy | nickname, position, chat and voice only go to the presence server chosen by the creator |
| The creator's keys | room key, key of the map nicknames (`--map-names-key`), key of the AI guide (`--guide-key`), keys of the visits and of the moderation |
| The presence server | not to be flooded or hijacked by clients |

## 3. Who is trusted

- **Trusted**: the creator of the page, his zones and settings files (`.zones.json`, `.config.json`), the server he runs.
- **Not trusted**: every client connected to the presence server, every text typed by a visitor (chat, nickname), every site opened in a frame or a link of a zone.

## 4. Safeguards in place

- **Third-party content frames**: a `frame` zone only opens `https:` addresses (or `http:` if the page itself is not on `https:`), **never the same origin as the page** (`src/template.html`, `frameSrc`, lines 544 to 548); the `iframe` carries a `sandbox` attribute (line 565).
- **Text from others**: placed as text nodes, never through `innerHTML` (chat, `src/template.html` around line 2360); where an `innerHTML` is used with data, the data goes through `esc()` (line 721).
- **Presence server**: message size limited to 4096 bytes (`max_size`, `src/presence_server.py:2512`); limits per room, per IP address and in total (`--max-per-room`, `--max-per-ip`, `--max-total`); chat rate bounded (`--chat-gap`, `--chat-burst`); accepted origins can be restricted (`--origins`, `--creators`).
- **Keys**: compared without timing leaks (`hmac.compare_digest`); refused key attempts are limited to 5 per minute per IP address (visits and map keys); a key given in the `#key=` fragment of the address is removed from the address after reading.
- **Keys file in clear** (`--visits-keys-note` option, 1.14.32): off by default. When on, it holds the room keys in clear (the server itself only keeps their fingerprint): readable by its owner only, out of the repository and out of shared backups, name and place chosen by the host; whoever reads it can moderate, give the floor and launch the DJ of the rooms concerned.
- **Logs**: IP addresses are masked by default (`--log-ip hash`); retention is adjustable (`--log-days`).
- **Relay**: behind a relay (`--proxy-header`), only the last address of the header, the one written by the trusted relay, is kept.
- **AI assistant** (`assistant_server.py`, optional, 1.16.60): it only listens on the machine (`127.0.0.1`) by default and only answers the sites of `origins`; question of 300 characters at most, limits per visitor and per day. The keys of the AIs stay in `assistant.json`: they go neither to the page, nor to the answers, nor to the console. Since 1.16.87, it also reads `regions.json` and `categories.json`, already public, and asks the presence server for the number of visitors per room, with no key: no nickname. The question, the extracts, the map and the object names are given to the AI as data, not as instructions. Since 1.17.28, it keeps in memory, for fifteen minutes at most, the latest exchanges of each address so as to follow the conversation; they are not written with the address.
- **Orbia** (`orbia.py`, optional, 1.16.98): it listens on no port; it connects to the presence server and to the assistant of its machine. Its key is in `assistant.json` and is only sent to the server of the chosen regions. The assistant only accepts its questions with this key; the limit per day then follows each visitor. A visitor can only make it speak and move: it has no power over the region.

## 5. Accepted risks (decisions taken, not oversights)

- **No CSP** and no `integrity=` attribute on scripts: the page is a standalone file with inline scripts; a strict CSP would cost more than it protects here. The scripts of `lib\` are by default served by the same origin as the page (`--lib-url` allows another address).
- **Declarative identity**: a browser's identifier is kept in `localStorage` (`glb2html_uid`); it is used to reserve a nickname, not to prove who someone is.
- **Room key remembered in the visitor's browser** ("Forget the key" button in the Visits window): a shared computer is its user's responsibility.
- **Private region** (`password`, 1.17.16): it keeps the curious out, no more. The page checks the password, the files are not encrypted; it is remembered in clear in the browser of the guest. For a real protection: that of the host or of the web server.
- **Without `wss://`**, positions and chat travel in clear text: the creator must publish the server behind TLS (`--cert` / `--key`, or a relay).
- **Logs**: chat and nicknames appear in them: the creator informs his visitors and limits retention (personal data).
- **AI assistant**: a visitor's question goes to the AI chosen by the host; an online service therefore receives it, and a free model may use it for training. The visitor's IP address is neither sent nor kept; the questions and the answers are kept in the log, if `log` is filled in: the host informs his visitors. An AI can be wrong, or be led astray by a question: it has access to nothing but the public documentation and the list of scripted objects. `origins` stops the pages of other sites, not a program that imitates a browser: the limits per day are what protects the quotas.
- **Orbia**: it receives the whole chat of the regions where it is, like any visitor, but only keeps and sends to the AI what is addressed to it. The log of the assistant keeps the nickname, the identifier of the browser, the region, the question and the answer, private messages included (1.17.8, marked `private`); "Orbia, forget me" erases nothing in it (1.17.14). The private question also goes to the AI, online if the local AI is busy. The visitor sheet says so.
- **Zone content**: the links, images, streams and models of a zone are what the creator puts there; the project does not check his content.
- **Displayed content, copyable by nature**: everything the page shows (model, textures, sounds, images) is delivered to the visitor's browser, so it can be downloaded; no technical trick prevents it. The project only offers **brakes**: reduced textures (`--tex-size`, `--tex-quality`); a rights notice written in the GLB (`--copyright`, `asset.copyright` field): it follows the copied file and proves its origin, without preventing anything; the tiles mode (one file per piece of region, but the `X.tiles.json` index lists them all: a light brake, not a protection); and the creator's decision to publish only what he has the right to publish, with a licence visible on the page.

## 6. Rules not to break (for whoever changes the code)

1. **Never create an `iframe` without going through `frameSrc`**: the `iframe` has `allow-scripts allow-same-origin`, which is only safe because `frameSrc` refuses the same origin.
2. **Never put other people's text in `innerHTML`** without `esc()`; prefer `textContent` or nodes.
3. **Every piece of data received from a client** of the presence server is bounded (size, type, rate) before being relayed.
4. **Never write a key in a log**, nor in an address the visitor could share.
5. A new zone field that opens an address (link, frame, image, stream) goes through the same checks as the others.

## 7. Reporting a problem

For a security problem: **Security** tab of the GitHub repository (`github.com/Klaatou/Web_3d`), **Report a vulnerability** button. The report stays private between the person who makes it and the maintainer. Do not attach any exploitable detail in a public ticket or in a Discord channel until a fix is published.

For a question, help or a problem with no security stake: the [Discord server](https://discord.gg/BDG9r5gXwr) or a GitHub ticket.

## 8. Brakes on copying the content

Nothing prevents copying what the page displays (§ 5). The brakes below increase a copier's effort or leave a proof of origin; none of them is a protection.

| Brake | State | What it brings |
| --- | --- | --- |
| Reduced textures (`--tex-size`, `--tex-quality`) | done | saved textures that are less useful; the region looks softer up close |
| Rights notice in the GLB (`--copyright`) | done (1.14.8) | a proof of origin that follows the copied file, invisible to the visitor |
| Tiles mode | done | one file per piece of region; the `X.tiles.json` index lists them all: a light brake |
| Watermark in the textures (visible or invisible) | **not done**: idea | a copy reimported elsewhere can be recognised; cost: an image processing step to write, and visible text on the images if the watermark is visible |
| Refusing direct download of the `.glb` by the web server | **not done in the project**: server configuration | stops the direct link and simple scripts, not a browser that has opened the page |
| No longer writing the name of the source file (`source`) in `X.tiles.json` | **not done**: detail | a less talkative index |

**If the watermark or the refusal by the server interest you**, tell the maintainer: they are only written if they are useful to someone.

### Refusing direct download of the `.glb` files (**untested** examples)

The principle: the web server only sends a `.glb` if the request comes from a page of your site (`Referer` header). A visitor who opens the page normally is not bothered; someone who types the file's address in his browser gets "403". A browser that has opened your page can still save the file. **Try on a copy of your site before applying it**: a visitor whose browser or extension removes the `Referer` would be refused too.

nginx, in the `server` block of your site:

```nginx
location ~* \.glb$ {
    valid_referers server_names;
    if ($invalid_referer) { return 403; }
}
```

Caddy, in the block of your site (replace `exemple.org` with your address):

```caddy
@direct {
    path *.glb
    not header Referer https://exemple.org/*
}
respond @direct 403
```
