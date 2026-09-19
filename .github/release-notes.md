## Two cheat slots for Game Boy and Game Boy Color

Game Boy and Game Boy Color now have a **Slot** column beside the ticks. The
core menu switches the first cheat in the file as **Cheat slot 1** and the
second as **Cheat slot 2**, each on its own; ticked cheats follow them and run
whenever **Cheats enabled** is on. All are off at every launch.

- Click in the Slot column to give a row a slot; slot 1 is written as
  `cheat0`, slot 2 as `cheat1`, the ticked rest after them.
- The status line names both slots and says when an empty slot will be
  filled by the next cheat, and when a slot's name is cut on the overlay.
- **Change source...** is now tick boxes: several cheat files per game, listed
  together and remembered. Rows with identical codes select as one cheat.

**GB and GBC slots need core
[v0.9999.20260918](https://github.com/kroy-the-rabbit/openfpga-GBC-cheats/releases/tag/v0.9999.20260918).**
An older core reads the same file under its single switch. GBA, PC Engine and
the Sega cores are unchanged.

Available builds: Linux x86_64, Windows x64 and macOS arm64. The macOS app is
not notarized; see [installation instructions](https://github.com/kroy-the-rabbit/pocket-tools/blob/main/docs/INSTALL.md).
The cheat database is fetched at runtime and is not bundled.

### Verify the download

Artifacts use the normal Kroy key, fingerprint
`7268DF1E6F75DA7731A46B65888C35858FEACF72`. Import `KEYS` from this
repository, then verify the signed checksum manifest:

```sh
gpg --import KEYS
gpg --verify SHA256SUMS.asc SHA256SUMS
sha256sum -c SHA256SUMS
```

Cheats can corrupt saves. Back up saves you care about before using them.
