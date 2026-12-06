#!/usr/bin/env python3
"""Convert a Baofeng DM-32UV stock CPS codeplug (.data) into a qdmr-style YAML codeplug that the open-firmware
Codeplug Editor (RadioFoundry / DM32-nxdn-p25) opens. See docs/alt-firmware.md and RadioFoundry docs/spec/qdmr-yaml.md.

  stock_to_yaml.py IN.data OUT.yaml [--zones FILE] [--dmr-id N] [--callsign CALL] [--anonymous] [--rx-only "NAME=MHz" ...]

--anonymous    write a placeholder radio ID (0, "MYCALL") instead of the one in the file: use it for a codeplug you share.

--zones FILE   keep only the zones whose names are listed in FILE, one per line, in that order ('#' starts a comment).
               Without it, every zone is kept. RadioFoundry's limits: 1024 channels, 68 zones, 80 channels a zone.
--rx-only      add a receive-only FM channel (in 108-137 MHz the open firmware plays it as AM) to a zone named AIR.

Each DMR channel gets the TX contact the stock radio really uses (block 0x42/0x43, see decode.tx_contact), not one
guessed from its name. The converter lists channels whose name suggests a different talkgroup than the stored one,
so a codeplug's own mistakes can be checked. The DMR ID and name default to the file's radio ID 1 (block 0x67).
Not carried: scan lists, RX group lists, APRS, keys, encryption, squelch levels (radio default is used).
"""
import argparse, struct, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import decode as D

LIMITS = dict(channels=1024, zones=68, per_zone=80)


def q(s):
    """Quote a YAML string when needed."""
    if s == '' or s[0] in ' -?:,[]{}#&*!|>\'"%@`' or ': ' in s or ' #' in s or s.strip() != s \
            or s.lower() in ('true', 'false', 'null', '~', 'yes', 'no') or _num(s):
        return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
    return s


def _num(s):
    try: float(s); return True
    except ValueError: return False


def mhz(f):
    return f"{f:.5f}".rstrip('0').rstrip('.') + ' MHz'


def tone(t):
    if not t: return '~'
    if t.startswith('D'): return '{dcs: %d}' % int(t[1:])
    return '{ctcss: %s Hz}' % t


def raw_flags(d, n):
    o = D.ch_offset(n)
    b18, b19 = d[o + 0x18], d[o + 0x19]
    return dict(power=('Low', 'Mid', 'High', 'High')[(b18 >> 1) & 3], rx_only=bool(b18 & 0x08),
                wide=bool(b19 & 0x80))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--zones'); ap.add_argument('--dmr-id', type=int, default=0)
    ap.add_argument('--callsign', default='')
    ap.add_argument('--anonymous', action='store_true', help='placeholder DMR ID 0 and callsign MYCALL, for sharing')
    ap.add_argument('--rx-only', action='append', default=[])
    a = ap.parse_args()

    d = open(a.src, 'rb').read()
    chans, zones, tgs = D.channels(d), D.zones(d), D.talkgroups(d)
    if a.zones:
        want = [l.split('#')[0].strip() for l in open(a.zones)]
        want = [w for w in want if w]
        byname = {z['name']: z for z in zones}
        missing = [w for w in want if w not in byname]
        if missing: sys.exit(f'zones not in the codeplug: {missing}')
        zones = [byname[w] for w in want]

    used = []                                   # stock channel numbers, first-use order
    for z in zones:
        for m in z['mem']:
            if m not in used: used.append(m)
    extra = []
    for spec in a.rx_only:
        name, f = spec.rsplit('=', 1); extra.append((name.strip()[:16], float(f)))

    # each DMR channel's stored TX contact; note where the channel name points at another talkgroup
    clist = D.contact_list(d)
    names_by_len = sorted({c[0] for c in clist if c}, key=len, reverse=True)
    tg_of, no_tg, differ = {}, [], []
    for n in used:
        c = chans[n]
        if not c['dig']: continue
        i = D.tx_contact(d, n)
        if not (0 < i < len(clist) and clist[i]):
            no_tg.append(c['name']); continue
        tg_of[n] = i
        guess = next((t for t in names_by_len if c['name'] == t or c['name'].startswith(t + ' ')), None)
        if guess and guess != clist[i][0]: differ.append(f'{c["name"]} -> {clist[i][0]} ({clist[i][1]})')
    contacts = sorted(set(tg_of.values()))
    cid = {i: f'cont{k}' for k, i in enumerate(contacts, 1)}
    rid = D.radio_id(d) or (0, '')
    if a.anonymous:
        a.dmr_id, a.callsign = 0, 'MYCALL'
    else:
        a.dmr_id = a.dmr_id or rid[0]
        a.callsign = a.callsign or rid[1]

    nch = len(used) + len(extra)
    problems = []
    if nch > LIMITS['channels']: problems.append(f'{nch} channels > {LIMITS["channels"]}')
    if len(zones) + (1 if extra else 0) > LIMITS['zones']: problems.append(f'too many zones ({len(zones)})')
    for z in zones:
        if len(z['mem']) > LIMITS['per_zone']: problems.append(f'zone {z["name"]} has {len(z["mem"])} channels')
    if problems: sys.exit('over the open firmware limits: ' + '; '.join(problems))

    out = ['---', 'version: 0.15.1', 'settings:', '  defaultID: id1', 'radioIDs:',
           f'  - dmr: {{id: id1, name: {q(a.callsign or "MYCALL")}, number: {a.dmr_id or 0}}}', 'contacts:']
    for i in contacts:
        name, num = clist[i]
        out.append(f'  - dmr: {{id: {cid[i]}, name: {q(name[:16])}, type: GroupCall, number: {num}}}')
    out.append('channels:')
    chid = {}
    for i, n in enumerate(used, 1):
        c, f = chans[n], raw_flags(d, n)
        chid[n] = f'ch{i}'
        common = [f'id: ch{i}', f'name: {q(c["name"][:16])}', f'rxFrequency: {mhz(c["rx"])}',
                  f'txFrequency: {mhz(c["tx"])}', f'power: {f["power"]}', 'timeout: !default',
                  f'rxOnly: {"true" if f["rx_only"] else "false"}', 'vox: off']
        if c['dig']:
            out.append('  - dmr:')
            body = common + [f'colorCode: {c["cc"]}', f'timeSlot: TS{c["slot"]}', 'radioId: !default ""']
            if n in tg_of: body.append(f'contact: {cid[tg_of[n]]}')
        else:
            out.append('  - fm:')
            body = common + [f'rxTone: {tone(c["rxt"])}', f'txTone: {tone(c["txt"])}',
                             f'bandwidth: {"Wide" if f["wide"] else "Narrow"}', 'squelch: !default']
        out += ['      ' + x for x in body]
    for j, (name, f) in enumerate(extra, len(used) + 1):
        out += ['  - fm:'] + ['      ' + x for x in [
            f'id: ch{j}', f'name: {q(name)}', f'rxFrequency: {mhz(f)}', f'txFrequency: {mhz(f)}', 'power: Low',
            'timeout: !default', 'rxOnly: true', 'vox: off', 'rxTone: ~', 'txTone: ~', 'bandwidth: Wide',
            'squelch: !default']]
    out.append('zones:')
    zl = [(z['name'], [chid[m] for m in z['mem']]) for z in zones]
    if extra: zl.append(('AIR', [f'ch{j}' for j in range(len(used) + 1, nch + 1)]))
    for i, (name, refs) in enumerate(zl, 1):
        out.append(f'  - {{id: zone{i}, name: {q(name[:16])}, A: [{", ".join(refs)}], B: []}}')
    out.append('...')
    open(a.dst, 'w').write('\n'.join(out) + '\n')

    print(f'{a.dst}: {len(zl)} zones, {nch} channels ({sum(chans[n]["dig"] for n in used)} DMR), {len(contacts)} contacts')
    if no_tg:
        print(f'{len(no_tg)} DMR channels have no stored TX contact: {no_tg[:12]}' + (' ...' if len(no_tg) > 12 else ''))
    if differ:
        print(f'{len(differ)} DMR channels whose name suggests another talkgroup than the stored one (kept as stored):')
        for x in differ: print('   ', x)


if __name__ == '__main__':
    main()
