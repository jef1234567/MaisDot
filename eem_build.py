"""Déclinaison EEM (École d'état-major) de MaisDot : appelée par build.py, écrit dans eem/.
Même source que MaisDot ; seuls changent l'habillage, les clés d'enregistrement (travaux séparés)
et l'exercice VIENNE (énoncé pour tous, corrigé dans la seule version professeur).
Chaque remplacement est contrôlé : si la source change et qu'un repère disparaît, le build s'arrête."""
import base64, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
E = ROOT / "src" / "eem"
OUT = ROOT / "eem"
CHARTE = json.loads((E / "charte.json").read_text(encoding="utf-8"))
MIME = {".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml", ".jpg": "image/jpeg"}


def insigne():
    return next((E / ("insigne" + x) for x in MIME if (E / ("insigne" + x)).exists()), None)


def logo_uri():
    p = insigne()
    if p:
        return f"data:{MIME[p.suffix]};base64," + base64.b64encode(p.read_bytes()).decode()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect x="4" y="4" width="112" height="112" rx="12" fill="{CHARTE["marque"]}" '
           f'stroke="{CHARTE["filet"]}" stroke-width="4"/><text x="60" y="75" text-anchor="middle" font-family="Georgia,serif" font-weight="700" '
           f'font-size="42" fill="#fff">EEM</text></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def rep(s, a, b, n=1):
    c = s.count(a)
    assert c == n, f"repère EEM trouvé {c} fois au lieu de {n} : {a[:80]}"
    return s.replace(a, b)


# Règles CSS où le rouge a un sens (ennemi, erreur, risque, non acquis, suppression) : elles restent rouges.
SENS = re.compile(r"\.eni|\.bad|\.v\.m|\.mc\.r|\.ri\b|\.err|\.danger|\.extop\.low|\.t-ri|\.cls-na|\.cls-nav-na|\.cls-bn")


def css(h):
    i, j = h.index("<style>"), h.index("</style>")

    def rule(m):
        sel, body = m.group(1), m.group(2)
        if ":root" in sel or SENS.search(sel):
            return m.group(0)
        return sel + "{" + body.replace("var(--rouge", "var(--mq").replace("#7E0C16", CHARTE["marque_fonce"]) + "}"
    c = re.sub(r"([^{}]+)\{([^{}]*)\}", rule, h[i:j])
    c = rep(c, ":root{--rouge:", f":root{{--mq:{CHARTE['marque']};--mq-f:{CHARTE['marque_fonce']};--mq-c:{CHARTE['marque_clair']};--rouge:")
    c = rep(c, "linear-gradient(90deg,var(--encre),#2C3138)", f"linear-gradient(90deg,{CHARTE['bandeau_debut']},{CHARTE['bandeau_fin']})")
    c = rep(c, "border-bottom:4px solid var(--mq)}", f"border-bottom:4px solid {CHARTE['filet']}}}")
    c = rep(c, ".bar>i{display:block;height:100%;background:var(--mq)", f".bar>i{{display:block;height:100%;background:{CHARTE['filet']}")
    c += "header .prog .btn.s{padding:4px 10px;min-height:30px;margin:6px 6px 0 0}\n@media(max-width:820px){header .prog .btn.s{margin-top:0}}\n"
    return h[:i] + c + h[j:]


CAS_FR = "Pour créer un cas : remplis les gabarits avec ta solution (ou active l’exemple VIENNE), puis"
GEN_FR = " Active l’exemple VIENNE pour comparer avec un corrigé proposé, à valider."


def habille(h, mode):
    """h : page assemblée avec __LOGO__, clés et textes ESORSEM. mode : libre | eleve | prof"""
    h = css(h)
    h = rep(h, 'alt="Insigne ESORSEM" src="data:image/webp;base64,__LOGO__"', f'alt="{"Insigne EEM" if insigne() else "EEM"}" src="{logo_uri()}"')
    h = rep(h, "ESORSEM · Niveaux 3 et 4 (brigade – GTIA)", "EEM · Niveaux 3 et 4 (brigade – GTIA)")
    h = rep(h, 'content="#1E2227"', f'content="{CHARTE["bandeau_debut"]}"')
    # enregistrements séparés de ceux de MaisDot (même site, même poste)
    h = h.replace('"medot-esorsem-', '"medot-eem-').replace('"maisdot-classroom-"+CLS_MODE', '"maisdot-eem-classroom-"+CLS_MODE')
    # vidéos partagées avec MaisDot (dossier parent) ; sinon dossier videos/ posé à côté du fichier
    h = rep(h, 'src="videos/${f}.mp4" onerror="this.parentNode.classList.add(\'err\')"',
            'src="../videos/${f}.mp4" onerror="if(this.dataset.r)this.parentNode.classList.add(\'err\');else{this.dataset.r=1;this.src=\'videos/${f}.mp4\';this.load()}"')
    # couleurs de marque hors feuille de style : schéma du cycle, documents Word et fiches
    h = rep(h, 'const fill=reu?"#B3121F":', f'const fill=reu?"{CHARTE["marque"]}":')
    h = rep(h, 'stroke=reu?"#7E0C16":', f'stroke=reu?"{CHARTE["marque_fonce"]}":')
    h = h.replace("h1{color:#7E0C16", "h1{color:" + CHARTE["marque_fonce"]).replace("h2{color:#B3121F", "h2{color:" + CHARTE["marque"]).replace("h2{color:#7E0C16", "h2{color:" + CHARTE["marque_fonce"])
    titre = {"libre": "MaisDot EEM – Parcours d’apprentissage de la MEDOT", "eleve": "MaisDot Classroom EEM – version élève", "prof": "MaisDot Classroom EEM – version professeur"}[mode]
    h = re.sub(r"<title>[^<]*</title>", f"<title>{titre}</title>", h, count=1)
    if mode != "libre":
        h = rep(h, 'PDB_NAME="maisdot-classroom-prof"', 'PDB_NAME="maisdot-eem-classroom-prof"')
        h = rep(h, '"MaisDot Classroom · version élève":"MaisDot Classroom · version professeur"', '"EEM · MaisDot Classroom · version élève":"EEM · MaisDot Classroom · version professeur"')
        h = rep(h, "Par exemple : ESORSEM 2026-2027", "Par exemple : EEM 2026-2027")
    if mode != "prof":
        # plus d'exemple à activer : retirer les invitations à le faire
        h = rep(h, CAS_FR, CAS_FR.replace(" (ou active l’exemple VIENNE)", ""))
        h = rep(h, GEN_FR, "")
    return h


def dico(D, mode):
    """Traductions des textes propres à l'EEM, déduites des traductions déjà relues."""
    for k in [k for k in D if "ESORSEM" in k and k != "ESORSEM"]:
        D[k.replace("ESORSEM", "EEM")] = D[k].replace("ESORSEM", "EEM")
    titre = D["MEDOT – Parcours d’apprentissage"]
    D["MaisDot EEM – Parcours d’apprentissage de la MEDOT"] = titre.replace("MEDOT", "MaisDot EEM", 1) + " (MEDOT)"
    for v in ("élève", "professeur"):
        k = f"MaisDot Classroom · version {v}"
        if k in D:
            D["EEM · " + k] = "EEM · " + D[k]
            D[f"MaisDot Classroom EEM – version {v}"] = D[k].replace(" · ", " EEM – ")
    if mode != "prof":
        long = next(k for k in D if k.startswith("en haut de l’écran. Quand tu as avancé"))
        D["en haut de l’écran."] = D[long].split(". ")[0] + "."
        for k in [k for k in D if "(ou active l’exemple VIENNE)" in k]:
            v, n = re.subn(r"\s*\([^()]*VIENNE[^()]*\)", "", D[k], count=1)
            assert n == 1, k
            D[k.replace(" (ou active l’exemple VIENNE)", "")] = v
        for k in [k for k in D if k.endswith(GEN_FR)]:
            v = D[k].split(". ")
            assert len(v) == 2 and "VIENNE" in v[1], D[k]
            D[k[:-len(GEN_FR)]] = v[0] + "."


def annexes():
    """Manifeste et service worker de l'appli EEM, déduits de ceux de MaisDot."""
    OUT.mkdir(exist_ok=True)
    m = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    m.update(name="MaisDot EEM – Parcours d’apprentissage de la MEDOT", short_name="MaisDot EEM", theme_color=CHARTE["bandeau_debut"])
    (OUT / "manifest.webmanifest").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s = (ROOT / "sw.js").read_text(encoding="utf-8")
    s = rep(s, '"maisdot-v"', '"maisdot-eem-v"')
    (OUT / "sw.js").write_text(rep(s, "/* MaisDot –", "/* Généré par build.py. MaisDot EEM –"), encoding="utf-8")
