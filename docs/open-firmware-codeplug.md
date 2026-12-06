# W7AW Puget Sound codeplug for the DM-32UV open firmware

A ready-to-import codeplug for a Baofeng DM-32UV running the open firmware
[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25) (built on RadioFoundry). It's the W7AW club
codeplug cut down to the Puget Sound area, plus airband and Fusion zones.

> **Read this first**
>
> - **No D-STAR yet.** This codeplug is built for the firmware's **Multimode** variant (FM, DMR, P25, NXDN, YSF), which
>   has no D-STAR. D-STAR is only in the **Full** variant, which the firmware calls experimental and which this project
>   hasn't tested. D-STAR channels will be added after the Full build has been tested on a radio.
> - **Fusion (YSF) transmit hasn't been confirmed on air** with this firmware by this project. Receive and transmit
>   reports are welcome (see [Testing Fusion](#testing-fusion)).
> - **Tested with** firmware release
>   [v2026.12.05-31479366](https://github.com/donttellmeimcute/DM32-nxdn-p25/releases/tag/v2026.12.05-31479366)
>   (Multimode) on one radio. The firmware changes daily. Newer releases should take the file, but check.
> - **No DMR ID or callsign is in the file.** You keep your own (see [Step 2](#2-check-your-dmr-id-and-callsigns)).
> - Experimental firmware, no warranty. Check everything against your own radio.

## Before you start

- **The open firmware must already be installed.** If it isn't, see [Installing](alt-firmware.md#installing) in
  [`alt-firmware.md`](alt-firmware.md). That page also covers the AMBE codec, which radio family you have, backups and
  going back to stock.
- The programming cable, and **Chrome or Edge** on a desktop computer (the editor uses Web Serial, which Firefox and
  Safari don't have).
- The **Codeplug Editor**: the hosted one at
  [donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/),
  or the `dm32-codeplug-editor.zip` from the same release as your firmware.

## Download

**`W7AW-DM32UV-openfw.zip`** isn't published yet. While it's being tested, ask the person who sent you this page for a
copy. Don't unzip it. The editor opens the zip as is.

It holds three CSV tables in the editor's own format: `contacts.csv`, `channels.csv` and `zones.csv`.

**Why a zip and not YAML:** the editor's YAML import and export only handle FM and DMR channels. A Fusion channel saved
as YAML comes back as a receive-only DMR channel, and its DG-IDs are lost. The CSV tables keep every mode and the YSF
settings. Details in [`alt-firmware.md`](alt-firmware.md#codeplugs-on-the-open-firmware).

## Loading it

### 1. Read your radio

Connect the radio, open the Codeplug Editor and click **Read from Radio**. Then click **Save** → **Codeplug File (.bin)**
to keep a copy of what's on the radio now.

Reading first matters: the zip has no radio settings and no DMR ID, so those come from your radio.

### 2. Check your DMR ID and callsigns

Open the **Radio** tab:

| Field | Section | Set it to |
|---|---|---|
| **DMR ID** | Identity | Your DMR ID from [RadioID.net](https://radioid.net) |
| **Radio Name** | Identity | Your callsign (sent as DMR talker alias) |
| **YSF: Source call sign** | Per-mode settings | Your callsign, up to 10 characters. The editor says it's "sent on every YSF transmission" |

The firmware installer carries the DMR ID over from your stock codeplug, but check it. **The YSF source call sign
was blank on the test radio** after the install. Set it before you test Fusion.

### 3. Import the zip

Click **Open File** and pick `W7AW-DM32UV-openfw.zip`. The editor reports what it imported and lists any problems.

The import **replaces your contacts, channels and zones** with the file's. Anything not in the file is removed. Your
Radio tab settings stay.

### 4. Check and write

1. Open the **Problems** tab. It should be empty.
2. Optional: on the **Channels** tab, channels 740–745 should show mode **YSF**. Open **K7RSD SEA YSF**: its TX DG-ID
   should be 25.
3. Click **Write to Radio**.
4. **Unplug the programming cable** to use the radio. The cable plug takes over the speaker/mic jack.

To check the write, use **Read from Radio** again and look at the YSF channels.

## What's in it

745 channels in 32 zones (546 DMR, 177 FM, 16 airband AM, 6 YSF) and 55 talkgroup contacts.

| Zones | What |
|---|---|
| ACS UHF, ACS UHF Data, ACS VHF, ACS VHF Data, Simplex | Analog repeaters, packet/APRS and simplex, from the club codeplug |
| NOAA | NOAA weather WX1–WX10 |
| 23 DMR repeater zones | Bremerton, BEARS, Seattle (Central, North, West, Cap Hill, Metro), SeattleDMR, Bellevue (2 zones), Bellingham UHF/VHF, Chehalis, North Bend, Shelton, Shoreline, Sultan, Tacoma (4 zones), Tulalip E/W |
| SEA Air | SeaTac (KSEA) ATIS, clearance, ground, towers, approach/departure. Receive only, AM |
| BFI Air | Boeing Field (KBFI) ATIS, clearance, ground, towers, plus the 5 Seattle approach/departure channels shared with SEA Air |
| FUSION | YSF channels for 6 dual-mode repeaters (below) |

The analog and DMR zones come from Tom N7OEP's W7AW club codeplug
([club codeplug page](https://w7aw.org/dmr-code-plug/)), unchanged except for the open firmware's limits. Each DMR
channel uses the talkgroup the club codeplug actually links it to. Airband frequencies are FAA data via AirNav
(2026-11-26 cycle).

### The FUSION zone

| Channel | RX MHz | TX MHz | TX DG-ID |
|---|---|---|---|
| K7RSD SEA YSF | 443.375 | 448.375 | 25 (unverified) |
| WW7SEA SEA YSF | 444.425 | 449.425 | 0 |
| NC7G SeaTac YSF | 146.660 | 146.060 | 77 (unverified) |
| KF7NPL MVly YSF | 147.260 | 147.860 | 0 |
| W7FLY Lynwd YSF | 443.925 | 448.925 | 0 |
| NM7E Belfr YSF | 145.170 | 144.570 | 0 |

All six: data type V/D-1, deviation Wide (the editor's defaults for a new YSF channel), RX DG-ID 0 (receive any),
destination ALL. Frequencies are from the WWARA coordination listings (2026-12-06). The DG-IDs 25 and 77 come from the
listings' "DSQ" field, which may be an old digital-squelch code rather than a DG-ID. Each repeater's FM channel is
still in ACS UHF / ACS VHF.

### Known quirks

- Four DMR channels have a name that doesn't match their talkgroup in the club codeplug: Washington 2 BPB (links to
  Washington 1), and in Bellingham UHF, TAC 3-2 (links to TAC 310), TAC 310-2 (TAC 311) and TAC 311-2 (TAC 312).
  They're kept as the club codeplug has them.
- **Tacoma/Baldi 2** is a 220 MHz repeater. The DM-32UV doesn't cover that band, so its channels won't work. The zone
  is kept to match the club codeplug.

## Testing Fusion

Things worth reporting, with the firmware release you used:

1. **Receive** on each FUSION channel: voice audio, and whether the radio shows the calling station.
2. **Transmit** through a repeater: does it repeat you, and does your call sign show on other radios?
3. **DG-ID:** does K7RSD need TX DG-ID 25, and NC7G 77? Does 0 work?
4. **Data type and deviation:** the channels use V/D-1 with Wide deviation. The editor's own help text says DN, V/D-1
   and Data FR use narrow deviation and VW uses wide, but its default for V/D-1 is Wide. Does Narrow work better?
   Try VW and DN too.
5. **Radio to radio** with another Fusion radio, on a simplex frequency (add a YSF channel in the editor, or use VFO).

Report results, or problems with this codeplug, in this repo's
[issues](https://github.com/gregorywright/W7AW-DMR/issues). Firmware bugs go to
[DM32-nxdn-p25 issues](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues).

## Rebuilding the codeplug

The zip is built from the club codeplug with this repo's converter. The two spec files below aren't published yet
either (`codeplug/open-firmware/` is git-ignored during testing).

```sh
python3 tools/stock_to_yaml.py codeplug/BaofengDM32UV_NWDMR.data codeplug/open-firmware/W7AW-DM32UV-openfw.zip \
  --zones codeplug/open-firmware/zones.txt --extra codeplug/open-firmware/extra.txt --anonymous
```

`zones.txt` lists the club zones kept. `extra.txt` adds the airband and Fusion zones. To change your copy, edit the
CSV files inside the zip, or edit the codeplug in the editor and use its CSV export (not YAML).
