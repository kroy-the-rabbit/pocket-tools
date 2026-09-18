# Pocket tools

The desktop side of a set of Analogue Pocket cores. It reads your SD card, picks
cheats for the games on it, installs and updates the cores, and files the
cartridge dumps they produce.

> **Use at your own risk. Cheats can corrupt save files.**
>
> A cheat is not a setting, it is a write into the memory of a running game. A
> code aimed at an address that means something else in your copy overwrites
> whatever is there, and games build their save data out of that same memory,
> so the damage gets written into your save at the next save point. This is
> most dangerous on a cartridge, where the save lives in the cartridge and
> nothing on the SD card is a backup of it.
>
> Back your saves up before using cheats on anything you care about, and read
> [Cartridges](#cartridges-read-this-part) before using them on one.

Three panes: the systems on the card, the games in each, and the cheats for the
selected game. Tick what you want and press **Send to Pocket**. The file next to
the ROM *is* the state, so what you see is what the handheld will do.

Game Boy and Game Boy Color also have a **Slot** column, matching **Cheat
slot 1** and **Cheat slot 2** in the core menu. Click there to give a row its
own switch; ticked rows run whenever **Cheats enabled** is on.

![The picker, with a cartridge selected and its cheats listed](docs/screenshot.png)

That is a cartridge rather than a ROM, which is why the status line is red: nine
of the ticked cheats are GameShark codes, and on a cartridge whose revision you
cannot check those are the dangerous kind. The **Applied** column says which is
which, and [Cartridges](#cartridges-read-this-part) explains why it matters.

## The set

This app runs on a computer; the cores below run on the handheld.

| | | |
|---|---|---|
| **pocket-tools** | this app | reads the card, picks cheats, installs cores, files dumps |
| [openfpga-GBC-cheats](https://github.com/kroy-the-rabbit/openfpga-GBC-cheats) | Game Boy, Game Boy Color | ROM and cartridge cheats |
| [openfpga-GBA-cheats](https://github.com/kroy-the-rabbit/openfpga-GBA-cheats) | Game Boy Advance | ROM and cartridge cheats |
| [openfpga-pcengine-cheats](https://github.com/kroy-the-rabbit/openfpga-pcengine-cheats) | PC Engine, TurboGrafx-16, PC Engine CD | HuCard and CD ISO cheats (cue + bin on SD) |
| [Sega cores](https://github.com/kroy-the-rabbit/openfpga-GG-cheats) | Game Gear, Master System, SG-1000 | separate packages; ROM cheats from SD |
| [openfpga-GameCom](https://github.com/kroy-the-rabbit/openfpga-GameCom) | Game.com | plays SD card ROMs, no cheats. Optional |
| [openfpga-carttools](https://github.com/kroy-the-rabbit/openfpga-carttools) | GB, GBC, GBA | dumps cartridges, does not play them. Optional: install it and the dump features appear |

The cheat cores add a cheat engine to somebody else's core,
and each keeps its own install notes and its own credits. CartTools is a
subtraction from one. None of them is stock, and stock Pocket cores cannot read
a cheat file, so the card needs one of these installed or nothing this app
writes has any effect.

**Cores...** in the app will fetch and install any of them onto the card for
you. It asks each repository what its latest release is rather than being told
here, so a newly tagged core appears without this list having to be edited.

## What works

| | |
|---|---|
| Picking cheats for Game Boy, Game Boy Color, Game Boy Advance, PC Engine, PC Engine CD, Game Gear, Master System | **works** |
| SG-1000 ROMs and local cheat files | **supported**, no downloadable cheat database; cheats not hardware-qualified |
| Reading your ticks and slots back off the card next time | **works** |
| Installing and updating the cores | **works** |
| Reporting which boot ROMs the card is missing | **works** |
| Fetching the libretro cheat database | **works** |
| Ejecting the card safely | **works** |
| Cheats for a physical cartridge you play | **works**, Game Boy and Game Boy Color only, and read the warning |
| Filing cartridge dumps by SHA-1 against a No-Intro DAT | **works**, and appears only with the CartTools core installed |
| Copying a filed dump back to the card | **works**, part of the same feature |
| Linux and Windows | **works**, used against a real Pocket card end to end |
| macOS | **works**, but not notarized: one command to get past Gatekeeper the first time |
| Fetching boot ROMs for you | never. They are copyrighted and that is your problem to solve |
| Shipping any of the cheat database | never. It is CC-BY-SA-4.0 and is fetched at run time |

## Versions

Versions use `0.9999.YYYYMMDD`, where the date is UTC. Release tags add `v`,
for example `v0.9999.20260913`. Each project releases independently.
The source commit and bitstream checksums are recorded in build provenance.
A published date is not reused for a different build.

## Get the app

Download a build from the
[releases page](https://github.com/kroy-the-rabbit/pocket-tools/releases), or
run it from a checkout:

```sh
make cheatdb          # optional: the cheat database as a git submodule
make gui              # or: cheatgui/run.sh
make list ARGS=zelda  # same data, printed, no window
```

Full install notes, and how to check the signature on a download, are in
[docs/INSTALL.md](docs/INSTALL.md).

Python 3.10 or newer with tkinter, if you are running from source. Everything
used is in the standard library, so the venv `run.sh` makes stays empty; it
exists so nothing is ever installed into the host Python.

## Installing a core from here

The **Pocket core** line, above the database bar, says which core the card is
carrying and whether it is the released one:

```
Pocket core: 4 installed, all up to date
Pocket core: 4 installed, 1 update available
Pocket core: not installed. Nothing written here has any effect until it is.
Pocket core: no card
```

It counts rather than lists, so the line stays the same length however many
cores you have. Which core is at which version is in **Cores...**, where there
is room for a column.

**Cores...** opens a list of every core this app writes for, with the version on
the card beside the version available, and a tick box per core. What is behind
is ticked for you; everything else is yours to choose.

A row you cannot tick says why in the column that would otherwise be blank, and
the three reasons are different things: *no release yet* is a core whose
repository is real and has not been tagged, *not released yet* is one with no
repository at all, and *offline* is you being offline. Only the last one is
fixed by trying again.

Installing writes `Cores/<id>` and the platform entries that go with the cores
you picked, and nothing else. That is enforced twice rather than promised.

An archive is refused whole, not filtered, if it names anything the core it
claims to be does not own: a path outside the card, another core's directory,
another platform's assets, `Saves`, or any directory at the root that is not
`Cores`, `Platforms` or its own `Assets`. And of what remains, only its own
`Cores/<id>` and the shared `Platforms` entries are allowed to replace anything.
A file already sitting in an asset directory is left alone, so a ROM or a boot
ROM you put there cannot be overwritten by an install even if a release started
carrying one. Each core is downloaded whole, checked, and staged on the card
before any of it is moved into place, so an install that fails or is stopped
leaves the core you already had exactly as it was. **Eject** afterwards, before
you pull the card out.

A core already at the released version is offered but not ticked. One copied
half way reads as the right version and does not run, and putting it back is the
fix, so reinstalling stays available without being suggested.

## Boot ROMs

The cheat cores load a boot ROM before they start a game and will not run
without one. Those are copyrighted: they are not in the cores, they are not in
this app, and this app will not fetch them. What it will do is tell you which of
them your card is missing, on the second line of the core bar, with **Boot
ROMs...** for the whole list and where each one goes:

| File | Goes in | Size |
|---|---|---|
| `gbc_bios.bin` | `Assets/gbc/common/` | 2304 bytes |
| `gb_bios.bin` | `Assets/gb/common/` | 256 bytes |
| `sgb_boot.bin` | `Assets/gb/common/` | 256 bytes |
| `gba_bios.bin` | `Assets/gba/common/` | 16384 bytes |
| `gamecom_bios.bin` | `Assets/gamecom/common/` | 262144 bytes, asked for only once Game.com is installed |

The PC Engine and Sega cores are not in that table because they need no
boot ROM, and neither does CartTools. A PC Engine CD needs a System Card, and the core
declares that itself: `bios_3_0_usa.pce` in `Assets/pce/common/`, or any of the
four others it names, and the app reports it missing only once the core is
installed and none of the five is there.

Dump them from your own hardware, or supply your own copies. A file of the wrong
size is reported separately from a missing one, because that is the failure that
looks like a working install and then refuses to start anything.

The list is the union of two things: what the installed core declares in its
own `data.json`, and a table in the app. Reading `data.json` means a core that
starts wanting a different file is reported correctly by a copy of the app that
predates it. The table is there because a core can be wrong about itself, and a card can be
carrying a build that is: a core that mismarks a boot ROM as optional cannot
drop it from the list this way.

## The cheat database

The app needs the libretro cheat database: the directories for the systems it
writes for, including separate Game Gear and Master System directories.
It has none on first run: press **Update** in
the bar along the bottom and it fetches one, roughly 16 MB and a minute. It
comes from
[libretro/libretro-database](https://github.com/libretro/libretro-database) and
is CC-BY-SA-4.0; none of it is shipped with this app.

That bar is also the version display. It says how many files you have and what
they are dated, and it checks upstream on startup, so you can see at a glance
whether there is anything newer:

```
cheat database: 2456 files, 2026-08-01  up to date
cheat database: 2456 files, 2026-03-14  update available: 2026-08-01
cheat database: not fetched yet, press Update
```

The comparison is against the newest upstream commit that touched those
directories, not the repository head, which moves several times a week for
systems these cores cannot run. **Update** checks first and only downloads if
there is something to download. An update that fails or is stopped leaves the
database you already had exactly as it was.

Cheat files of your own go in `~/.local/share/pocket-cheats/cht/`, outside the
database, so an update cannot lose them. They are searched first. You can also
select a file with **Change source... > Browse .cht...**.

## Ejecting

**Eject** flushes writes and unmounts the card. Writing already syncs, but a
sync is not an unmount, and a card pulled between the two can lose the write. If
something still has the card open the app says so and leaves it mounted; it does
not force anything.

---

# Cartridges: read this part

Cheats work on a real cartridge. Everything below is about what that costs you,
because the cartridge path is the one where this tool cannot check your work and
where getting it wrong has consequences a ROM does not.

**On a cartridge, identifying the right cheat file is your job, and nothing in
this tool or in the core can do it for you or tell you that you got it wrong.**

## Why the cartridge path is different

A cartridge is not a file on the card. The app never sees it, so:

* It **never appears in the game list.** You add it yourself: the **Cartridges**
  entry in the systems pane, **Add cartridge...**, then type the name and say
  which system it is for. Your cartridges are then listed under **Game Boy** and
  **Game Boy Color** headings, and **Move to...** refiles one that went in under
  the wrong heading.
* **The system is not cosmetic.** It decides which folder on the card the cheat
  file is written to, `Assets/<system>/common/Cartridges/`. Choose the wrong one
  and the core's **Load Cheats** browser will not be looking where the file is.
* **The name you type is the whole of the matching.** The picker matches cheat
  files by filename. Type `Zelda` and you will be offered files for every Zelda
  ever released on the system. Nothing reads the cartridge.
* **The Pocket will not load the file by name either.** In Play Cartridge mode
  APF does not load a slot named after slot 0, so `<name>.cht` is not picked up
  automatically. Use **Load Cheats** in the core menu to browse for it once; the
  slot remembers it for later launches. The files go in their own folder,
  `/Assets/<platform>/common/Cartridges/`, so that browser opens on your
  cartridges instead of a few hundred ROMs.

With a ROM on the card, none of this applies. The app reads the actual file,
matches it, tells you which file it picked, and you can check a Game Genie
compare byte against the ROM itself. A cartridge gives you none of that.

**Add cartridge...** currently offers Game Boy and Game Boy Color. The GBA
and Game Gear cores also support tested cartridges, with cheat files selected
through their core menus. PC Engine has no physical cartridge path.

## What goes wrong, and how

You cannot tell a cartridge's revision from the outside. The label does not say,
and two carts that look identical can hold different builds with different
memory layouts. A cheat published for one revision is aimed at an address that
means something else on another. The two kinds of code then fail in completely
different ways.

### Game Genie codes fail safely

A Game Genie code carries a **compare byte**, and the core only applies the
patch when the byte already at that address matches. On the wrong revision it
never matches, so the code loads, reads as enabled, and does nothing at all.
Disappointing, not dangerous.

### GameShark codes do not

A GameShark code is a **real write into work RAM**, made once a frame, with
nothing to check against. On the wrong revision that address holds some other
variable, and the core writes over it regardless. From there:

* **Crashes.** The byte you are overwriting may be a pointer, a counter the
  game's own logic depends on, or a state machine's state. Overwritten every
  frame, forever.
* **Corrupted saves.** This is the one worth being careful about. A game builds
  its save data out of the same work RAM the code is writing into. Corrupt the
  wrong byte and the game will happily write the result into your save at the
  next save point, and it is a real cartridge, so that is the only copy.

**There is no undo.** In Play Cartridge mode the save lives in the cartridge's
own battery-backed RAM. The core reads and writes it over the edge connector and
does not copy it to the SD card, so nothing on the card is a backup of it and a
savestate is not one either. If the save matters, dump the cartridge before you
put a GameShark code on it. This is not advice about this app, it is advice
about writing into the RAM of a game you cannot restore.

The app marks this where it can. The status line warns when a cartridge
selection contains written codes, and the **Applied** column says `written` or
`patched` for every cheat, so you can see which kind you are about to send
before you send it. It cannot tell you whether the address is right, because it
cannot see the cartridge.

## Doing it properly

1. **Name the cartridge exactly as the ROM is named**, including the region and
   revision tags: `Legend of Zelda, The - Link's Awakening DX (USA, Europe) (Rev 2)`.
   That name is what the matching has to work with, and a name without a
   revision tag matches a file for some other revision just as readily.
2. **Prefer Game Genie codes.** They fail silently instead of destructively, and
   for a cartridge whose revision you are guessing at, that is the whole
   argument.
3. **Check the compare bytes if you have a dump of that exact cartridge:**

   ```sh
   cheats/cht check "Zelda (USA) (Rev 2)" --rom /path/to/dump.gbc
   ```

   This is the only real verification available. It says which Game Genie codes
   match the ROM, and in which bank. A code that matches nothing will never
   fire; a code that matches is aimed where its author meant.
4. **Back the save up first**, if the game has one you care about.
5. **Check it took.** Tick **Show cheats** in the core menu. The Game Boy cores
   draw both slots over the picture by name, each marked ON or OFF, headed
   with the counts and with `CARTRIDGE` or `ROM FILE`. An empty overlay means
   the file never loaded, which is a different problem from a wrong code.
   Tick **Cheats enabled**, and **Cheat slot 1** or **Cheat slot 2** for a
   slot; all are off at every launch.

If a game misbehaves, untick **Cheats enabled** before assuming the cartridge
is at fault.

---

# Cartridge dumps, which are the opposite case

Everything above is about a cartridge you are *playing*. There is a second thing
also called a cartridge, and it is worth keeping the two apart because they are
opposites.

**A cartridge you play has no identity.** The Pocket is running it, no file on
the card represents it, you type its name yourself, and the app takes your word
for what it is. That is the whole reason the section above is a warning.

**A cartridge dump does have one.** The
[CartTools](https://github.com/kroy-the-rabbit/openfpga-carttools) core reads a
cartridge and writes a ROM image to the card. That is bytes, so it can be
hashed, identified, named correctly and matched to a cheat file with nothing
taken on trust.

## It follows the card

**Everything below appears when the CartTools core is on your card, and is gone
when it is not.** There is no setting to find: installing that core is the act
of asking for the feature, this app never installs it unasked, and a card
without it produces no dumps for any of this to read.

The core itself is always offered. **Cores...** lists it and reports its version
whether or not you have it, like every other core, because the place anybody
looks for a core is the core installer. What it never does is tick it for you: a
core you have not installed is not a core that has fallen behind.

With no dumper on the card, none of the surface below exists: no **Cartridge
dumps...** button, no **Cartridge dumps** category, no **Add DAT...**, no
scanning of the card for dumps and no reading of your library.

## What it is for

**Cartridge dumps...** on the card line opens that list. What it is for is the
names: the core reads a title out of a fixed header offset and sanitises it, so
Link's Awakening arrives as `ZELDA.gb`, Oracle of Seasons as
`ZELDA_DIN__AZ7E.gbc` with four bytes of manufacturer code stuck to it, and two
cartridges that title themselves the same overwrite each other. The core cannot
list a directory, so it cannot notice any of that. The app can, because it is
the only part that ever sees the bytes after they land.

It needs No-Intro's data to do it. **Add DAT...** lists the files it finds where
your browser puts downloads, says which system and flavour each one is, and has
a button that opens No-Intro's download page. Take the DAT or the Parent-Clone
DAT for each system; the DB Export is a different format and cannot be read.
Nothing is fetched for you and nothing is bundled.

Game Gear dumps use the **Sega - Game Gear** DAT. The app reads their Sega
header for a product code, revision and region hint; it contains no game title,
and its size field is not a reliable ROM capacity. Complete-file hashes decide
the identity and canonical `.gg` filename. Header hints use the first signature
at `0x1FF0`, `0x3FF0`, then `0x7FF0`, matching CartTools; conflicting headers are
reported. Import keeps the original dump and
leaves the card copy in place.

Then it is a list you work in. Tick what you want and press the button that says
what happens to it:

| Button | What it does |
|---|---|
| **Add to library** | copies the dump to your library under its real name, and keeps the core's original beside it as evidence of what was actually produced |
| **Clear from card** | deletes the card's copy, and only after comparing it byte for byte against the one in your library |
| **Cheats...** | which libretro cheat file the dump maps to, every alternative, and a way to pin a different one |
| **Ignore** | pass it over. It doubles as **Stop ignoring**, because a decision you can never take back is a trap rather than a decision |

A save the core wrote beside a dump comes into the library with it, filed
under the cartridge as `cartsaves/<name>/<date> cart.sav`. A save that arrives
later, or whose ROM you have already cleared from the card, has no dump to
travel with, so it is handled on its own three ways, all by the stem the core
gave both files: it is listed in the dumps window under its cartridge, ready
to tick; **Saves...** on a selected dump has **Read from card** for that one
cartridge; and **Import saves** on the card line files every save the card
is carrying under its imported dump in one press, says how many it kept, how
many were already in, and names any whose dump is not imported yet. Nothing
on the card is touched by any of the three, and a save is never overwritten:
two reads that differ are both kept.

The way back is **Restore saves**, beside it. It is two steps, because one
press would have to choose for you. First a list: every dump that has a read,
the read that would be written, and what the card holds beside that dump's
ROM now. Rows with no save on the card are ticked to start with; rows where
the Pocket has already written one are listed unticked with both sizes,
since that save is what the game last saw. **Tick missing** is that safe set,
**Tick all** is the whole library over the whole card, for a card being
rebuilt on purpose, and any row can be ticked by hand. Then **Restore
ticked** writes them to `Saves/cartdumps/<system>/<name>.sav`, asking once
more, by name, before it writes over anything the Pocket wrote. A forced
write ignores the size on the card: the Pocket pads a GBA read out to its own
slot, so a size that differs there is the same game as the Pocket keeps it.
**Saves...** on the one dump is still where a particular older read is
chosen.

Nothing is written for a row you did not tick, and identification is by SHA-1
against the DAT rather than by the filename or the extension. That matters more
than it looks: the core tells Game Boy from Game Boy Color using the CGB flag in
the header, and No-Intro's split between those two systems is an editorial
judgement rather than a header bit. Pokemon Yellow is colour-enhanced and lives
in the Game Boy set; Pokemon Gold is Game Boy compatible and lives in the Game
Boy Color one. The hash is the only thing that gets both right.

**Your library lives on your computer, not on the card**, and you choose where.
Keeping the card copy is never required, but nothing is deleted from it until
the replacement exists and has been compared byte for byte, and the comparison
is made again immediately before the delete, so a card swapped in between
refuses instead of losing a file.

## Getting a dump back onto the card

Filing a dump copies it **off** the card, which left it somewhere the rest of
the app could not see: the cheats it had just been matched to had nothing to be
attached to. **Cartridge dumps** in the systems pane is the way back. It is its
own category rather than a heading under **Cartridges**, because the two are
opposites and filing them together would say they were alike.

It lists everything in your library, grouped by system. **A dimmed row is one
that is not on the card**; a normal one is already there. Select a dimmed row
and press **Copy to card**, and the ROM is written to
`Assets/cartdumps/<system>/` under its real No-Intro name, which is what makes
the cheat matcher find the right file without being asked. **Send to Pocket**
then writes its cheats into the same folder, beside the ROM, like any other.

Your dumps go in one place of their own rather than loose among the hundreds of
ROMs already in `common/`, where the only thing marking them as yours would be
their date. It sits at the top of `Assets/` because the Pocket's file browser is
rooted there, and **Back** at the top of the list walks up to it, and it filters
by what the core can load, so all three cheat cores reach the same `cartdumps`
and each sees only its own systems inside.

The trade is that a copied-back dump is **not** listed under its own system in
this app, because that list is built by walking `Assets/<system>/`. It is listed
under **Cartridge dumps**, which is where you went looking for it.

Game Boy, Game Boy Color and Game Boy Advance all dump. This is a different
thing from the cartridge *play* support above, which is Game Boy and Game Boy
Color only.

---

# PC Engine / TurboGrafx-16

The core is released and verified working, so a file written for a PC Engine
game takes effect like any other, and the overlay names the enabled cheats over
the picture the same way the Game Boy cores do.

**The codes are read, not carried.** Every published PC Engine cheat is a RAM
poke, and this app decodes all 397 files in the libretro directory, both of the
two shapes they come in. What you tick is what gets written, in the same form
the database already uses. [docs/CHEATGUI.md](docs/CHEATGUI.md) has the two
shapes and why running either through the Game Boy parser produces confident
nonsense.

**The store holds 32 codes and this app does not show you how full it is.**
`MAX_CODES` is 32 in the core's loader and poker, and the loader stops
committing at it. A meter is buildable and is not built, so a selection over 32
codes is truncated on the handheld without a word from here. Until it exists,
count them yourself on a long list.

## SuperGrafx is the price of the cheat engine

`.sgx` files are not listed, and that is a trade rather than a gap. The cheat
engine is built out of the room SuperGrafx was using: the fork sets `SGX_EN` to
0, which frees the second VDC, its VRAM and the VPC, and the design lands near
50 % logic and block RAM as a result. A SuperGrafx ROM will not run correctly on
a core that no longer has the hardware, so offering to write cheats for one
would be a lie.

Nothing is lost by keeping both. agg23's core installs beside this one and
plays SuperGrafx; this one plays everything else and applies cheats. The same is
true of the libretro SuperGrafx directory, which is deliberately not mapped.

## PC Engine CD

- A disc is a `.cue` with its `.bin`, in `Assets/pce/`.
- Listed as **PC Engine CD**, a separate cheat directory.
- Cheat file: `<name>.cue.cht`.

## Cartridges

Not supported. The Pocket's TurboGrafx adapter exists, but this core has no
cartridge path, so cheats here are for ROMs on the card.

---

# Game Boy Advance

The desktop game list prepares cheats for SD ROMs. The core also plays
physical cartridges, including the EverDrive GBA Mini with **ROM Timing**
set to **Slow** for boot. Gameplay, cheats and saves are confirmed there.
For cartridge play, select a matching cheat file through the core's
**Cheats** slot. The desktop **Add cartridge...** list currently covers
GB/GBC only. See the core's
[cartridge guide](https://github.com/kroy-the-rabbit/openfpga-GBA-cheats/blob/main/docs/CARTRIDGE.md)
for timing profiles and flash-cart limits.

- **Two files per game:** `Game.gba.cht`, the cheats and their names, and
  `Game.gba.chtbin`, the same cheats packed. GBA release `v0.9999.20260913` reads
  either; only `.cht` gives the overlay names. The older `v0.9999` reads only
  `.chtbin`. Remove cheats with the app, or delete both files.
- **Decoded:** CodeBreaker and GameShark v1/v2. Undecodable codes are dropped;
  the row stays, greyed.
- **ROM codes:** a CodeBreaker write into ROM shows as `patched`. Works on the
  `v0.9999.20260913` release. Its ROM-patch table holds sixteen entries.
- **Encrypted codes do not work:** GameShark v3, Action Replay v3, CodeBreaker
  after a `9` line. They are rejected by address plausibility.
- **Store:** 32 entries. A conditional code spends two.

---

# Game Gear, Master System and SG-1000

[openfpga-GG-cheats](https://github.com/kroy-the-rabbit/openfpga-GG-cheats)
provides three independent packages. **Cores...** lists each one and offers
installation when its ZIP is present in the repository's release. A release
containing only Game Gear does not make the other packages available.
Locally installed builds are recognized too. None needs a BIOS.

| Core | ROM directory | Cheat file beside the ROM |
|---|---|---|
| `kroy.GG` | `Assets/gg/common/` | `Game.gg.cht` |
| `kroy.SMS` | `Assets/sms/common/` | `Game.sms.cht` |
| `kroy.SG1000` | `Assets/sg1000/common/` | `Game.sg.cht` |

- **One file:** the `.cht`. The cores read text and draw the names.
- **Game Genie** `XXX-XXX-XXX`, or `XXX-XXX` without a compare: ROM read
  override, `patched`.
- **Pro Action Replay** `00AA-AADD`: work RAM write, `written`.
- **Skipped:** codes with `X` or `?`, pokes outside C000-DFFF, fields mixing
  both kinds. The row stays, greyed.
- **Store:** 32 codes across both kinds.
- **Game Gear and Master System** each search their own libretro directory.
  The decoder is shared; cheats are matched to the selected system.
- **SG-1000** has no libretro cheat directory. Games still appear, and existing
  `.sg.cht` files are read back. Use **Change source... > Browse .cht...** for
  a local file, even without a downloaded database. SG-1000 cheats have not
  been qualified on hardware.

The shared decoder follows the core's `gg2bin.py` and `ggcht.py`. Game Gear
and Master System cheats and the named overlay are confirmed on the Pocket.
The desktop game list covers SD ROMs. The Game Gear core also
supports a limited set of cartridges through Analogue's Game Gear adapter;
check the core's release notes for availability and tested cartridges.
That mode copies the ROM into memory. **Cartridge saves are not working:**
nothing is written back to the cartridge and no Pocket SD save is kept in
Play Cartridge mode. It has no desktop cartridge-list entry yet. Save states,
sleep and FM sound are core features with controls on the Pocket.

---

# Game.com

- Optional core in **Cores...**. No cheats, not listed as a system.
- Not mentioned anywhere, BIOS included, until it is installed.

## What it shows

Each cheat says how the core applies it, because the two ways do not behave the
same. A GameShark code is written into RAM once a frame; a Game Genie code
overrides the CPU's read, which is what a ROM patch needs. The cores' own
`docs/CHEATS.md` has the detail.

That distinction is what the cartridge section above turns on, and it is worth
knowing for ROMs too: a written cheat puts the value where the game finds it by
any route, so the game's own logic still sees it and can clamp it.

---

## Why this is not in a core repository

Each core lives in its own repository, and some of them may be PR'd upstream. A
desktop app that reads SD cards has no business in that diff. This app and the
Game Boy core share a cheat file parser; see [cheats/README.md](cheats/README.md)
for how that copy is kept honest.

## Documentation

| | |
|---|---|
| [docs/CHEATGUI.md](docs/CHEATGUI.md) | the full guide, including the PC Engine and Sega code shapes |
| [docs/INSTALL.md](docs/INSTALL.md) | install notes and how to check a download's signature |
| [docs/RELEASING.md](docs/RELEASING.md) | releasing, signing, and the state of macOS notarization |
| [cheats/README.md](cheats/README.md) | the parsers copied from the cores, and how they are kept in step |

## Development

```sh
make test          # parser self-test and the GUI tests
make dist          # build the binary for this platform
make sync-check    # are the copied parsers still in step with the cores?
```

## Credits

This app is original work that writes cheat files for other people's cores.
It fetches the libretro cheat database at runtime and follows SameBoy's
Game Genie decoding algorithm. Core code is not bundled in the app.

| | |
|---|---|
| [budude2/openfpga-GBC](https://github.com/budude2/openfpga-GBC) | the Pocket Game Boy and Game Boy Color core this was written for |
| [Gameboy_MiSTer](https://github.com/MiSTer-devel/Gameboy_MiSTer) | which that is a port of, carrying Till Harbaum's 2015 copyright and later contributors' |
| [agg23/openfpga-pcengine](https://github.com/agg23/openfpga-pcengine) | the Pocket PC Engine core the cheat fork starts from, GPL-2.0 |
| [vanfanel/openfpga-pcengine](https://github.com/vanfanel/openfpga-pcengine) | fixes merged into that port before the cheat fork was taken |
| [TurboGrafx16_MiSTer](https://github.com/MiSTer-devel/TurboGrafx16_MiSTer) | which that is a port of, by srg320 and greyrogue |
| [Torlus/FPGAPCE](https://github.com/Torlus/FPGAPCE) | Gregory Estrade's original, released into the public domain |
| [mincer-ray/openfpga-GBA](https://github.com/mincer-ray/openfpga-GBA) | the Pocket Game Boy Advance core, GPL-2.0 |
| [GBA_MiSTer](https://github.com/MiSTer-devel/GBA_MiSTer) | which that is a port of, GPL-2.0 |
| [SMS_MiSTer](https://github.com/MiSTer-devel/SMS_MiSTer) | which the Game Gear core is ported from |
| [Genesis Plus GX](https://github.com/ekeeke/Genesis-Plus-GX) | `decode_cheat()`, the reference the Game Gear Game Genie decode was checked against |
| [GameCom_MiSTer](https://github.com/MiSTer-devel/GameCom_MiSTer) | the Game.com core, by Jamie Blanks (kitrinx) and contributors |
| [Rai/openfpga-GBA](https://github.com/Rai/openfpga-GBA) | the cartridge-support branch CartTools was cut down from |
| [SameBoy](https://github.com/LIJI32/SameBoy) | `Core/cheats.c`, the reference the Game Genie decoder follows. Expat (MIT) license, copyright Lior Halphon |
| [libretro/libretro-database](https://github.com/libretro/libretro-database) | the cheat files themselves |
| [No-Intro](https://no-intro.org/) | the reference data a cartridge dump is identified against |
| [Analogue openFPGA](https://www.analogue.co/developer) | the Pocket framework the cores are built on |

## Trademarks

Not affiliated with, authorised by or endorsed by Analogue, Inc. "Analogue",
"Pocket" and "openFPGA" are theirs. They are used here only to say which
hardware this software is for, which is the one thing a name like that can
honestly do.

## License

This app is GPL-3.0-or-later. The full text is in [LICENSE](LICENSE), and every
source file carries an SPDX header saying the same.

`cheats/chtparse.py` and `cheats/ggdecode.py` are copies, kept byte identical,
of the reference parser from
[openfpga-GBC-cheats](https://github.com/kroy-the-rabbit/openfpga-GBC-cheats),
which is GPL-3.0-or-later as part of that core; this app is built around them.
The Game Genie decoding in `ggdecode.py` follows the algorithm in SameBoy's
`Core/cheats.c` rather than copying its code. SameBoy is under the Expat (MIT)
license, copyright Lior Halphon.

`cheats/gbacht.py` and `cheats/cht2bin.py` are copies from the Game Boy Advance
core, GPL-3.0-or-later. `cheats/ggcht.py` and `cheats/gg2bin.py` are copies
from the Game Gear core, GPL-2.0-or-later, used here under GPL-3.0-or-later.

**The cheat database is not distributed here.**
[libretro/libretro-database](https://github.com/libretro/libretro-database) is
licensed **CC-BY-SA-4.0**, and no part of it is in this repository or in any
release of this app: it is fetched from upstream at run time, into your own data
directory. A cheat file this app writes to your card is a selection taken from
those files, so if you pass one on, CC-BY-SA-4.0 is the license it came under
and attribution and share-alike are what it asks for.

The Pocket cores are separate works under their own terms: per-file notices for
the Game Boy one, GPL-2.0 for the PC Engine, Game Boy Advance and CartTools
ones, over an original that its author put in the public domain. Nothing from
any of them is included here.

[Engineering history](https://github.com/kroy-the-rabbit/pocket-engineering/blob/main/pocket-tools/README.md) (private).
