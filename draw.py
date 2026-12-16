# Draws every card of the profile README into src/: the hand-made ones (hero, links, terminal, stack, projects, CP, LeetCode)
# and the ones from live GitHub data (stats, heatmap, months). Run: python draw.py && python build.py
# (build.py embeds the fonts). A GitHub Action runs both every night, so the numbers stay current.
# Theme: black, blue and pink.
import base64, datetime as dt, json, os, subprocess, urllib.request
from collections import defaultdict

BG, CARD, DOT, STROKE = '#000000', '#060609', '#16161f', '#1e1e2c'
TXT, MUT, DIM = '#f2f4ff', '#a3a8bf', '#6a6f88'
BL, PK, PU, OR = '#1f8fff', '#ff2e9f', '#7b2cff', '#ff8a3d'
TILE, TILEB = '#0c0c13', '#25253a'

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'GS',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'GM',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
DEFS = f'''<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{DOT}"/></pattern>
<linearGradient id="cp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BL}"/><stop offset="1" stop-color="{PK}"/></linearGradient>
<linearGradient id="cpv" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BL}"/><stop offset="1" stop-color="{PK}"/></linearGradient>
<radialGradient id="tl" cx="0" cy="0" r="1"><stop offset="0" stop-color="{BL}" stop-opacity=".10"/><stop offset="1" stop-color="{BL}" stop-opacity="0"/></radialGradient>
<radialGradient id="br" cx="1" cy="1" r="1"><stop offset="0" stop-color="{PK}" stop-opacity=".10"/><stop offset="1" stop-color="{PK}" stop-opacity="0"/></radialGradient></defs>'''

def card(w, h):
    return (f'<rect width="{w}" height="{h}" rx="22" fill="{CARD}"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
            f'<rect width="{w}" height="{h}" rx="22" fill="url(#tl)"/><rect width="{w}" height="{h}" rx="22" fill="url(#br)"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{STROKE}"/>')

def w(name, s): open(f'src/{name}.svg', 'w', encoding='utf-8').write(s)

# ---- hero ----
# name block on the left, an animated pixel-art desk scene on the right (assets/header-scene.gif, embedded so GitHub can show it)
focus = ['Full-stack', 'AI security', 'Distributed systems', 'Competitive programming']
x, fs = 48, []
for i, t in enumerate(focus):
    if i: fs.append(f'<rect x="{x - 15}" y="248" width="1" height="18" fill="{TILEB}"/>')
    fs.append(f'<text x="{x}" y="262" class="m" font-size="14" fill="{MUT}">{t}</text>')
    x += len(t) * 8.4 + 30
# measure the greeting in Geist ExtraBold, so the highlight block behind the name fits it exactly
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
_g = instancer.instantiateVariableFont(TTFont('fonts/Geist.woff2'), {'wght': 800})
_cm, _hm, _upm = _g.getBestCmap(), _g['hmtx'].metrics, _g['head'].unitsPerEm
tw = lambda t, size, ls=0: sum(_hm[_cm[ord(c)]][0] for c in t) * size / _upm + ls * len(t)
NX = 45 + tw("Hi, I'm", 62, -2.2) + 16   # block starts one word-gap after "Hi, I'm"
NLS = 0.4                                  # name letter-spacing, a touch looser than the greeting
NW = tw('Karthik', 62, NLS) + 28           # 14 px padding each side
scene = base64.b64encode(open('assets/header-scene.gif', 'rb').read()).decode()
GX, GY, GW, GH = 728, 38, 432, 243
w('hero', HEAD.format(w=1200, h=320, a="Hi, I'm Karthik S Poojary, software engineer in Bangalore. I build full-stack apps, AI agents and distributed systems. Beside it, an animated pixel-art scene of someone coding at a desk.",
  css='') + DEFS + f"""
<defs><clipPath id="cardc"><rect width="1200" height="320" rx="22"/></clipPath><clipPath id="scene"><rect x="{GX}" y="{GY}" width="{GW}" height="{GH}" rx="14"/></clipPath></defs>
{card(1200, 320)}
<g clip-path="url(#cardc)"><rect width="1200" height="3" fill="url(#cp)"/></g>
<g class="up"><rect x="48" y="69" width="8" height="8" rx="2" fill="url(#cp)"/><text x="66" y="78" class="m" font-size="13" font-weight="600" fill="{MUT}" letter-spacing="2.2">SOFTWARE ENGINEER · BANGALORE, INDIA</text></g>
<text x="45" y="150" class="s up" font-size="62" font-weight="800" letter-spacing="-2.2" fill="{TXT}" style="animation-delay:.1s">Hi, I'm</text>
<g class="up" style="animation-delay:.2s"><rect x="{NX:.0f}" y="96" width="{NW:.0f}" height="70" rx="12" fill="url(#cp)"/>
<filter id="er" x="-5%" y="-20%" width="110%" height="140%"><feMorphology operator="erode" radius="1.3"/></filter>
<text x="{NX + 14:.0f}" y="150" class="s" font-size="62" font-weight="800" letter-spacing="{NLS}" fill="#ffffff">Karthik</text>
<text x="{NX + 14:.0f}" y="150" class="s" font-size="62" font-weight="800" letter-spacing="{NLS}" fill="{BG}" filter="url(#er)">Karthik</text></g>
<text x="48" y="196" class="s up" font-size="22" fill="#d4d8ea" style="animation-delay:.2s">I build full-stack apps, AI agents and distributed systems.</text>
<line x1="48" y1="226.5" x2="660" y2="226.5" stroke="{STROKE}"/>
<g class="up" style="animation-delay:.35s">{''.join(fs)}</g>
<g class="up" style="animation-delay:.2s"><image href="data:image/gif;base64,{scene}" x="{GX}" y="{GY}" width="{GW}" height="{GH}" clip-path="url(#scene)" preserveAspectRatio="xMidYMid slice" style="image-rendering:pixelated"/>
<rect x="{GX + .5}" y="{GY + .5}" width="{GW - 1}" height="{GH - 1}" rx="13.5" fill="none" stroke="url(#cp)" stroke-opacity=".7"/></g>
</svg>""")

# ---- LeetCode: public GraphQL, cached in assets/leetcode.json so a failed fetch keeps the last numbers ----
LC_USER = 'karthiksp1911'
LC_Q = ('query($u:String!){ allQuestionsCount{difficulty count} matchedUser(username:$u){ submitStatsGlobal{ acSubmissionNum{difficulty count} } } '
        'userContestRanking(username:$u){ rating attendedContestsCount globalRanking topPercentage totalParticipants } '
        'userContestRankingHistory(username:$u){ attended rating contest{ title startTime } } }')
try:
    r = urllib.request.Request('https://leetcode.com/graphql', json.dumps({'query': LC_Q, 'variables': {'u': LC_USER}}).encode(),
                               {'Content-Type': 'application/json', 'Referer': 'https://leetcode.com', 'User-Agent': 'Mozilla/5.0 profile-readme'})
    d = json.load(urllib.request.urlopen(r, timeout=30))['data']
    tot = {x['difficulty']: x['count'] for x in d['allQuestionsCount']}
    sol = {x['difficulty']: x['count'] for x in d['matchedUser']['submitStatsGlobal']['acSubmissionNum']}
    cr = d['userContestRanking']
    hist = [round(x['rating']) for x in d['userContestRankingHistory'] if x['attended']]
    LC = {'solved': sol, 'total': tot, 'rating': round(cr['rating']), 'peak': max(hist), 'contests': cr['attendedContestsCount'],
          'grank': cr['globalRanking'], 'top': cr['topPercentage'], 'participants': cr['totalParticipants'], 'hist': hist, 'date': dt.date.today().isoformat()}
    json.dump(LC, open('assets/leetcode.json', 'w'), indent=1)
except Exception as e:
    print('leetcode fetch failed, using cache:', e)
    LC = json.load(open('assets/leetcode.json'))

# ---- link buttons: icon + label, same shape as the Connect buttons ----
import re
def si(key):  # a Simple Icons path (CC0), cached in assets/social/
    os.makedirs('assets/social', exist_ok=True)
    path = f'assets/social/{key}.svg'
    if not os.path.exists(path):
        data = urllib.request.urlopen(urllib.request.Request(f'https://cdn.jsdelivr.net/npm/simple-icons@16.41.0/icons/{key}.svg', headers={'User-Agent': 'profile-readme'})).read()
        open(path, 'wb').write(data)
    return re.search(r' d="([^"]+)"', open(path, encoding='utf-8').read()).group(1)
def logo(key, col, bg=None):
    if key == 'globe':
        return (f'<g fill="none" stroke="{col}" stroke-width="2"><circle cx="31" cy="23" r="10"/><ellipse cx="31" cy="23" rx="4.5" ry="10"/>'
                f'<line x1="21" y1="23" x2="41" y2="23"/><path d="M23 17 H39 M23 29 H39" stroke-width="1.5"/></g>')
    if key == 'linkedin':  # not in Simple Icons any more: a plain "in" badge
        return f'<rect x="20" y="12" width="22" height="22" rx="5" fill="{col}"/><text x="31" y="28.5" class="s" font-size="14" font-weight="800" fill="{bg or BG}" text-anchor="middle">in</text>'
    return f'<g transform="translate(20 12) scale(.9167)"><path d="{si(key)}" fill="{col}"/></g>'
for name, key, label, sub, col, hot in [('btn-site', 'globe', 'Portfolio', '', BG, 1), ('btn-linkedin', 'linkedin', 'LinkedIn', '', BL, 0),
                                        ('btn-leetcode', 'leetcode', 'LeetCode', str(LC['rating']), OR, 0), ('btn-mail', 'gmail', 'Email', '', PK, 0)]:
    bw = int(len(label) * 10.2 + (len(sub) * 8.4 + 12 if sub else 0) + 76)
    fg, bg, bd = (BG, BL, BL) if hot else (TXT, TILE, TILEB)
    strip = '' if hot else f'<rect x="1" y="1" width="4" height="44" rx="2" fill="{col}"/>'
    # 10 units of empty space on top, so the row sits a little lower under the header (GitHub ignores CSS margins)
    w(name, HEAD.format(w=bw, h=56, a=label + (f' {sub}' if sub else ''), css='') + f'''<g transform="translate(0 10)"><rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>{strip}
{logo(key, col, bg)}
<text x="54" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{label}{f'<tspan font-weight="400" fill="{PK}" font-size="14" dx="12">{sub}</tspan>' if sub else ''}</text></g>
</svg>''')

# ---- terminal ----
lines = [('$', 'whoami', 'p'), ('', "karthik  ·  ISE @ MSRIT'27  ·  developer intern @ hashvault", 'b'),
         ('', 'I build full-stack apps, AI agents and distributed systems.', 'o'),
         ('$', 'cat now.txt', 'p'),
         ('→', 'hunting AI supply-chain risks: unsafe deserialization, hidden model backdoors', 'n'),
         ('→', 'designing a pipeline that verifies AI artifacts before anyone loads them', 'n'),
         ('→', 'final year of B.E. Information Science, graduating 2027', 'n'),
         ('→', f"contests most weeks: LeetCode {LC['rating']} · Codeforces Pupil · CodeChef 3 star", 'n')]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i: y += 12
    d = .4 + i * .3
    pc = BL if p == '$' else PK
    tc = {'p': TXT, 'b': TXT, 'o': '#c9d3ea', 'n': '#dde5f5', 'l': '#9dbbff'}[k]
    fw = '700' if k in 'pb' else '400'
    out.append(f'<g class="ty" style="animation-delay:{d:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{p}</text>' if p else '') +
               f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{t}</text></g>')
    y += 34
H = y + 52
out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines)*.3:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{BL}">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="{BL}" class="bl"/></g>')
w('terminal', HEAD.format(w=1200, h=H + 20, a='whoami: Karthik, Information Science student at Ramaiah and developer intern at HashVault. Now: AI supply-chain security research, an AI artifact verification pipeline, final year of B.E., weekly contests.',
  css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}') + DEFS + card(1200, H + 20) + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="#080d1a" stroke="{STROKE}"/>
<circle cx="50" cy="52" r="6" fill="{PK}"/><circle cx="70" cy="52" r="6" fill="#2a3452"/><circle cx="90" cy="52" r="6" fill="{BL}"/>
<text x="600" y="57" class="m" font-size="14" fill="{DIM}" text-anchor="middle">karthik@ksp: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{STROKE}"/>
{''.join(out)}
</svg>''')

# ---- tech stack: skillicons.dev icons per group, cached in assets/stack/ (delete a file to fetch it again) ----
groups = [('languages', 'Languages', BL, 'c,cpp,java,go,python,js,ts,bash'),
          ('frontend', 'Frontend', PK, 'html,css,sass,tailwind,react,nextjs'),
          ('backend', 'Backend', PU, 'nodejs,express,spring,hibernate,fastapi,flask,graphql'),
          ('data', 'Data & messaging', OR, 'postgres,mongodb,redis,kafka,rabbitmq'),
          ('cloud', 'Cloud & DevOps', BL, 'aws,docker,kubernetes,githubactions,linux,ubuntu,prometheus,grafana'),
          ('ai', 'AI & tooling', PK, 'pytorch,sklearn,git,github,vscode,postman,jest,selenium')]
extras = ['qdrant', 'langchain', 'langgraph', 'langsmith', 'mcp', 'rag', 'n8n', 'spring ai', 'playwright']
os.makedirs('assets/stack', exist_ok=True)
IC, GAP = 52, 12
gs = []
for i, (key, label, col, ids) in enumerate(groups):
    path = f'assets/stack/{key}.svg'
    if not os.path.exists(path):
        data = urllib.request.urlopen(urllib.request.Request(f'https://skillicons.dev/icons?i={ids}&perline=20', headers={'User-Agent': 'profile-readme'})).read()
        open(path, 'wb').write(data)
    n = len(ids.split(','))
    sw = n * IC + (n - 1) * GAP
    gx, gy = 48 + (i % 2) * 576, 112 + (i // 2) * 112
    icons = base64.b64encode(open(path, 'rb').read()).decode()
    gs.append(f'<g class="up" style="animation-delay:{.15 + i*.08:.2f}s"><rect x="{gx}" y="{gy+3}" width="10" height="10" rx="3" fill="{col}"/>'
              f'<text x="{gx+20}" y="{gy+13}" class="m" font-size="14" font-weight="700" fill="{TXT}">{label.replace("&", "&amp;")}<tspan font-weight="400" fill="{DIM}" dx="10">{n}</tspan></text>'
              f'<image href="data:image/svg+xml;base64,{icons}" x="{gx}" y="{gy+28}" width="{sw}" height="{IC}"/></g>\n')
ex, xs = 128, []
for t in extras:
    cw = len(t) * 7.8 + 22
    xs.append(f'<rect x="{ex:.0f}" y="460" width="{cw:.0f}" height="28" rx="14" fill="{TILE}" stroke="{TILEB}"/><text x="{ex+11:.0f}" y="479" class="m" font-size="13" fill="#c9d3ea">{t}</text>')
    ex += cw + 8
n_all = sum(len(g[3].split(',')) for g in groups)
alt = 'Tech stack. ' + '. '.join(g[1].replace('&', 'and') + ': ' + g[3].replace(',', ', ') for g in groups) + '. Also: ' + ', '.join(extras) + '.'
w('stack', HEAD.format(w=1200, h=520, a=alt, css='') + DEFS + card(1200, 520) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">Tech <tspan fill="url(#cp)">stack</tspan></text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{n_all} tools I've shipped with</text>
{''.join(gs)}
<line x1="48" y1="440.5" x2="1152" y2="440.5" stroke="{STROKE}"/>
<text x="48" y="479" class="m" font-size="14" font-weight="700" fill="{PK}">also →</text>
<g class="up" style="animation-delay:.7s">{''.join(xs)}</g>
</svg>''')

# ---- projects: one card each, so each links to its repo ----
projects = [('msr-insight', 'MSR Insight', 'JAN – MAY 2026', ['AI academic reporting PWA, with a', 'RAG chatbot for proctors.'], '225+', 'registered users',
             ['Next.js', 'Express', 'FastAPI', 'Postgres', 'RabbitMQ', 'Redis']),
            ('quantedge', 'QuantEdge', 'AUG – NOV 2025', ['Stock research and trading platform', 'with event-sourced portfolio history.'], '9', 'tools in its LLM research agent',
             ['Spring Boot', 'Next.js', 'GraphQL', 'Kafka', 'Qdrant', 'Spring AI']),
            ('leetforce', 'LeetForce', 'DEC 2025 – JAN 2026', ['Distributed online code judge with', 'an nsjail sandbox and live verdicts.'], '4', 'languages, verdicts over SSE',
             ['Go', 'Redis Streams', 'nsjail', 'Kubernetes', 'Prometheus', 'Grafana'])]
for i, (key, name, when, desc, big, unit, tech) in enumerate(projects):
    tx, ty, ch = 32, 264, []
    for t in tech:
        cw = len(t) * 7.2 + 20
        if tx + cw > 358: tx, ty = 32, ty + 34
        ch.append(f'<rect x="{tx}" y="{ty}" width="{cw:.0f}" height="26" rx="13" fill="{TILE}" stroke="{TILEB}"/><text x="{tx + 10}" y="{ty + 17}" class="m" font-size="12" fill="#c9d3ea">{t}</text>')
        tx += cw + 8
    acc = [BL, PK, PU][i]
    w(f'proj-{key}', HEAD.format(w=390, h=ty + 58, a=f'{name}: {" ".join(desc)} {big} {unit}. Built with {", ".join(tech)}. Open the repo.', css='') + DEFS + card(390, ty + 58) + f'''
<rect x="32" y="30" width="34" height="5" rx="2.5" fill="{acc}"/>
<text x="32" y="62" class="m up" font-size="12" font-weight="600" fill="{MUT}" letter-spacing=".5">{when}</text>
<text x="30" y="104" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}" style="animation-delay:.1s">{name}</text>
<g class="up" style="animation-delay:.2s"><rect x="314" y="30" width="44" height="34" rx="10" fill="{TILE}" stroke="{acc}"/><text x="336" y="53" class="m" font-size="16" font-weight="700" fill="{acc}" text-anchor="middle">→</text></g>
<text x="32" y="136" class="s" font-size="16" fill="{MUT}">{desc[0]}</text><text x="32" y="158" class="s" font-size="16" fill="{MUT}">{desc[1]}</text>
<text x="30" y="226" class="s up" font-size="54" font-weight="800" letter-spacing="-2" fill="url(#cp)" style="animation-delay:.3s">{big}</text>
<text x="32" y="246" class="m" font-size="13" fill="#c9d3ea">{unit}</text>
<g class="up" style="animation-delay:.4s">{''.join(ch)}</g>
</svg>''')

# ---- competitive programming + wins ----
tiles = [('1200+', ['problems solved across', 'LeetCode, CF, CodeChef, TUF'], 1), (str(LC['peak']), ['LeetCode peak', 'contest rating'], 0),
         ('Pupil', ['Codeforces', 'rank'], 0), ('3 star', ['CodeChef', 'rating'], 0)]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 282
    fg, sub, bg = (BG, '#10233a', 'url(#cp)') if hot else (TXT, MUT, TILE)
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="104" width="258" height="160" rx="16" fill="{bg}" stroke="{'none' if hot else STROKE}"/>
<text x="{x+22}" y="174" class="s" font-size="56" font-weight="800" letter-spacing="-2" fill="{fg}">{big}</text>
<text x="{x+22}" y="212" class="m" font-size="13" fill="{sub}">{small[0]}</text><text x="{x+22}" y="234" class="m" font-size="13" fill="{sub}">{small[1]}</text></g>''')
wins = [('3rd place', 'of 1000+ teams · MCP to the Moon hackathon', PK), ('Scholar', 'Foundation for Excellence (FFE) Scholarship', BL)]
wx, ws = 48, []
for i, (a, b, c) in enumerate(wins):
    ww = len(a) * 9.6 + len(b) * 8.4 + 56
    ws.append(f'<g class="up" style="animation-delay:{.6 + i*.1:.2f}s"><rect x="{wx}" y="290" width="{ww:.0f}" height="44" rx="22" fill="{TILE}" stroke="{c}"/>'
              f'<text x="{wx + 22}" y="318" class="m" font-size="15" font-weight="700" fill="{c}">{a}<tspan font-weight="400" fill="#c9d3ea" font-size="14" dx="12">{b}</tspan></text></g>')
    wx += ww + 14
w('cp', HEAD.format(w=1200, h=376, a=f'Competitive programming: 1200+ problems solved, LeetCode peak rating {LC["peak"]}, Pupil on Codeforces, 3 star on CodeChef. 3rd place of 1000+ teams at the MCP to the Moon hackathon. Foundation for Excellence scholar.', css='') + DEFS + card(1200, 376) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">Competitive programming</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">and a few wins</text>
{''.join(ts)}{''.join(ws)}
</svg>''')

# ---- LeetCode card ----
sol, tot, hist = LC['solved'], LC['total'], LC['hist']
DIFF = [('Easy', BL), ('Medium', PU), ('Hard', PK)]
R, CX, CY_ = 64, 150, 194
C = 2 * 3.14159265 * R
arcs, start = [], 0
for name, col in DIFF:
    ln = C * sol[name] / max(sol['All'], 1)
    arcs.append(f'<circle cx="{CX}" cy="{CY_}" r="{R}" fill="none" stroke="{col}" stroke-width="12" stroke-dasharray="{max(ln - 4, 1):.1f} {C:.1f}" stroke-dashoffset="{-start:.1f}" transform="rotate(-90 {CX} {CY_})" class="ring"/>')
    start += ln
bars = []
for i, (name, col) in enumerate(DIFF):
    y = 140 + i * 48
    pct = sol[name] / max(tot[name], 1)
    bars.append(f'''<text x="262" y="{y}" class="m" font-size="14" font-weight="700" fill="{col}">{name}</text>
<text x="560" y="{y}" class="m" font-size="14" fill="{MUT}" text-anchor="end"><tspan fill="{TXT}" font-weight="700">{sol[name]}</tspan> / {tot[name]}</text>
<rect x="262" y="{y + 10}" width="298" height="6" rx="3" fill="{TILEB}"/><rect x="262" y="{y + 10}" width="{max(6, 298 * pct):.1f}" height="6" rx="3" fill="{col}" class="grow"/>''')
ctiles = [(f"{LC['rating']:,}", ['contest rating', f"peak {LC['peak']:,}"], 1), (f"Top {LC['top']:.1f}%", ['of all contestants', 'worldwide'], 0),
          (str(LC['contests']), ['contests', 'attended'], 0), (f"{LC['grank']:,}", ['global', 'contest rank'], 0)]
ct = []
for i, (big, small, hot) in enumerate(ctiles):
    x, y = 612 + (i % 2) * 276, 104 + (i // 2) * 94
    fg, sub, bg = (BG, '#10233a', 'url(#cp)') if hot else (TXT, MUT, TILE)
    ct.append(f'''<g class="up" style="animation-delay:{.2 + i*.08:.2f}s"><rect x="{x}" y="{y}" width="264" height="82" rx="14" fill="{bg}" stroke="{'none' if hot else STROKE}"/>
<text x="{x + 18}" y="{y + 44}" class="s" font-size="32" font-weight="800" letter-spacing="-1" fill="{fg}">{big}</text>
<text x="{x + 18}" y="{y + 66}" class="m" font-size="12" fill="{sub}">{small[0]} · {small[1]}</text></g>''')
# rating history: one point per contest attended
lo, hi = min(hist) - 15, max(hist) + 15
px = lambda i: 48 + i * (1104 / max(len(hist) - 1, 1))
py = lambda v: 440 - (v - lo) / (hi - lo) * 76
pts = ' '.join(f'{px(i):.1f},{py(v):.1f}' for i, v in enumerate(hist))
ip = hist.index(LC['peak'])
chart = (f'<polygon points="48,440 {pts} 1152,440" fill="url(#area)"/><polyline points="{pts}" fill="none" stroke="url(#cp)" stroke-width="2.5" stroke-linejoin="round" class="line"/>'
         + ''.join(f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="{5 if i in (ip, len(hist) - 1) else 3}" fill="{PK if i == ip else (BL if i == len(hist) - 1 else "#2b2b40")}"/>' for i, v in enumerate(hist))
         + f'<text x="{px(ip):.1f}" y="{py(hist[ip]) - 26:.1f}" class="m" font-size="12" font-weight="700" fill="{PK}" text-anchor="middle">peak {hist[ip]}</text>'
         + f'<circle cx="{px(ip):.1f}" cy="{py(hist[ip]):.1f}" r="6" fill="none" stroke="{PK}" stroke-width="2"><animate attributeName="r" values="6;20" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="1.8s" repeatCount="indefinite"/></circle>'
         + f'<g opacity="0"><circle r="11" fill="{BL}" opacity=".3"/><circle r="5.5" fill="#fff"/>'
           f'<animateMotion path="M {pts.replace(" ", " L ")}" dur="7s" begin="1.6s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"/>'
           f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.04;.78;.84;1" dur="7s" begin="1.6s" repeatCount="indefinite"/></g>')
w('leetcode', HEAD.format(w=1200, h=470, a=f"LeetCode: {sol['All']} problems solved ({sol['Easy']} easy, {sol['Medium']} medium, {sol['Hard']} hard). Contest rating {LC['rating']}, peak {LC['peak']}, top {LC['top']:.1f}%, {LC['contests']} contests.",
  css='.ring{animation:up .9s cubic-bezier(.2,.8,.2,1) .2s both}.grow{transform-box:fill-box;transform-origin:left;animation:gx 1s cubic-bezier(.2,.8,.2,1) .4s both}@keyframes gx{from{transform:scaleX(0)}}'
      '.line{stroke-dasharray:3000;stroke-dashoffset:0;animation:ln 1.6s ease-out .5s both}@keyframes ln{from{stroke-dashoffset:3000}}')
  + DEFS + f'<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BL}" stop-opacity=".22"/><stop offset="1" stop-color="{BL}" stop-opacity="0"/></linearGradient></defs>' + card(1200, 470) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">LeetCode<tspan class="m" font-size="15" font-weight="400" letter-spacing="0" fill="{DIM}" dx="14">@{LC_USER}</tspan></text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">redrawn every night · {dt.date.fromisoformat(LC['date']).strftime('%d %b %Y').lstrip('0')}</text>
<rect x="48" y="104" width="540" height="176" rx="14" fill="{TILE}" stroke="{STROKE}"/>
<circle cx="{CX}" cy="{CY_}" r="{R}" fill="none" stroke="{TILEB}" stroke-width="12"/>{''.join(arcs)}
<text x="{CX}" y="{CY_ + 8}" class="s" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}" text-anchor="middle">{sol['All']}</text>
<text x="{CX}" y="{CY_ + 30}" class="m" font-size="12" fill="{MUT}" text-anchor="middle">solved</text>
<g class="up" style="animation-delay:.15s">{''.join(bars)}</g>
{''.join(ct)}
<text x="48" y="330" class="m" font-size="13" fill="{DIM}">contest rating · last {len(hist)} contests</text>
<line x1="48" y1="440.5" x2="1152" y2="440.5" stroke="{STROKE}"/>
{chart}
</svg>''')

# ---- connect: a heading strip + one button per platform (Simple Icons, CC0, cached in assets/social/) ----
import re
SOCIAL = [('linkedin', 'LinkedIn', BL), ('x', 'X', TXT), ('gmail', 'Email', PK), ('discord', 'Discord', PU),
          ('medium', 'Medium', TXT), ('whatsapp', 'WhatsApp', BL)]
os.makedirs('assets/social', exist_ok=True)
for key, label, col in SOCIAL:
    if key == 'linkedin':  # not in Simple Icons any more: a plain "in" badge
        icon = f'<rect x="20" y="12" width="22" height="22" rx="5" fill="{col}"/><text x="31" y="28.5" class="s" font-size="14" font-weight="800" fill="{BG}" text-anchor="middle">in</text>'
    else:
        path = f'assets/social/{key}.svg'
        if not os.path.exists(path):
            data = urllib.request.urlopen(urllib.request.Request(f'https://cdn.jsdelivr.net/npm/simple-icons@16.41.0/icons/{key}.svg', headers={'User-Agent': 'profile-readme'})).read()
            open(path, 'wb').write(data)
        d = re.search(r' d="([^"]+)"', open(path, encoding='utf-8').read()).group(1)
        icon = f'<g transform="translate(20 12) scale(.9167)"><path d="{d}" fill="{col}"/></g>'
    bw = int(len(label) * 10.2 + 78)
    w(f'social-{key}', HEAD.format(w=bw, h=46, a=label, css='') + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{TILE}" stroke="{TILEB}"/>
<rect x="1" y="1" width="4" height="44" rx="2" fill="{col}"/>
{icon}
<text x="54" y="29" class="m" font-size="17" font-weight="700" fill="{TXT}">{label}</text>
</svg>''')
w('connect', HEAD.format(w=1200, h=130, a="Let's connect", css='') + DEFS + card(1200, 130) + f'''
<text x="48" y="68" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">Let's <tspan fill="url(#cp)">connect</tspan></text>
<text x="48" y="100" class="m up" font-size="14" fill="{DIM}" style="animation-delay:.1s">{"  ·  ".join(l.lower() for _, l, _ in SOCIAL)}</text>
<text x="1152" y="68" class="m up" font-size="14" fill="{DIM}" text-anchor="end">pick any, I'll reply</text>
</svg>''')

# ---- quotes: a card that cross-fades through a few lines I code by ----
QUOTES = [('Talk is cheap. Show me the code.', 'Linus Torvalds'),
          ('First, solve the problem. Then, write the code.', 'John Johnson'),
          ('Simplicity is prerequisite for reliability.', 'Edsger W. Dijkstra'),
          ('Make it work, make it right, make it fast.', 'Kent Beck'),
          ('Programs must be written for people to read, and only incidentally for machines to execute.', 'Harold Abelson')]
SLOT = 6
def wrap(t, n=52):
    out, line = [], ''
    for word in t.split():
        if line and len(line) + 1 + len(word) > n: out.append(line); line = word
        else: line = f'{line} {word}'.strip()
    return out + [line]
P = len(QUOTES) * SLOT
sl = 100 / len(QUOTES)
qs, dots = [], []
for i, (q, who) in enumerate(QUOTES):
    lines = wrap(q)
    y0 = 150 - (len(lines) - 1) * 22
    body = ''.join(f'<text x="150" y="{y0 + k*44}" class="s" font-size="34" font-weight="600" letter-spacing="-.8" fill="{TXT}">{t}</text>' for k, t in enumerate(lines))
    qs.append(f'<g class="q" style="animation-delay:{i * SLOT}s">{body}<text x="152" y="{y0 + (len(lines) - 1)*44 + 46}" class="m" font-size="16" font-weight="600" fill="{PK}">— {who}</text></g>')
    dots.append(f'<rect x="{1152 - (len(QUOTES) - i) * 22}" y="228" width="14" height="4" rx="2" fill="{TILEB}"/><rect x="{1152 - (len(QUOTES) - i) * 22}" y="228" width="14" height="4" rx="2" fill="url(#cp)" class="q" style="animation-delay:{i * SLOT}s"/>')
w('quote', HEAD.format(w=1200, h=264, a='Quotes I code by: ' + ' '.join(f'“{q}” ({who}).' for q, who in QUOTES),
  css=f'.q{{opacity:0;animation:q {P}s linear infinite both}}@keyframes q{{0%{{opacity:0}}{sl*.08:.2f}%,{sl*.92:.2f}%{{opacity:1}}{sl:.2f}%,100%{{opacity:0}}}}'
      '@media (prefers-reduced-motion:reduce){.q{opacity:0}.q:first-of-type{opacity:1}}') + DEFS + card(1200, 264) + f'''
<text x="48" y="60" class="m" font-size="13" font-weight="600" fill="{DIM}" letter-spacing="2.2">WORDS I CODE BY</text>
<text x="40" y="200" class="s" font-size="150" font-weight="800" fill="url(#cp)">“</text>
{''.join(qs)}{''.join(dots)}
</svg>''')

# ---- live GitHub numbers ----
LOGIN = 'KarthikSP1911'
token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
q = '{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in cal['weeks']]
days = [d for w_ in weeks for d in w_]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
mon = lambda d: d.strftime('%b')

months = defaultdict(int)
for d, n in days: months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)}
bk = max(full, key=full.get)
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

# stats: 3 tiles
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
stiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
          (fmt(full[bk]), ['my most productive month,', dt.date(bk[0], bk[1], 1).strftime("%B %Y")], 0),
          (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0)]
ts = []
for i, (big, small, hot) in enumerate(stiles):
    x = 48 + i * 376
    fg, sub, bg = (BG, '#10233a', 'url(#cp)') if hot else (TXT, MUT, TILE)
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{'none' if hot else STROKE}"/>
<text x="{x+22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>
<text x="{x+22}" y="220" class="m" font-size="14" fill="{sub}">{small[0]}</text><text x="{x+22}" y="242" class="m" font-size="14" fill="{sub}">{small[1]}</text>
<clipPath id="tc{i}"><rect x="{x}" y="108" width="352" height="168" rx="16"/></clipPath>
<g clip-path="url(#tc{i})" opacity="{1 if hot else .55}"><g class="sh" style="animation-delay:{1 + i*.5:.1f}s"><rect x="{x - 200}" y="80" width="120" height="230" fill="url(#shine)" transform="skewX(-18)"/></g></g></g>''')
w('stats', HEAD.format(w=1200, h=316, a=f"On GitHub: {stiles[0][0]} contributions in the last year, {stiles[1][0]} in my most productive month, {stiles[2][0]} as my record for a single day.",
  css='.sh{animation:sh 5s cubic-bezier(.45,0,.2,1) infinite both}@keyframes sh{0%{transform:translateX(0)}45%,100%{transform:translateX(640px)}}') + DEFS
  + '<defs><linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>' + card(1200, 316) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')

# heatmap: the last 26 weeks, one cell per day with its count
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
LV = [('#0a2550', '#a8d2ff'), ('#0f4a9c', TXT), ('#1673e6', TXT), ('#47a6ff', BG)]
def shade(n):
    if not n: return '#111119', '#2a2a3c'
    return LV[sum(n > c for c in cut)]
# Plain squares, and a snake that crawls the grid column by column (down, up, down...) eating every active day.
# One loop is T seconds: the snake crawls for TRAVEL of it, then the eaten squares grow back in a left-to-right ripple.
EMPTY, T, TRAVEL, SNAKE = '#111119', 20.0, .78, 10
NC = len(last)
order = [(ci, r) for ci in range(NC) for r in (range(7) if ci % 2 == 0 else range(6, -1, -1))]
step = {cr: k for k, cr in enumerate(order)}
ks = len(order) - 1
cell_c = lambda ci, r: (48 + ci * 42.4 + 19, 128 + r * 42.4 + 19)
cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or (ci == 0 and d.day <= 16)):  # skip a month that only clips the first column
            seen.add(d.month); labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="{MUT}">{mon(d)}</text>')
        r = (d.weekday() + 1) % 7
        y = 128 + r * 42.4
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{EMPTY}"/>')
        if n:
            a = max(.001, TRAVEL * step[(ci, r)] / ks)
            g = .84 + .1 * ci / max(NC - 1, 1)
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{shade(n)[0]}"><title>{d.isoformat()}: {n}</title>'
                         f'<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="0;{a:.4f};{a + .006:.4f};{g:.4f};{g + .03:.4f};1" dur="{T}s" repeatCount="indefinite"/></rect>')
path = 'M ' + ' L '.join(f'{cell_c(ci, r)[0]:.1f},{cell_c(ci, r)[1]:.1f}' for ci, r in order)
dt_step = T * TRAVEL / ks
def mix(c1, c2, t):
    a, b = int(c1[1:], 16), int(c2[1:], 16)
    return '#%06x' % sum(round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) << s for s in (16, 8, 0))
snake = []
for j in reversed(range(SNAKE)):  # tail first, so the head is drawn on top
    sz = 30 - j * 1.4
    col = PK if j == 0 else (mix(PK, PU, j / 2) if j <= 2 else mix(PU, BL, (j - 2) / (SNAKE - 3)))
    eyes = '<circle cx="6" cy="-6" r="2.6" fill="#05050a"/><circle cx="6" cy="6" r="2.6" fill="#05050a"/>' if j == 0 else ''
    glow = f'<rect x="-21" y="-21" width="42" height="42" rx="12" fill="{PK}" opacity=".35" filter="url(#sg)"/>' if j == 0 else ''
    b = f'{j * dt_step * .5:.3f}s'  # half a cell apart, so the body reads as one piece
    snake.append(f'<g opacity="0">{glow}<rect x="{-sz/2}" y="{-sz/2}" width="{sz}" height="{sz}" rx="{8 - j*.3:.1f}" fill="{col}"/>{eyes}'
                 f'<animateMotion path="{path}" rotate="auto" dur="{T}s" begin="{b}" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;{TRAVEL};1" calcMode="linear"/>'
                 f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{TRAVEL};{TRAVEL + .02:.2f};1" dur="{T}s" begin="{b}" repeatCount="indefinite"/></g>')
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate([EMPTY] + [l[0] for l in LV]))
w('heatmap', HEAD.format(w=1200, h=490, a=f'{fmt(six)} contributions in the last 6 months, shown per day. A snake crawls the grid and eats them; they grow back.', css='') + DEFS
  + '<defs><filter id="sg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter></defs>' + card(1200, 490) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{PK}">{fmt(six)}<tspan fill="{TXT}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}{''.join(snake)}
<text x="48" y="466" class="m" font-size="14" fill="{DIM}">contributions per day · the snake eats them, they grow back</text>
<text x="990" y="466" class="m" font-size="14" fill="{DIM}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{DIM}">more</text>
</svg>''')

# months: the last 12 months as bars, the current month marked "so far"
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]; h = max(3, 190 * n / top); x = 48 + i * 92.5; y = 300 - h
    hot = k == bk
    bars.append(f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{'url(#cpv)' if hot else '#1f2a48'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{PK if hot else '#c9d3ea'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="{MUT}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>''' + (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="{DIM}" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''))
first = next(months[k] for k in keys if months[k])
w('months', HEAD.format(w=1200, h=370, a=f'Contributions per month over the last 12 months, from {first} to {fmt(full[bk])}.', css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}') + DEFS + card(1200, 370) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">From {first} to <tspan fill="{BL}">{fmt(full[bk])}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{STROKE}"/>
{''.join(bars)}
</svg>''')
print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk], '| best day:', bd_n)
