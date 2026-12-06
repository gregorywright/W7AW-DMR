# Open firmware for the Baofeng DM-32UV (RadioFoundry / DM32-nxdn-p25)

Research notes for any DM-32UV owner, collected 2026-12-05/06. These projects change daily, so check the sources before
you act on anything here. Each claim names where it came from. Anything marked **unverified** hasn't been tried on a radio
by this project.

## What it is

| Project | What it is |
|---|---|
| [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry) | Open firmware for several DMR radios, the DM-32UV included (MIT). Its docs in `docs/user/` and `docs/spec/` are the best technical reference on the DM-32UV |
| [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25) | RadioFoundry plus patches (GPL-3.0), maintained by XE1POC. Adds P25, NXDN48/96, YSF, M17, D-STAR, an AM channel type (airband), an RSSI graph, Monitor Scan and more. README is in Spanish with an English summary |
| [dm32-web-cps-flasher](https://github.com/donttellmeimcute/dm32-web-cps-flasher) | That project's browser installer (`/flash/`) and codeplug editor (`/codeplug/`). Live at [donttellmeimcute.github.io/dm32-web-cps-flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/) (English under `/en/`) |

**Ham-band note:** the firmware supports AES and other encryption. Encryption isn't allowed on amateur frequencies.
The firmware README says the same.

## The AMBE codec: the one thing you supply

DMR and NXDN voice use the AMBE+2 codec, which is DVSI's and Baofeng's. **Neither project distributes it.** The
installer adds it to the firmware image inside your browser, from one of these sources:

1. **Your radio's own program flash**, read during the installer's backup, or
2. **Baofeng's official firmware file**: the [DM-32UV v1.01.048 ZIP](https://baofeng.s3.amazonaws.com/Baofeng_DM-32UV_Firmware_v1.01.048.zip)
   from Baofeng's [download page](https://www.baofengradio.com/pages/download). You don't have to install it on the radio. The
   flasher only reads the codec from the file.

Without the codec, FM, AM and P25 (which uses a free IMBE vocoder) still work, but DMR and NXDN voice don't.

Per RadioFoundry's `docs/spec/codec-dm32.md`, **every DM-32UV build from 01.01.032 to 01.01.049, the NRF builds and NRFB 050
carry the same codec**. The NRF and NRFB builds only store it at a slightly different address. The installer finds the
codec in a flash read "by content, then by address". So a stock version missing from the flasher's list
(`data/flash-boards.json` → `codec_maps`) may still be found in the radio's flash, and the official ZIP is a known-good
source either way. **You don't need to upgrade the stock firmware first just to get a codec.**

## Which DM-32UV do you have?

Find your firmware version on the radio at **Menu → Settings → Device Info → Versions**. The families are:

| Version prefix | What it is | Source |
|---|---|---|
| `DM32.01.*` (incl. `01.L01.048`) | The most common ("ROW") build | dm32-info, RadioFoundry |
| `DM32.NRF.*` | Taiwan-sourced builds (FT-399DMR / DM-32), in the same archive branch as 01.* | dm32-info |
| `DM32.NRFB.*` (e.g. `01.050`) | Radios with the **newer RF section** ("rf B"), see below | RadioFoundry hardware spec §8.10 |
| `DM32.00.*` | The "HR Vocoder" build | dm32-info |

**Never flash Baofeng stock firmware from one family onto another.** The community reports that this soft-bricks the
radio ([dm32-info FIRMWARE.md](https://github.com/Chicago-Offline/dm32-info/blob/main/FIRMWARE.md)). The open-firmware
installer is a separate route: it checks the radio and keeps the bootloader and factory calibration.

### "rf A" and "rf B" (the two RF sections)

From RadioFoundry's `docs/spec/hardware-dm32.md` §8.10: newer DM-32UVs have a different RF chip set-up ("set-up B"). They
ship with `DM32.NRFB.01.050`, and **older stock builds (046 to 049) leave their receiver dead**. RadioFoundry checks the
radio at start-up and its diagnostics line ends in `rf A` or `rf B`.

- If your radio **receives normally on a pre-050 stock build**, it has the classic section (rf A).
- On rf B radios, RadioFoundry lists **airband AM receive as not working yet** (an AM channel plays as FM). DM32-nxdn-p25's
  README says its NRFB 01.050 support includes RadioFoundry's later AM fixes for rf B. **Unverified here.**

## Releases

DM32-nxdn-p25 publishes a GitHub release **for every commit to `main`**, often several a day (tags like
`v2026.12.06-46a1338e`). Each has firmware variants without the codec, manifests and `SHA256SUMS`. There's no separate
"stable" channel. The flasher installs the newest synced release by default.

To pick a steadier build: choose a release that's a few days old with no new bug reports for your features in the
[issues](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues). Download its `.bin` and manifest and install them with
the flasher's **"Use my own firmware build"** option. Install the matching
`dm32-codeplug-editor.zip` from the **same** release, because the codeplug format follows the firmware.

Firmware variants offered: **Full**, **Multimode** (FM, DMR, P25, NXDN, YSF) and **DMR + FM**. All three keep APRS.

## Installing

**What you need:** the DM-32UV's 2-pin USB-serial programming cable (CH340, FTDI or CP210x) and either:

- **Chrome or Edge on a desktop computer.** The web flasher and editor use Web Serial, which Firefox and Safari don't
  support. Windows, macOS and Linux all work, so a Mac doesn't need a Windows VM for this.
- **Or RadioFoundry's Python tools** (`serial_loader.py`, `dm32_migrate.py`, `cps_client.py`) on any OS with Python 3.8+
  and `pyserial`. See RadioFoundry `docs/user/19-moving-from-stock-dm32.md`.

**Update mode:** with the radio off and the cable in, hold **PTT + SK1** while you switch the radio on. The **green LED**
means it's in update mode. Usually the flasher asks you to power-cycle the radio and loads its own loader through the boot ROM.
Update mode is the fallback route ("Use Factory Update Mode", about 2.5 minutes).

**Steps (web flasher):**
1. Back up the radio's codeplug and settings with Baofeng's CPS first, so you can return to stock.
2. In the flasher, make **its** backup and keep the ZIP. It holds the stock data flash, and the codeplug converter reads it.
3. Choose the variant (or your own build), give it the codec source, and install.
4. RadioFoundry says it never writes the bootloader or the data flash below 7 MB, where the stock codeplug, factory calibration
   and stock contacts live, so going back to stock restores your old codeplug.

**Going back to stock:** flash Baofeng's firmware file for **your** family in update mode.

## Codeplugs on the open firmware

**Capacity (RadioFoundry):** 1024 channels, 68 zones of up to 80 channels, 1024 contacts, 76 RX group lists, 16-character
names. Stock codeplugs with more than this must be trimmed. The tools list what's left out.

**Formats the editor reads and writes:** its own `.bin`, CSV and **qdmr YAML**. A community CHIRP driver also exists
(linked in the DM32-nxdn-p25 README, beta).

**Converting a stock codeplug:**

| Route | What carries over | Limits |
|---|---|---|
| Web installer / Codeplug Editor, from the flasher's backup ZIP | Channels (with power, bandwidth, tones, slot, CC, TX contact), contacts, RX group lists, zones, DMR ID, boot text | Per RadioFoundry docs: **only the first 84 channels are read yet**. Squelch, TX timeout and **scan lists** use defaults |
| `dm32_migrate.py` / `backup_codeplug.py` with qdmr's `dmrconf` (0.15+) | Every channel, with TX contacts restored | Needs qdmr installed. Baofeng CPS `.data` files aren't read directly. Read the radio with qdmr, or use the backup ZIP |

Not carried over by either: stock menu, key and display settings, scan lists, roaming, GPS/APRS settings, encryption keys
and the stock contact database.

**Practical approach:** decide which zones you need first (for example your metro area), cut the codeplug to fit
under 1024 channels, then convert. Rebuild scan lists and key assignments on the new firmware.

## Risks to know

- **Experimental.** The firmware README says the current base boots on the radio, but some voice and encryption paths
  aren't tested over the air yet. Features in its status table marked "untested" or "pending" mean exactly that.
- Keys work differently from stock (RadioFoundry `docs/user/23-radios.md`, "DM-32UV keys"). For example, SK1 = Monitor and
  SK2 = A/B by default.
- On the DM-32UV, RadioFoundry hasn't checked these yet: scan, emergency, roaming and VOX (as of its radio reference).

## Sharing a codeplug

**Share the YAML file, not a `.bin`.**

| Format | Tie to the firmware version | Use for |
|---|---|---|
| **YAML** (qdmr-style, with an optional `radioFoundry` block) | Loose. Its spec (RadioFoundry `docs/spec/qdmr-yaml.md`) round-trips with qdmr, and keys an editor doesn't know are ignored | **Sharing** |
| CSV export | Loose | Channel lists. A bug that dropped P25 data on CSV export was fixed 2026-12-05 (DM32-nxdn-p25 #264), so prefer YAML |
| `.bin` codeplug image / radio read-back | Tight. Use the editor from the **same release** as the firmware. RadioFoundry plans a new "native" storage format | Your own backups |

Encryption keys are never exported. Radio-wide settings (keys, display, squelch defaults) aren't in the codeplug.
DM32-nxdn-p25's `tools/clone_settings.py` copies those between radios.

### Remove your DMR ID before sharing

A codeplug carries **your DMR ID and callsign**. Replace them with placeholders before you give the file to anyone:

- **When converting from a stock codeplug:** add `--anonymous` to `tools/stock_to_yaml.py`. It writes DMR ID `0` and
  callsign `MYCALL`.
- **In a YAML file you already have:** find the `radioIDs:` section near the top and change the default ID, the one
  `settings: defaultID:` names (usually `id1`):
  ```yaml
  radioIDs:
    - dmr: {id: id1, name: MYCALL, number: 0}
  ```
  Delete any other `- dmr:` entries under `radioIDs` if they hold your own IDs. Then search the file for your ID
  number and callsign to make sure they're gone.
- **In the Codeplug Editor:** open the **Radio** tab, set **DMR ID** to `0` and the radio name to `MYCALL`, then use
  **Save** to write a new YAML file. Check the Channels tab's per-channel DMR ID column, if shown, for overrides.

**The person receiving the file** sets their own ID the same way. The editor's Problems tab warns "The radio has no
DMR ID" until they do. Also get the codeplug author's permission before you redistribute a codeplug built from theirs.
