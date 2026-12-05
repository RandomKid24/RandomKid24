#!/usr/bin/env python3
"""Generate assets/stats.svg from the GitHub GraphQL API. Env: GH_TOKEN. Stdlib only."""
import json, os, urllib.request
U = os.environ.get("GH_USER", "RandomKid24")
Q = """query($u:String!){user(login:$u){repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{languages(first:6,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
contributionsCollection{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q, "variables": {"u": U}}).encode(),
                             {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
u = json.load(urllib.request.urlopen(req))["data"]["user"]
cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]
langs = {}
for r in u["repositories"]["nodes"]:
    for e in r["languages"]["edges"]:
        n = e["node"]; l = langs.setdefault(n["name"], [0, n["color"] or "#888"]); l[0] += e["size"]
top = sorted(langs.items(), key=lambda x: -x[1][0])[:6]; tot = sum(v[0] for _, v in top)
# language bar
x, bar, leg = 0, [], []
for i, (n, (s, c)) in enumerate(top):
    w = round(s / tot * 400, 1)
    bar.append(f'<rect x="{x}" y="0" width="{w}" height="10" fill="{c}"/>'); x += w
    leg.append(f'<g transform="translate({(i%2)*130},{(i//2)*22})"><circle cx="5" cy="5" r="5" fill="{c}"/><text x="16" y="9" class="s">{n} {s/tot*100:.0f}%</text></g>')
# heatmap
days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
mx = max(days + [1]); cells = []
for wi, w in enumerate(cal["weeks"]):
    for di, d in enumerate(w["contributionDays"]):
        c = d["contributionCount"]; lv = 0 if c == 0 else min(4, 1 + int(c / mx * 3.99))
        cells.append(f'<rect x="{wi*14}" y="{di*14}" width="11" height="11" rx="2.5" class="h{lv}" style="animation-delay:{wi*25}ms"/>')
hw = len(cal["weeks"]) * 14
def stat(x, v, l): return f'<text x="{x}" y="0" class="v">{v}</text><text x="{x}" y="20" class="s">{l}</text>'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="340" viewBox="0 0 880 340" role="img" aria-label="GitHub activity for {U}">
<style>
:root{{--bg:#0D1117;--fg:#F0F6FC;--mut:#8B949E;--h0:#ffffff12;--h1:#12307a;--h2:#1A5BFF;--h3:#12c2a0;--h4:#00FFC2}}
@media (prefers-color-scheme:light){{:root{{--bg:#F6F8FA;--fg:#0D1117;--mut:#57606A;--h0:#0d11170f;--h1:#b6c9ff;--h2:#5b8cff;--h3:#1A5BFF;--h4:#0b3ccf}}}}
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.v{{font-size:34px;font-weight:800;fill:var(--fg)}}.s{{font-size:12px;fill:var(--mut)}}.t{{font-size:12px;fill:var(--mut);letter-spacing:2px}}
.h0{{fill:var(--h0)}}.h1{{fill:var(--h1)}}.h2{{fill:var(--h2)}}.h3{{fill:var(--h3)}}.h4{{fill:var(--h4)}}
rect[class^=h]{{opacity:0;animation:f .5s ease-out forwards}}@keyframes f{{to{{opacity:1}}}}
.b{{transform-origin:0 0;animation:g 1.2s cubic-bezier(.2,.8,.2,1) both}}@keyframes g{{from{{transform:scaleX(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}rect[class^=h]{{opacity:1}}}}
</style>
<rect width="880" height="340" rx="14" fill="var(--bg)"/><rect x=".5" y=".5" width="879" height="339" rx="14" fill="none" stroke="#1A5BFF" stroke-opacity=".5"/>
<g transform="translate(48,70)">{stat(0, cc["totalCommitContributions"], "commits, last 12 months")}{stat(220, cal["totalContributions"], "contributions")}{stat(380, u["repositories"]["totalCount"], "public repos")}</g>
<g transform="translate(570,48)"><text class="t" y="0">LANGUAGES</text><g transform="translate(0,16)" class="b"><clipPath id="c"><rect width="262" height="10" rx="5"/></clipPath><g clip-path="url(#c)"><g transform="scale({262/400},1)">{"".join(bar)}</g></g></g><g transform="translate(0,48)">{"".join(leg)}</g></g>
<g transform="translate(48,196)"><text class="t" y="0">CONTRIBUTIONS · LAST 12 MONTHS</text><g transform="translate(0,16)">{"".join(cells)}</g></g>
</svg>'''
os.makedirs("assets", exist_ok=True); open("assets/stats.svg", "w").write(svg)
print("ok", cc["totalCommitContributions"], cal["totalContributions"], hw)
