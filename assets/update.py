import os, random, math, json, re, datetime, hashlib, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__)) + '/'
os.makedirs(OUT, exist_ok=True)

GL = {
 'A':'01110/10001/10001/11111/10001/10001/10001','B':'11110/10001/10001/11110/10001/10001/11110',
 'C':'01110/10001/10000/10000/10000/10001/01110','D':'11110/10001/10001/10001/10001/10001/11110',
 'E':'11111/10000/10000/11110/10000/10000/11111','F':'11111/10000/10000/11110/10000/10000/10000',
 'G':'01110/10001/10000/10111/10001/10001/01111','H':'10001/10001/10001/11111/10001/10001/10001',
 'I':'01110/00100/00100/00100/00100/00100/01110','J':'00111/00010/00010/00010/00010/10010/01100',
 'K':'10001/10010/10100/11000/10100/10010/10001','L':'10000/10000/10000/10000/10000/10000/11111',
 'M':'10001/11011/10101/10101/10001/10001/10001','N':'10001/11001/10101/10011/10001/10001/10001',
 'O':'01110/10001/10001/10001/10001/10001/01110','P':'11110/10001/10001/11110/10000/10000/10000',
 'Q':'01110/10001/10001/10001/10101/10010/01101','R':'11110/10001/10001/11110/10100/10010/10001',
 'S':'01111/10000/10000/01110/00001/00001/11110','T':'11111/00100/00100/00100/00100/00100/00100',
 'U':'10001/10001/10001/10001/10001/10001/01110','V':'10001/10001/10001/10001/10001/01010/00100',
 'W':'10001/10001/10001/10101/10101/11011/10001','X':'10001/10001/01010/00100/01010/10001/10001',
 'Y':'10001/10001/01010/00100/00100/00100/00100','Z':'11111/00001/00010/00100/01000/10000/11111',
 '0':'01110/10001/10011/10101/11001/10001/01110','1':'00100/01100/00100/00100/00100/00100/01110',
 '2':'01110/10001/00001/00110/01000/10000/11111','3':'11110/00001/00001/01110/00001/00001/11110',
 '4':'00010/00110/01010/10010/11111/00010/00010','5':'11111/10000/11110/00001/00001/10001/01110',
 '6':'00110/01000/10000/11110/10001/10001/01110','7':'11111/00001/00010/00100/01000/01000/01000',
 '8':'01110/10001/10001/01110/10001/10001/01110','9':'01110/10001/10001/01111/00001/00010/01100',
 '&':'01100/10010/10100/01000/10101/10010/01101','/':'00001/00001/00010/00100/01000/10000/10000',
 '-':'00000/00000/00000/11111/00000/00000/00000','.':'00000/00000/00000/00000/00000/01100/01100',
 '+':'00000/00100/00100/11111/00100/00100/00000','>':'10000/01000/00100/00010/00100/01000/10000',
 ',':'00000/00000/00000/00000/01100/00100/01000',"'":'00100/00100/01000/00000/00000/00000/00000',
 ' ':'00000/00000/00000/00000/00000/00000/00000',
}
GL = {k: v.split('/') for k, v in GL.items()}

def tw(t, px): return (len(t) * 6 - 1) * px

def tpath(t, x, y, px, color, extra=''):
    d = []
    for i, ch in enumerate(t):
        for r, row in enumerate(GL.get(ch, GL[' '])):
            for c, v in enumerate(row):
                if v == '1':
                    d.append(f'M{x+(i*6+c)*px} {y+r*px}h{px}v{px}h-{px}z')
    return f'<path fill="{color}" {extra} d="{"".join(d)}"/>'

def sprite(rows, x, y, px, cmap):
    by = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in cmap:
                by.setdefault(ch, []).append(f'M{x+c*px} {y+r*px}h{px}v{px}h-{px}z')
    return ''.join(f'<path fill="{cmap[k]}" d="{"".join(v)}"/>' for k, v in by.items())

def svg_open(W, H, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{label}"><title>{label}</title>')

def kv(pairs, D):
    d = {}
    for t, v in pairs:
        d[round(t / D, 5)] = v
    ks = sorted(d)
    return ';'.join(str(k) for k in ks), ';'.join(str(d[k]) for k in ks)

def anim(attr, pairs, D):
    kt, vals = kv(pairs, D)
    return f'<animate attributeName="{attr}" dur="{D}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vals}"/>'

def write(name, s):
    with open(OUT + name, 'w') as f:
        f.write(s)

# ------------------------------------------------------------------ BANNER

os.makedirs(OUT, exist_ok=True)
USER = 'JellyFishJuggler'
ST = dict(commits=373, prs=4, stars=3, followers=4, repos=32, data=None)

def _get(url, token=None, body=None):
    h = {'User-Agent': 'pixel-readme'}
    if token: h['Authorization'] = 'bearer ' + token
    if body: h['Content-Type'] = 'application/json'
    return urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h), timeout=30).read().decode()

def load_live():
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    data = {}
    if token:
        try:
            q = ('query($u:String!){user(login:$u){followers{totalCount} repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100){totalCount nodes{stargazerCount}} '
                 'contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}')
            r = json.loads(_get('https://api.github.com/graphql', token, json.dumps({'query': q, 'variables': {'u': USER}}).encode()))['data']['user']
            lv = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
            cc = r['contributionsCollection']
            for w in cc['contributionCalendar']['weeks']:
                for d in w['contributionDays']:
                    data[d['date']] = (lv[d['contributionLevel']], d['contributionCount'])
            ST.update(commits=cc['totalCommitContributions'], prs=cc['totalPullRequestContributions'], followers=r['followers']['totalCount'],
                      repos=r['repositories']['totalCount'], stars=sum(n['stargazerCount'] for n in r['repositories']['nodes']))
        except Exception as e:
            print('graphql failed, falling back to scrape:', e); data = {}
    if not data:
        h = _get(f'https://github.com/users/{USER}/contributions')
        tips = dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)</tool-tip>', h))
        for d, i, l in re.findall(r'<td[^>]*data-date="([^"]+)"[^>]*id="(contribution-day-component-\d+-\d+)"[^>]*data-level="(\d)"[^>]*>', h):
            m = re.match(r'(\d+) contribution', tips.get(i, ''))
            data[d] = (int(l), int(m.group(1)) if m else 0)
    ST['data'] = data
    ds = sorted(data)
    best = run = 0
    for d in ds:
        run = run + 1 if data[d][1] > 0 else 0
        best = max(best, run)
    i = len(ds) - 1
    if data[ds[i]][1] == 0: i -= 1
    cur = 0
    while i >= 0 and data[ds[i]][1] > 0: cur += 1; i -= 1
    ST['cur'], ST['best'] = cur, best
    print('streak', cur, 'best', best, 'days', len(ds))

load_live()

MONO = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
GREEN = '#3ddc5f'

def open2(W, H, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{label}"><title>{label}</title>')

def crisp(x): return f'<g shape-rendering="crispEdges">{x}</g>'

def disc(cx, cy, r, cell, color):
    d = []
    n = int(r) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i * i + j * j <= r * r:
                d.append(f'M{cx+i*cell-cell//2} {cy+j*cell-cell//2}h{cell}v{cell}h-{cell}z')
    return f'<path fill="{color}" d="{"".join(d)}"/>'

HERO = {'H': '#ffd23f', 'S': '#ffcc99', 'K': '#111111', 'B': '#6c63ff', 'J': '#2a6fdb', 'W': '#ffffff'}
HERO_ROWS = ['...HHHH...', '..HHHHHH..', '..SSSSSS..', '..SKSSKS..', '..SSSSSS..',
             '.BBBBBBBB.', 'SBBBWWBBBS', 'S.BBBBBB.S', '..BBBBBB..', '..JJ..JJ..', '..KK..KK..']

# ================================================================ SCENE
def scene():
    W, H = 880, 445
    s = [open2(W, H, "Pixel art room: a desk with a monitor that scrolls project commits, a cat, a plant and a sunny window")]
    s.append('<defs><clipPath id="rc"><rect width="880" height="445" rx="18"/></clipPath>'
             '<clipPath id="win"><rect x="42" y="56" width="189" height="149"/></clipPath>'
             '<clipPath id="scr"><rect x="310" y="110" width="280" height="140"/></clipPath>'
             '<linearGradient id="fT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1a33"/><stop offset="1" stop-color="#0c1a33" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="fB" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0c1a33"/><stop offset="1" stop-color="#0c1a33" stop-opacity="0"/></linearGradient></defs>')
    s.append('<g clip-path="url(#rc)"><g shape-rendering="crispEdges">')
    # wall
    s.append('<rect width="880" height="345" fill="#171c2b"/>')
    for x in range(0, 880, 80):
        s.append(f'<rect x="{x}" y="0" width="40" height="345" fill="#1a2032"/>')
    # floor
    s.append('<rect y="345" width="880" height="100" fill="#3a2a22"/><rect y="345" width="880" height="8" fill="#6b4a35"/>')
    for k, y in enumerate([372, 398, 424]):
        s.append(f'<rect y="{y}" width="880" height="3" fill="#2c1f19"/>')
        for x in range(30 + k * 70, 880, 210):
            s.append(f'<rect x="{x}" y="{y-24 if k else 353}" width="3" height="{24 if k else 19}" fill="#2c1f19"/>')
    # window
    s.append('<rect x="26" y="213" width="221" height="12" fill="#6b4a35"/><rect x="34" y="48" width="205" height="165" fill="#10131a"/>')
    s.append('<rect x="42" y="56" width="189" height="149" fill="#7cc4ff"/>')
    s.append('<g clip-path="url(#win)">' + disc(190, 96, 3.6, 8, '#ffd23f').replace('<path', '<path><animate attributeName="opacity" values="1;0.75;1" dur="3s" repeatCount="indefinite"/></path><path', 1)[:0])
    s.append(f'<g>{disc(190, 96, 3.6, 8, "#ffd23f")}<animateTransform attributeName="transform" type="translate" values="0 0;0 4;0 0" dur="5s" repeatCount="indefinite"/></g>')
    cloud = ['..XXX...', '.XXXXXX.', 'XXXXXXXX']
    s.append('<g transform="translate(0,150)"><g><animateTransform attributeName="transform" type="translate" values="-90 0;250 0" dur="26s" repeatCount="indefinite"/>' + sprite(cloud, 0, 0, 8, {'X': '#ffffff'}) + '</g></g>')
    s.append('<g transform="translate(0,78)"><g><animateTransform attributeName="transform" type="translate" values="-90 0;250 0" dur="38s" begin="-14s" repeatCount="indefinite"/>' + sprite(cloud, 0, 0, 6, {'X': '#e8f4ff'}) + '</g></g></g>')
    s.append('<rect x="131" y="56" width="10" height="149" fill="#10131a"/><rect x="42" y="125" width="189" height="10" fill="#10131a"/>')
    # shelves
    for y in (150, 236):
        s.append(f'<rect x="670" y="{y}" width="170" height="8" fill="#6b4a35"/>')
    x = 684
    for w, h, c in [(18, 44, '#e04a2f'), (16, 50, '#ff5a8a'), (16, 46, '#e8691a'), (14, 36, '#3b82c4'), (12, 30, '#6b6b6b')]:
        s.append(f'<rect x="{x}" y="{150-h}" width="{w}" height="{h}" fill="{c}"/><rect x="{x}" y="{150-h+8}" width="{w}" height="3" fill="#00000033"/>')
        x += w + 3
    # sign
    t, px = 'SRIJAN ANAND GUPTA', 4
    tx = (W - tw(t, px)) // 2
    s.append(f'<rect x="{tx-14}" y="20" width="{tw(t,px)+28}" height="56" fill="#1a1410"/><rect x="{tx-10}" y="24" width="{tw(t,px)+20}" height="48" fill="#f3e9d6"/>')
    s.append(tpath(t, tx, 34, px, '#2a2118'))
    # clock
    s.append(disc(808, 60, 8, 4, '#1a1410') + disc(808, 60, 7, 4, '#f3e9d6'))
    s.append('<g transform="translate(808,60)"><rect x="-2" y="-2" width="4" height="4" fill="#1a1410"/>'
             '<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="24s" repeatCount="indefinite"/><rect x="-2" y="-22" width="4" height="22" fill="#1a1410"/></g>'
             '<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="288s" repeatCount="indefinite"/><rect x="-2" y="-14" width="4" height="14" fill="#1a1410"/></g></g>')
    # chair
    s.append('<rect x="586" y="206" width="12" height="96" fill="#262d3b"/><rect x="520" y="300" width="84" height="10" fill="#2a3242"/>'
             '<rect x="556" y="310" width="8" height="30" fill="#262d3b"/><rect x="526" y="340" width="68" height="6" fill="#262d3b"/>')
    # lamp
    s.append('<polygon points="252,170 308,170 336,268 226,268" fill="#f0c24a" opacity="0.07"><animate attributeName="opacity" values="0.05;0.09;0.05" dur="4s" repeatCount="indefinite"/></polygon>')
    s.append('<rect x="262" y="262" width="36" height="8" fill="#3a4255"/><rect x="277" y="168" width="6" height="94" fill="#3a4255"/>'
             '<rect x="252" y="138" width="56" height="30" fill="#f0c24a"/><rect x="252" y="162" width="56" height="6" fill="#d9a92f"/>')
    # monitor
    s.append('<rect x="300" y="100" width="300" height="158" fill="#3a4255"/><rect x="310" y="110" width="280" height="140" fill="#0c1a33"/>'
             '<rect x="440" y="258" width="20" height="8" fill="#3a4255"/><rect x="410" y="264" width="80" height="6" fill="#3a4255"/></g>')
    lines = ['$ git log --oneline', 'ApplyIQ: profile page', 'RepoReader: rerank chunks', 'age_estimator: webcam inference',
             'AQUIS: dashboard polish', 'SightAPI: YOLO11 endpoints', 'ApplyIQ: job tracker', 'Scanly: edge detection',
             'ApplyIQ: auth flow', 'RepoReader: source citations', 'age_estimator: ResNet18 tuning', 'AQUIS: research paper draft']
    LH = 17
    s.append('<g clip-path="url(#scr)"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -%d" dur="%ds" repeatCount="indefinite"/>' % (len(lines) * LH, len(lines) * 1.4))
    for rep in range(2):
        for i, ln in enumerate(lines):
            y = 130 + (rep * len(lines) + i) * LH
            col = '#e6edf3' if ln.startswith('$') else '#6ee787'
            s.append(f'<text x="322" y="{y}" font-family="{MONO}" font-size="11.5" fill="{col}">{ln}</text>')
    s.append('</g></g><rect x="310" y="110" width="280" height="26" fill="url(#fT)"/><rect x="310" y="224" width="280" height="26" fill="url(#fB)"/>')
    s.append('<g shape-rendering="crispEdges">')
    # desk
    s.append('<rect x="250" y="270" width="390" height="14" fill="#6b4a35"/><rect x="256" y="284" width="378" height="10" fill="#52382a"/>'
             '<rect x="262" y="294" width="12" height="51" fill="#52382a"/><rect x="616" y="294" width="12" height="51" fill="#52382a"/>')
    # mug + steam
    s.append('<rect x="606" y="246" width="22" height="24" fill="#e9dfcf"/><rect x="628" y="252" width="8" height="10" fill="#e9dfcf"/>')
    for i, b in enumerate(['0s', '0.9s', '1.8s']):
        s.append(f'<rect x="{612+i*5}" y="238" width="3" height="3" fill="#cfd6e0" opacity="0"><animate attributeName="opacity" values="0;0.9;0" dur="2.7s" begin="{b}" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;{(-1)**i*3} -16" dur="2.7s" begin="{b}" repeatCount="indefinite"/></rect>')
    # plant
    s.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;2 0;0 0;-2 0;0 0" dur="6s" repeatCount="indefinite"/>'
             '<rect x="162" y="254" width="6" height="62" fill="#2f9e44"/>'
             '<rect x="140" y="270" width="22" height="7" fill="#2f9e44"/><rect x="168" y="262" width="26" height="7" fill="#2f9e44"/>'
             '<rect x="142" y="288" width="20" height="7" fill="#237a35"/><rect x="168" y="280" width="24" height="7" fill="#237a35"/></g>')
    s.append('<rect x="134" y="312" width="60" height="8" fill="#b96a46"/><rect x="140" y="320" width="48" height="25" fill="#a0583a"/>')
    # cat
    cat = ['..........X..X', '..........XXXX', '..XXXXXXXXXXXX', '.XXSXXSXXSXXXX', 'XXXXXXXXXXXXXX', 'XX.XXXXXXXXXXX']
    s.append('<g transform="translate(690,309)"><g><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="0 0;0 -2" keyTimes="0;0.5" dur="2.4s" repeatCount="indefinite"/>'
             + sprite(cat, 0, 0, 6, {'X': '#eda55a', 'S': '#c97f35'}) + '<rect x="72" y="12" width="4" height="3" fill="#7a4a1c"/></g></g>')
    for b in ('0s', '1.5s'):
        s.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1;0" dur="3s" begin="{b}" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;8 -38" dur="3s" begin="{b}" repeatCount="indefinite"/>'
                 + tpath('Z', 770, 296, 3, '#8a95a8') + '</g>')
    s.append('</g></g></svg>')
    write2('scene.svg', ''.join(s))

def write2(name, txt):
    with open(OUT + name, 'w') as f:
        f.write(txt)

# ================================================================ PANEL HELPERS
def panel(x, y, w, h):
    return f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1}" height="{h-1}" rx="14" fill="#151b24" stroke="#232d3b"/>'

# ================================================================ ABOUT + STATS
def about():
    W, H = 880, 330
    s = [open2(W, H, 'About Srijan Anand Gupta with GitHub stats')]
    s.append(panel(0, 0, W, 214))
    s.append(crisp(tpath('> ABOUT', 36, 34, 3, GREEN)))
    s.append(f'<text x="36" y="104" font-family="{SANS}" font-weight="700" font-size="34" fill="#f0f6fc">Srijan Anand Gupta</text>')
    s.append(f'<text x="36" y="142" font-family="{SANS}" font-size="18" fill="#c9d1d9">ML &amp; backend engineer. UI/UX designer. Working on ApplyIQ right now.</text>')
    s.append(f'<text x="36" y="188" font-family="{MONO}" font-size="12.5" fill="#8b949e">Greater Noida, Uttar Pradesh  ·  {ST["followers"]} followers  ·  {ST["repos"]} repositories  ·  ★ {ST["stars"]} stars</text>')
    # avatar
    s.append('<rect x="712" y="36" width="132" height="132" fill="#232a36" stroke="#ffffff" stroke-width="4"/>')
    s.append('<g shape-rendering="crispEdges"><g><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="0 0;0 -4" keyTimes="0;0.5" dur="1.2s" repeatCount="indefinite"/>'
             + sprite(HERO_ROWS, 723, 44, 11, HERO) + '</g></g>')
    # stats
    s.append(panel(0, 234, W, 96))
    for i, (v, l) in enumerate([(str(ST['commits']), 'COMMITS'), (str(ST['prs']), 'PULL REQS'), (str(ST['stars']), 'STARS'), (str(ST['best']) + 'D', 'BEST STREAK')]):
        x = 36 + i * 212
        s.append(crisp(tpath(v, x, 254, 5, '#f0f6fc')))
        s.append(f'<text x="{x}" y="314" font-family="{MONO}" font-size="14" letter-spacing="1" fill="#8b949e">{l}</text>')
    s.append('</svg>')
    write2('about.svg', ''.join(s))

# ================================================================ PROJECTS
def identicon(name, color, bg):
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    rows = []
    for r in range(7):
        half = [(h >> (r * 4 + c)) & 1 for c in range(4)]
        rows.append(half + half[:3][::-1])
    cells, blink = [], []
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            if v:
                cells.append((r, c))
    return cells

def projects():
    W = 880
    cw, ch, gap = 432, 170, 16
    projs = [('RepoReader', ['RAG tool that answers questions about', 'any GitHub repo, with source attribution.'], 'Python', '#3b82c4', '#1b3552'),
             ('age_estimator', ['Real-time webcam age prediction with a', 'fine-tuned ResNet18 and FastAPI.'], 'Python', '#3b82c4', '#1b3552'),
             ('AQUIS', ['Full-stack, data-driven UX project and', 'published research paper.'], 'HTML', '#e8532b', '#4a2115'),
             ('ApplyIQ', ['Work in progress.'], 'Python', '#3b82c4', '#1b3552')]
    top = 64
    H = top + 2 * ch + gap
    s = [open2(W, H, 'Projects: RepoReader, age_estimator, AQUIS, ApplyIQ')]
    s.append(crisp(tpath('> PROJECTS', 6, 8, 5, GREEN)))
    x0 = tw('> PROJECTS', 5) + 36
    s.append(f'<line x1="{x0}" y1="26" x2="{W}" y2="26" stroke="#2f3b4d" stroke-dasharray="6 5"/>')
    random.seed(3)
    for i, (name, desc, lang, col, bg) in enumerate(projs):
        x, y = (i % 2) * (cw + gap), top + (i // 2) * (ch + gap)
        s.append(panel(x, y, cw, ch))
        s.append(f'<rect x="{x+16}" y="{y+32}" width="104" height="104" rx="10" fill="{bg}"/>')
        g = []
        cells = identicon(name, col, bg)
        for (r, c) in cells:
            g.append(f'M{x+16+10+c*12} {y+32+10+r*12}h12v12h-12z')
        s.append(f'<g shape-rendering="crispEdges"><path fill="{col}" d="{"".join(g)}"/>')
        for (r, c) in random.sample(cells, 2):
            s.append(f'<rect x="{x+26+c*12}" y="{y+42+r*12}" width="12" height="12" fill="{bg}"><animate attributeName="opacity" values="0;0;1;0" dur="{random.choice([2.4,3.1,3.7])}s" repeatCount="indefinite"/></rect>')
        s.append('</g>')
        s.append(f'<text x="{x+140}" y="{y+46}" font-family="{MONO}" font-weight="700" font-size="16" fill="#f0f6fc">{name}</text>')
        for k, ln in enumerate(desc):
            s.append(f'<text x="{x+140}" y="{y+76+k*20}" font-family="{SANS}" font-size="13" fill="#8b949e">{ln}</text>')
        s.append(f'<text x="{x+140}" y="{y+148}" font-family="{MONO}" font-size="15" fill="{GREEN}">★ 0</text>')
        s.append(f'<rect x="{int(x+cw-16-len(lang)*7.9-18)}" y="{y+137}" width="10" height="10" fill="{col}"/><text x="{x+cw-16}" y="{y+148}" text-anchor="end" font-family="{MONO}" font-size="13" fill="#8b949e">{lang}</text>')
    s.append('</svg>')
    write2('projects.svg', ''.join(s))

# ================================================================ ACTIVITY
def activity():
    data = ST['data']
    ds = sorted(data)
    W, H = 880, 280
    cols, pitch, cell = 26, 20, 16
    last = datetime.date.fromisoformat(ds[-1])
    lastcol_row = (last.weekday() + 1) % 7
    first = last - datetime.timedelta(days=lastcol_row + 7 * (cols - 1))
    colors = ['#1c2230', '#0e5a2c', '#157a3a', '#27a34a', '#3ddc5f']
    s = [open2(W, H, 'GitHub contribution activity over the last 26 weeks')]
    s.append(panel(0, 0, W, H))
    s.append(crisp(tpath('> ACTIVITY', 36, 30, 3, GREEN)))
    s.append('<g shape-rendering="crispEdges">')
    for c in range(cols):
        for r in range(7):
            d = first + datetime.timedelta(days=c * 7 + r)
            if d > last:
                continue
            lvl = data.get(d.isoformat(), (0, 0))[0]
            s.append(f'<rect x="{36+c*pitch}" y="{80+r*pitch}" width="{cell}" height="{cell}" fill="{colors[lvl]}"><animate attributeName="opacity" values="1;0.5;1" dur="3.4s" begin="{c*0.09:.2f}s" repeatCount="indefinite"/></rect>')
    s.append('</g>')
    tot = sum(v[1] for v in data.values())
    for i, (l, v) in enumerate([('CURRENT STREAK', f"{ST['cur']} day" + ('' if ST['cur'] == 1 else 's')), ('BEST STREAK', f"{ST['best']} days"), ('THIS YEAR', str(tot))]):
        y = 88 + i * 60
        s.append(f'<text x="620" y="{y}" font-family="{MONO}" font-size="12" letter-spacing="1" fill="#8b949e">{l}</text>')
        s.append(f'<text x="620" y="{y+28}" font-family="{SANS}" font-weight="700" font-size="26" fill="#f0f6fc">{v}</text>')
    s.append('</svg>')
    write2('activity.svg', ''.join(s))

scene(); about(); projects(); activity()
print(sorted(os.listdir(OUT)))
