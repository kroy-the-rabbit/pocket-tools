# SPDX-License-Identifier: GPL-3.0-or-later
"""The per-game view the UI edits: cheat-database cheats plus what is installed.

A cheat file on the card may hold cheats that are not in the matched libretro
entry, because it was hand-written, taken from another source, or matched to a
different file last time. Those are shown too, already ticked, so that saving a
selection can never quietly discard cheats the user put there.

Game Boy and Game Boy Color have two menu-switched slots ahead of the ticks:
an entry there is in a slot, ticked, or off.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

import cheatfile
import match
import library
import prefs
import say
import writer


@dataclass
class Entry:
    group: object            # chtparse.Group, or cheatfile.OpaqueGroup
    enabled: bool
    in_library: bool         # False = only present in the installed file
    platform: str = "gbc"    # decides whether the codes can be read at all
    slot: int = 0            # 1 or 2 on a slotted system; 0 = ticked or off
    origin: str = ""         # where a cheat outside the source came from

    @property
    def desc(self) -> str:
        return self.group.desc or "(no description)"

    @property
    def codes(self) -> str:
        return "+".join(c.raw for c in self.group.codes)

    @property
    def summary(self) -> str:
        """What the codes do, or failing that, what they say.

        For a system whose codes we cannot read there is nothing to summarise,
        so the codes themselves are shown. That is more use than a decoded
        address would be anyway, since it is the thing you would compare
        against wherever you found the cheat.
        """
        if not cheatfile.decoded(self.platform):
            return self.codes
        return " ".join(f"{c.address:04X}={c.value:02X}" for c in self.group.codes)

    @property
    def placeholder(self) -> bool:
        """Nothing usable: the libretro entry was a XX-style modifier.

        Only decodable systems can tell. Elsewhere a cheat is unusable only if
        it carried no code text at all, which parse_opaque already drops.
        """
        return not self.group.codes

    @property
    def applied(self) -> str:
        """How the core makes this cheat take effect, for the whole group.

        The two mechanisms behave differently enough to be worth showing. A
        written cheat puts the value where the game finds it by any route; an
        overridden read only satisfies reads the core can see, so a DMA copy or
        a cached value misses it.
        """
        if len(cheatfile.mechanisms(self.platform)) < 2:
            # One mechanism, or none we can name. A column carrying the same
            # word in every row says nothing, and on PC Engine every published
            # cheat is a RAM poke. The UI states that once, above the list.
            return ""
        kinds = {cheatfile.applied_by(c, self.platform) for c in self.group.codes}
        if not kinds:
            return ""
        if kinds == {"poke"}:
            return "written"
        if kinds == {"patch"}:
            return "patched"
        return "mixed"


@dataclass
class GameView:
    game: object             # card.Game
    source: str | None       # first cheat file the entries came from
    entries: list[Entry]
    alternates: list         # match.Candidate
    pinned: bool = False     # source came from a remembered choice, not matching
    sources: list = field(default_factory=list)   # every cheat file, in order

    def twins(self, entry: Entry) -> list[Entry]:
        """Every row with exactly these codes; they select and write as one."""
        key = writer.key_of(entry.group)
        return [e for e in self.entries if writer.key_of(e.group) == key]

    @staticmethod
    def _unique(entries: list[Entry]) -> list[Entry]:
        seen, out = set(), []
        for e in entries:
            key = writer.key_of(e.group)
            if key not in seen:
                seen.add(key)
                out.append(e)
        return out

    @property
    def enabled(self) -> list[Entry]:
        """The selection in written order: slots first, then ticks."""
        on = self._unique([e for e in self.entries if e.enabled])
        if self.slots:
            on.sort(key=lambda e: e.slot or self.slots + 1)
        return on

    @property
    def platform(self) -> str:
        return self.game.platform

    @property
    def slots(self) -> int:
        return cheatfile.slots(self.platform)

    def in_slot(self, slot: int) -> Entry | None:
        return next((e for e in self.entries if e.slot == slot), None)

    @property
    def ticked(self) -> list[Entry]:
        """On under Cheats enabled, written after the slots."""
        return self._unique([e for e in self.entries
                             if e.enabled and not e.slot])

    def assign(self, entry: Entry, slot: int) -> None:
        """Put a cheat in a slot (0 = out and off); the holder goes off."""
        assert 0 <= slot <= self.slots, slot
        if slot:
            for other in self.entries:
                if other.slot == slot:
                    other.slot, other.enabled = 0, False
        for t in self.twins(entry):
            t.slot, t.enabled = slot, bool(slot)

    def step(self, entry: Entry) -> str | None:
        """Slot column click: first free slot, else the other slot (swapping),
        else out. Returns why nothing changed, or None."""
        if entry.placeholder:
            return "that cheat has no usable code (a XX-style modifier)"
        if not entry.slot:
            free = next((n for n in range(1, self.slots + 1)
                         if self.in_slot(n) is None), self.slots)
            self.assign(entry, free)
            return None
        if entry.slot < self.slots:
            other = self.in_slot(entry.slot + 1)
            was = entry.slot
            self.assign(entry, entry.slot + 1)
            if other is not None:
                self.assign(other, was)
            return None
        self.assign(entry, 0)
        return None

    def toggle(self, entry: Entry) -> str | None:
        """Tick column click: on under Cheats enabled, or off, slot and all."""
        if entry.placeholder:
            return "that cheat has no usable code (a XX-style modifier)"
        on = not entry.enabled
        for t in self.twins(entry):
            t.slot, t.enabled = 0, on
        return None

    def clear(self) -> None:
        for e in self.entries:
            e.slot, e.enabled = 0, False

    @property
    def notes(self) -> list[str]:
        """Where the handheld will differ from the rows; not problems."""
        if not self.slots:
            return []
        out = []
        sent = self.enabled
        limit = cheatfile.SLOT_NAME_CHARS
        for n in range(1, self.slots + 1):
            if n > len(sent):
                break
            e = sent[n - 1]
            if e.slot != n:
                was = f"slot {e.slot}" if e.slot else "ticked"
                out.append(f"slot {n} is empty: {e.desc} ({was}) is sent "
                           f"as slot {n}")
            if len(e.desc) > limit:
                out.append(f"slot {n} overlay name: "
                           f"\"{e.desc[:limit]}\" ({limit} characters)")
        return out

    @property
    def applied_counts(self) -> tuple[int, int]:
        """(codes written into RAM, codes applied as a read override).

        Both zero where the codes cannot be read, which is not the same as a
        selection that does nothing: it is a selection we cannot say that about.
        """
        if not cheatfile.decoded(self.platform):
            return 0, 0
        written = patched = 0
        for e in self.enabled:
            for c in e.group.codes:
                if cheatfile.applied_by(c, self.platform) == "poke":
                    written += 1
                else:
                    patched += 1
        return written, patched

    @property
    def problems(self) -> list[str]:
        return writer.check([e.group for e in self.enabled], self.platform)

    def save(self) -> tuple[int, int]:
        return writer.write(self.game.cht_path, [e.group for e in self.enabled],
                            self.platform)


def load(game, source=None) -> GameView:
    """Build the view for one game from its pinned sources, one path, or
    a list of paths; with none, the best match."""
    import timing
    with timing.stage("  match against the database"):
        alternates = match.rank(game.name, game.platform)
    pinned = False
    if source is None:
        sources = [p for p in prefs.get_sources(game.path) if os.path.exists(p)]
        pinned = bool(sources)
    else:
        sources = prefs.as_list(source)
    if not sources:
        top = alternates[0] if alternates else None
        sources = [top.path] if top and top.score >= 0.72 else []
    source = sources[0] if sources else None

    plat = game.platform
    with timing.stage("  read the matched cheat files"):
        lib = [g for s in sources for g in writer.load_library(s, plat)]
    installed_groups = []
    if os.path.exists(game.cht_path):
        try:
            installed_groups = writer.load_library(game.cht_path, plat)
        except Exception:                                    # noqa: BLE001
            installed_groups = []
    installed_keys = {writer.key_of(g) for g in installed_groups}

    entries = [Entry(g, writer.key_of(g) in installed_keys, True, plat)
               for g in lib]
    lib_keys = {writer.key_of(g) for g in lib}
    # anything installed that the library file does not know about
    extra = [Entry(g, True, False, plat, origin="already installed")
             for g in installed_groups if writer.key_of(g) not in lib_keys]
    view = GameView(game, source, extra + entries, alternates, pinned, sources)
    if view.slots:
        # file order gives the slots, whichever list each came from
        by_key = {}
        for e in view.entries:
            by_key.setdefault(writer.key_of(e.group), e)
        view.clear()
        slot = 0
        for g in installed_groups:
            e = by_key.get(writer.key_of(g))
            if e is None or e.enabled:
                continue
            if slot < view.slots:
                slot += 1
                view.assign(e, slot)
            else:
                view.toggle(e)
    return view


def carry(old: GameView, new: GameView) -> GameView:
    """Move the selection in `old` onto `new`, keeping cheats `new` lacks."""
    new.clear()
    kept = []
    src = os.path.basename(old.source) if old.source else "another source"
    for e in old.enabled:
        twins = new.twins(e)
        if not twins:
            twins = [Entry(e.group, False, False, e.platform,
                           origin=e.origin or src)]
            kept.append(twins[0])
        for t in twins:
            t.enabled, t.slot = e.enabled, e.slot
    new.entries[:0] = kept
    return new


def adopt_pins() -> tuple[int, list[str]]:
    """Copy every pinned source that lives outside the library into it.

    For pins made before pinning copied anything. Returns how many moved and
    what went wrong. A pin whose file is already gone is left exactly as it
    is: it is a record of a choice somebody made, and silently dropping it
    would lose that without telling anyone.
    """
    root = library.path()
    if not root:
        return 0, []
    moved, problems = 0, []
    for key, value in prefs.all_sources().items():
        paths = prefs.as_list(value)
        for i, path in enumerate(paths):
            if library.inside(root, path):
                continue
            if not os.path.exists(path):
                problems.append(f"{os.path.basename(path)} is already gone")
                continue
            try:
                paths[i] = library.take_in(root, path)
                moved += 1
            except OSError as e:
                problems.append(f"{os.path.basename(path)}: {e}")
        if paths != prefs.as_list(value):
            prefs.set_source_key(key, paths[0] if len(paths) == 1 else paths)
    return moved, problems


def pin(game, paths) -> None:
    """Remember which cheat sources a game uses, copying each into the library
    first so the pin names a file the library owns."""
    root = library.path()
    kept = []
    for path in prefs.as_list(paths):
        if root:
            try:
                path = library.take_in(root, path)
            except OSError as e:
                say.err(f"could not copy {os.path.basename(path)} "
                        f"into the library: {e}")
        kept.append(path)
    prefs.set_sources(game.path, kept)
