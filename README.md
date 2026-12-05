# 🎄 North Pole Connect

**A Christmas dashboard for your family, run entirely on your own computer.**

Your elves on the shelf report to Santa every day. The children see how their presents are
coming along in the workshop, read letters from Santa, write back to him, and find out where
the elves have been hiding.

Nothing leaves your house. There is no account to make, no cloud, no subscription, and nobody
else can see your children's names or photographs.

---

## It works differently for big kids and little ones

This is the bit people like most. You tell it who lives in your house and how old they are,
and each child gets a screen built for them.

| | **Big kids** (can read) | **Little kids** (can't yet) |
|---|---|---|
| How good they've been | A percentage meter | Five big gold stars |
| How they're feeling | "82%" | A giant smiley face |
| Bedtime and bath | A tick and a day-streak count | Big picture tiles |
| Today's challenge | A full sentence | Three words and a picture |
| Writing to Santa | Types a letter | Taps a picture to send |

A three-year-old gets something they can actually use, at the same time as their big sister
gets meters and streaks. You can switch any child between the two at any time.

---

## Getting it running

You need **Docker Desktop**. It's free, it's what actually runs the app, and you only install
it once.

### 1. Install Docker Desktop

Go to **<https://www.docker.com/products/docker-desktop/>**, download it for your computer,
install it, and **open it once**. Wait for the little whale icon to stop animating.

### 2. Download this project

Click the green **Code** button at the top of this page → **Download ZIP**.
Unzip it somewhere you'll find again, like your Desktop.

### 3. Start it

| Your computer | What to double-click |
|---|---|
| **Mac** | `Start North Pole.command` |
| **Windows** | `Start North Pole.bat` |
| **Linux** | `start.sh` |

A black window opens and tells you what's happening. **The first time takes a minute or two**
while it builds — after that it's a few seconds. When it's ready it opens your browser at
**<http://localhost:8080>**.

> **Mac users:** the first time, macOS may say the file "cannot be opened because it is from an
> unidentified developer". Right-click the file → **Open** → **Open**. You only do this once.

### 4. Fill in your family

A welcome page asks for your children's names and ages, whether each is a big kid or a little
kid, what your elves are called, and a password for the grown-ups' page. That's it.

---

## Using it every day

There are four pages, linked by the buttons along the bottom.

- **🎄 Dashboard** — the main screen. Countdown to Christmas, today's Advent day, the workshop,
  each child's report, where the elves are, and today's challenge.
- **✉️ Write to Santa** — the children send messages. Replies appear after a delay you choose,
  so it feels posted rather than instant.
- **🧝 Elf Log** — every hiding place you've recorded, with photos. By Christmas it's a lovely
  scroll of the whole month.
- **⚙️ Elf Control** — the password-protected page where you, secretly, are Santa.

### What you do each morning (about a minute)

1. Open **Elf Control**.
2. Slide each child's **Nice-o-Meter** and **Good Listening** to where they've earned it.
3. Tick off bedtime, bath, tidy room and helping.
4. Say where each elf is hiding, and upload a photo if you took one.

Everything else runs itself.

### Things that run themselves

- **Santa writes 25 letters**, one a day through December. They're already written, and they
  use your children's and elves' real names.
- **24 daily challenges**, one per Advent day, each written twice — once for big kids and once
  for little ones.
- **The countdown, Advent day and workshop progress** all keep themselves up to date.

You can rewrite every letter and challenge from the Elf Control page. Use `{kids}`, `{big}`,
`{little}`, `{elves}`, `{elf1}` and `{elf2}` in your own text and they fill in your real names.

---

## Looking at it on a phone or tablet

While it's running, any device on your home wi-fi can open it. The start window prints the
address — something like `http://192.168.1.42:8080`. It's designed to work on a phone as well
as a big screen.

---

## Your data

Everything lives in the **`data`** folder next to the start script:

```
data/
├── northpole.db        your family's information
├── uploads/            the elf photos you upload
└── backups/            a copy of the database, made daily, 14 days kept
```

**To back it up, copy that folder.** That's all there is to it.

Photos are shrunk and have their **location data stripped**, so a photo taken on your phone
doesn't carry your home's GPS coordinates.

---

## Changing the port or your timezone

Rename `.env.example` to `.env` and edit it:

```
PORT=8080
TZ=Europe/London
```

The timezone matters: it decides when "today" rolls over and keeps the countdown honest.
Then stop and start it again.

---

## Stopping it

Double-click **`Stop North Pole`**. Nothing is deleted — your `data` folder stays exactly
as it is. Start it again whenever you like.

It restarts automatically when you turn your computer on, as long as Docker Desktop is running.

---

## If something goes wrong

**"Docker is not installed"** — install Docker Desktop, open it once, wait for the whale icon
to settle, then try again.

**"Docker is installed but not running"** — open Docker Desktop and wait for it to finish
starting.

**The page won't load** — give it another minute the first time; it's building. If it still
won't, open a terminal in the folder and run `docker compose logs` to see what it says.

**I've forgotten the grown-ups' password** — stop it, delete `data/northpole.db`, and start
again. You'll get the welcome page back. *This erases everything else too*, so copy the file
somewhere first if you want to keep the elf log.

**Port 8080 is already in use** — change `PORT` in `.env` to something like `8099`.

---

## A note on safety

This is built to run **on your home network only**. It has no encryption and only one password.
Don't put it on the open internet.

If you want to reach it from outside your house, use something like Tailscale rather than
forwarding a port on your router.

---

## Licence

MIT — do what you like with it. Made for two small boys who were, on balance, quite good.
