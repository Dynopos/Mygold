"""Jana laman agen daripada index.html (laman induk).

Cara guna:  python3 tools/build-agents.py
Setiap agen dalam agents.json dapat folder /<slug>/index.html.
Kandungan bersama (produk, kuiz, FAQ, dll.) diambil dari index.html,
jadi ubah index.html dahulu, kemudian jalankan skrip ini semula.
"""
import json, os, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = {
    "name": "Wan Nur Zakiah",
    "role": "Consultant / Leader MySmartGold",
    "wa": "601139931404",
    "ref": "https://mysmartgold.biz/Qie",
    "photo": "assets/wan-nur-zakiah.jpg",
}

THEMES = {
    "purple": {
        "colors": {
            "#0b2a5b": "#3b0f6b", "#163d7a": "#5b21a6", "#071c3e": "#1e0636",
            "rgba(11,42,91": "rgba(59,15,107", "rgba(5,15,35": "rgba(20,5,35",
            "#e6ecf7": "#efe6fa", "#eef2f9": "#f3ecfb", "#d6def0": "#e1d4f2",
            "#aab6cc": "#bfaed6", "#f5f7fb": "#f8f4fd", "#dde3ee": "#e6dbf3",
            "#1b2333": "#221a2e", "#5a6475": "#625a70",
        },
        "css": ".hero::after{content:\"\";position:absolute;inset:0;z-index:-1;pointer-events:none;"
               "background:radial-gradient(ellipse 80% 55% at 50% 105%,rgba(124,58,237,.45),transparent 70%)}",
    },
}


def build(agent, src):
    s = src
    name, role = agent["name"], agent["role"]
    ref = agent.get("ref") or ""
    wa = agent.get("wa") or ""

    # Nama & jawatan
    s = s.replace(MASTER["role"], role).replace(MASTER["name"], name)
    s = s.replace(urllib.parse.quote(MASTER["name"]), urllib.parse.quote(name))

    # Link referral kedua (pilihan): dua butang dalam kad wakil
    ref2 = agent.get("ref2") or ""
    if ref and ref2:
        show = lambda u: u.replace("https://", "").replace("www.", "")
        old = ('<a class="btn btn-primary" href="%s" target="_blank" rel="noopener">Daftar Melalui Link Saya</a>\n'
               '        <small>%s</small>') % (MASTER["ref"], MASTER["ref"].replace("https://", ""))
        assert old in s, "kad wakil berubah"
        new = ('<div class="rep-links">\n'
               '          <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">Daftar Melalui Link 1</a>\n'
               '          <small>%s</small>\n'
               '          <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">Daftar Melalui Link 2</a>\n'
               '          <small>%s</small>\n'
               '        </div>') % (ref, show(ref), ref2, show(ref2))
        s = s.replace(old, new)
        s = s.replace("</style>", "  .rep-wide .rep-links{grid-column:3;grid-row:1/3;display:grid;gap:4px;text-align:center}\n"
                      "  .rep-wide .rep-links small{grid-column:auto;margin:0 0 8px}\n"
                      "  @media (max-width:720px){.rep-wide .rep-links small{margin:0 0 10px}}\n</style>", 1)

    # Link referral (paparan & pautan)
    ref_show = ref.replace("https://", "").replace("www.", "") if ref else "link pendaftaran"
    s = s.replace(MASTER["ref"], ref or "#")
    s = s.replace(MASTER["ref"].replace("https://", ""), ref_show)

    # WhatsApp
    s = s.replace(MASTER["wa"], wa or "60")

    # Gambar agen
    if agent.get("photo"):
        s = s.replace(MASTER["photo"], agent["photo"])
    else:
        s = re.sub(r'<img class="avatar" src="%s"[^>]*>' % re.escape(MASTER["photo"]),
                   '<div class="avatar" role="img" aria-label="%s">%s</div>' % (name, agent["initials"]), s)

    # Gambar latar hero (pilihan), dipudarkan di tepi supaya tiada bucu petak
    if agent.get("hero"):
        s = s.replace("assets/hero-logo.jpg", agent["hero"])
        s = s.replace("</style>", "  .hero::before{-webkit-mask-image:radial-gradient(circle closest-side,#000 60%,transparent);"
                      "mask-image:radial-gradient(circle closest-side,#000 60%,transparent);background-size:auto 100%;background-position:center}\n"
                      "  @media (max-width:720px){.hero::before{background-size:auto 62%;background-position:center 6%;"
                      "-webkit-mask-image:radial-gradient(circle at 50% 22%,#000 30%,transparent 62%);mask-image:radial-gradient(circle at 50% 22%,#000 30%,transparent 62%)}}\n</style>", 1)

    # Laluan aset (folder agen satu tingkat di bawah)
    s = s.replace('"assets/', '"../assets/').replace("url(\"assets/", "url(\"../assets/")

    # Tema
    th = THEMES.get(agent.get("theme"))
    if th:
        for a, b in th["colors"].items():
            s = s.replace(a, b)
        s = s.replace("</style>", "  " + th["css"] + "\n</style>", 1)

    # Belum lengkap: jangan diindeks enjin carian
    if not (ref and wa):
        s = s.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n<meta name=\"robots\" content=\"noindex\">", 1)
    return s


def main():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    agents = json.load(open(os.path.join(ROOT, "agents.json"), encoding="utf-8"))
    for a in agents:
        out = os.path.join(ROOT, a["slug"])
        os.makedirs(out, exist_ok=True)
        html = build(a, src)
        for left in (MASTER["name"], "biz/Qie", MASTER["wa"]):
            assert left not in html, (a["slug"], left)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
        print("OK", a["slug"], "lengkap" if a.get("ref") and a.get("wa") else "(belum ada WA/link referral)")


if __name__ == "__main__":
    main()
