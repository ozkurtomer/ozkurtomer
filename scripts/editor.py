"""Render the profile editor from aggregate GitHub contribution data."""
from datetime import date

COLORS = dict(NONE="#202c41", FIRST_QUARTILE="#275c76", SECOND_QUARTILE="#228e9b",
              THIRD_QUARTILE="#2bc5b5", FOURTH_QUARTILE="#87ffe0")


def editor(activity, compact=False):
    calendar = activity["contributionCalendar"]
    weeks = [w["contributionDays"] for w in calendar["weeks"]]
    days = [d for week in weeks for d in week]
    total = calendar["totalContributions"]
    private = activity["restrictedContributionsCount"]
    active = sum(d["contributionCount"] > 0 for d in days)
    if not days or sum(d["contributionCount"] for d in days) != total or not 0 <= private <= total:
        raise ValueError("Inconsistent GitHub activity")
    width = 670 if compact else 1120
    height = 742
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>Ömer Özkurt · {total:,} contributions including {private:,} private · {active} active days</title>
<defs>
<clipPath id="frame"><rect width="{width}" height="{height}" rx="20"/></clipPath>
<radialGradient id="glow"><stop stop-color="#5250d7" stop-opacity=".46"/><stop offset="1" stop-color="#30367a" stop-opacity="0"/></radialGradient>
<linearGradient id="surface" x2="1" y2="1"><stop stop-color="#83ffe4"/><stop offset=".54" stop-color="#4891fa"/><stop offset="1" stop-color="#9b68ff"/></linearGradient>
<linearGradient id="face" x2="1" y2="1"><stop stop-color="#254d70"/><stop offset="1" stop-color="#191844"/></linearGradient>
<pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="#49648b" opacity=".5"/></pattern>
<path id="tile" d="M-115 -6L-12 -62Q0 -68 12 -62L115 -6Q127 0 115 7L12 63Q0 69 -12 63L-115 7Q-127 0 -115 -6Z"/>
<clipPath id="typing"><rect class="reveal" x="0" y="0" width="560" height="40"/></clipPath>
</defs>
<style>
text{{font-family:Menlo,Consolas,'Liberation Mono',monospace;fill:#d2ddee}}
.dim{{fill:#94a6c1}}.mint{{fill:#62eacb}}.key{{fill:#90c6ff}}.kw{{fill:#cba5ff}}.str{{fill:#ffc893}}
.ui{{font-family:Arial,Helvetica,sans-serif}}
@media(prefers-reduced-motion:no-preference){{
.float{{animation:lift 5s ease-in-out infinite}}
.light{{animation:pulse 2.8s ease-in-out infinite alternate}}
.cursor{{animation:blink 1s steps(1) infinite}}
.reveal{{animation:type 9s steps(36,end) infinite}}
.day{{animation:show .4s ease-out backwards}}
@keyframes lift{{50%{{transform:translateY(-11px)}}}}
@keyframes pulse{{to{{opacity:.34}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes type{{0%{{width:0}}26%,100%{{width:560px}}}}
@keyframes show{{from{{opacity:.08}}}}
}}
</style>
<g clip-path="url(#frame)">
<rect width="{width}" height="{height}" fill="#0d1321"/>
<path fill="#161f31" d="M0 0H{width}V54H0Z"/>
<circle cx="28" cy="27" r="7" fill="#ff716c"/><circle cx="52" cy="27" r="7" fill="#ffca60"/><circle cx="76" cy="27" r="7" fill="#45d79a"/>
<text x="{width//2}" y="34" text-anchor="middle" font-size="19" class="dim">ozkurtomer / profile</text>
<path d="M0 54H{width}V104H0Z" fill="#10192a"/>
<path d="M0 54H222V104H0Z" fill="#0d1321"/><path d="M0 55H222" stroke="#62eacb" stroke-width="3"/>
<text x="24" y="87" font-size="20"><tspan class="key" font-weight="bold">TS</tspan> profile.ts <tspan class="dim">×</tspan></text>
<text x="248" y="87" font-size="19" class="dim"><tspan class="kw">#</tspan> README.md</text>
<path d="M0 422H{width}V702H0Z" fill="#101928"/>
<path d="M0 422H{width}" stroke="#33415b"/>
<path d="M73 180V335" stroke="#293752"/>
<path d="M0 365H{width}V405H0Z" fill="#162237"/>''']
    add = out.append
    if not compact:
        add('''<g transform="translate(895 228)">
<circle r="214" fill="url(#glow)"/><rect x="-178" y="-113" width="360" height="238" fill="url(#dots)"/>
<g stroke="#5d76b6" stroke-dasharray="4 6" fill="none">
<path d="M-150 -96V60L0 142 150 60V-96M0 142V-118M-178 -22L0 76 178 -22"/></g>
<g class="light" fill="#7deee4"><circle cx="-150" cy="-96" r="4"/><circle cx="150" cy="60" r="4"/><circle cy="142" r="4"/></g>
<use href="#tile" y="65" fill="#302560" stroke="#a37aff" stroke-width="3"/>
<use href="#tile" y="52" fill="#26245a" stroke="#9672ff" stroke-width="2"/>
<use href="#tile" y="18" fill="#133c69" stroke="#5296ff" stroke-width="3"/>
<use href="#tile" y="6" fill="#192749" stroke="#5296ff" stroke-width="2"/>
<g class="float">
<use href="#tile" y="-28" fill="url(#surface)"/>
<use href="#tile" y="-39" fill="url(#face)" stroke="url(#surface)" stroke-width="4"/>
<path d="M-25 -56L-54 -39 -25 -22M25 -56L54 -39 25 -22M12 -66L-12 -12" fill="none" stroke="#a1ffea" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
</g></g>''')
    lines = [
        '<tspan class="kw">export const</tspan> <tspan class="mint">developer</tspan> = {',
        '  <tspan class="key">name</tspan>: <tspan class="str">"Ömer Özkurt"</tspan>,',
        '  <tspan class="key">role</tspan>: <tspan class="str">"Software Manager"</tspan>,',
        '  <tspan class="key">stack</tspan>: [<tspan class="str">".NET"</tspan>, <tspan class="str">"Angular"</tspan>],',
        '  <tspan class="key">focus</tspan>: <tspan class="str">"Developer tools"</tspan>,',
        '} <tspan class="kw">as const</tspan>;',
        '',
    ]
    for i, line in enumerate(lines):
        y = 147 + i*40
        add(f'<text x="39" y="{y}" font-size="20" class="dim" text-anchor="end">{i+1}</text>')
        if line:
            add(f'<text x="72" y="{y}" font-size="26" xml:space="preserve">{line}</text>')
    add('''<g transform="translate(72 365)" clip-path="url(#typing)">
<text y="29" font-size="25"><tspan class="key">console</tspan>.<tspan class="mint">log</tspan>(developer.name);<tspan class="cursor mint">▏</tspan></text></g>
<text x="26" y="458" font-size="19" class="mint">TERMINAL</text>
<path d="M26 469H118" stroke="#62eacb" stroke-width="2"/>
<text x="152" y="458" font-size="19" class="dim">OUTPUT</text>
<text x="26" y="504" font-size="22"><tspan class="mint">❯</tspan> python3 <tspan class="kw">scripts/stats.py</tspan></text>''')
    for i,(number, label) in enumerate([(total,"contributions"), (private,"of those private"), (active,"active days")]):
        x = 26 + i*(width-30)//3
        add(f'<text x="{x}" y="550" font-size="36" font-weight="bold" class="ui">{number:,}</text>')
        add(f'<text x="{x}" y="577" font-size="21" class="dim ui">{label}</text>')
    pitch = (width-52)/len(weeks)
    for i, week in enumerate(weeks):
        for d in week:
            level = d["contributionLevel"]
            n = d["contributionCount"]
            if bool(n) != (level != "NONE"):
                raise ValueError("Calendar intensity does not match daily count")
            dt = date.fromisoformat(d["date"])
            x = 26 + i*pitch
            y = 594 + 14*d["weekday"]
            add(f'<rect class="day" style="animation-delay:{i*.018:.3f}s" x="{x:.1f}" y="{y}" width="{pitch-2.5:.1f}" height="11" rx="2.5" fill="{COLORS[level]}"><title>{dt} · {n}</title></rect>')
    add(f'''<path d="M0 702H{width}V742H0Z" fill="#1b3045"/>
<path d="M26 714v16m0-5q13 0 13-9" stroke="#79ecd7" stroke-width="2.3" fill="none"/>
<g fill="#79ecd7"><circle cx="26" cy="714" r="3"/><circle cx="26" cy="730" r="3"/><circle cx="39" cy="715" r="3"/></g>
<text x="51" y="729" font-size="19">main</text>
<text x="{width-24}" y="729" text-anchor="end" font-size="18" class="dim">UTF-8   ·   TypeScript   ·   {max(d["date"] for d in days)}</text>
</g></svg>''')
    return '\n'.join(out)
