"""Déclinaison EEM (École d'état-major) de MaisDot : appelée par build.py, écrit eem/index.html.
Même source que MaisDot ; changent l'habillage et les clés d'enregistrement (travaux séparés).
Retirés : tout l'exercice VIENNE (énoncé, corrigé, sigles) et tout ce qui relève du professeur ou de l'instructeur.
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
    return h[:i] + c + h[j:]


# Ce qui ne doit subsister nulle part dans le fichier livré (page, modules, traductions)
INTERDIT = re.compile(r"VIENNE|CHARENTE|MINOS\b|\((?:AZ|MI)\)|CONDAC|VERTEUIL|DEMO_SITU|[Cc]lassroom"
                      r"|[Ii]nstructeur|[Pp]rofesseur|CLS_MODE|ESORSEM ·|corrigé retiré")

LI = " Pour voir un exemple sur le thème VIENNE (33(AZ)BB, propositions à valider), active <b>« Exemple VIENNE »</b> en haut de l’écran : tes saisies ne sont pas touchées."
NOTE = "Cas VIENNE (ou ton propre cas) : caractérise"
BUT = ", puis les appliquer au cas VIENNE."
# Textes nouveaux : (français, {langue: traduction})
NEUF = {
    "Sur ton cas : caractérise la coupure et l’obstacle, organise les points de passage, puis articule la brigade pour le bréchage.": None,  # déduit de la note d'origine
    "Concevoir le franchissement d’une coupure et l’ouverture de brèches dans un système d’obstacles battu par les feux.": {
        "en": "Design the crossing of a gap and the breaching of lanes through an obstacle system covered by fire.",
        "it": "Concepire il forzamento di un'interruzione e l'apertura di varchi in un sistema di ostacoli battuto dal fuoco.",
        "es": "Concebir el paso de un curso de agua y la apertura de brechas en un sistema de obstáculos batido por el fuego.",
        "ar": "تصميم عبور مانع مائي وفتح ثغرات في منظومة موانع مغطاة بالنيران.",
        "de": "Den Übergang über ein Gewässerhindernis und das Öffnen von Gassen in einem durch Feuer überwachten Sperrsystem planen."},
    "Tes saisies restent dans ce navigateur. Pour changer de poste :": {
        "en": "Your entries stay in this browser. To change workstation:",
        "it": "I tuoi inserimenti restano in questo browser. Per cambiare postazione:",
        "es": "Tus datos permanecen en este navegador. Para cambiar de puesto:",
        "ar": "تبقى مُدخلاتك في هذا المتصفح. لتغيير الجهاز:",
        "de": "Deine Eingaben bleiben in diesem Browser. Um den Arbeitsplatz zu wechseln:"},
}


def coupe(s, a, b, par=""):
    """Remplace le passage qui va de a (inclus) à b (exclu)."""
    assert s.count(a) == 1, f"repère EEM trouvé {s.count(a)} fois : {a[:80]}"
    i = s.index(a)
    return s[:i] + par + s[s.index(b, i):]


def sans_comm(s):
    return re.sub(r"(?ms)^/\*.*?\*/[ \t]*\n", lambda m: "" if INTERDIT.search(m.group(0)) else m.group(0), s)


def page(h):
    """app.html : retire l'exemple, le chargeur de cas et les crochets de MaisDot Classroom."""
    h = rep(h, '<label class="demo-sw"><input type="checkbox" id="demoSw"> Exemple VIENNE</label>', "")
    h = coupe(h, '<div id="demoBanner"', '<div class="wrap">')
    h = rep(h, LI, "")
    h = coupe(h, ' <div class="card"><h3>Cas concret (instructeur)</h3>', ' <div class="card"><h3>Sauvegarde</h3>')
    h = rep(h, "Pour changer de poste ou les rendre à l’instructeur :", "Pour changer de poste :")
    h = coupe(h, "/* ============ CAS CONCRET (instructeur)", "/* ============ EXAMEN BLANC", 'function corrige(){return "";}\n')
    h = coupe(h, "/* ============ CRÉER UN CAS (instructeur)", "/* ============ FOCUS, HAUTEUR")
    h = coupe(h, 'const dsw=document.getElementById("demoSw")', "function toggleNav(", "\n")
    h = rep(h, "if(DEMO_ON)setDemo(false);", "", 2)
    h = rep(h, "let DEMO_ON=false,USER=null;", "let USER=null;")
    h = rep(h, "if(DEMO_ON)return;", "")
    h = coupe(h, 'if(typeof DEMO_P2!=="undefined"){', "const KEY=")
    h = rep(h, "renderCas();", "")
    h = rep(h, 'if(typeof clsInit==="function")clsInit();', "")
    h = coupe(h, ' if(typeof CLS_GATE==="function")', "\n")
    h, n = re.subn(r'typeof CLS_MODE!=="undefined"\?"maisdot-classroom-"\+CLS_MODE\+"[^"]*":', "", h)
    assert n == 2, n
    h = rep(h, '&&typeof CLS_MODE==="undefined"', "")
    h = rep(h, "/*__CLS_MODE__*/\n", "\n")
    h = rep(h, " ; pas pour MaisDot Classroom */", " */")
    h = rep(h, "/*__classroom.js__*/\n", "")
    h = rep(h, '["BRICHAR","Brigade blindée MINOS (exemple VIENNE)"],["BRIMECA","Brigade mécanisée MINOS (exemple VIENNE)"],', "")
    h = rep(h, " (exemple VIENNE)", "", 3)
    return sans_comm(h)


def source(nom, s):
    """Modules src/*.js, une fois le corrigé retiré."""
    if nom == "demo.js":
        return ""
    s = s.replace("/* corrigé retiré (version élève) */", "")
    if nom == "genie.js":
        s = coupe(s, ',\n {h:"Cas VIENNE : énoncé de l’exercice"', "],\n vig:")
        s = rep(s, BUT, ".")
        s = rep(s, NOTE, "Sur ton cas : caractérise")
    return sans_comm(s)


def habille(h):
    """h : page assemblée avec __LOGO__, clés et textes ESORSEM."""
    h = css(h)
    h = rep(h, 'alt="Insigne ESORSEM" src="data:image/webp;base64,__LOGO__"', f'alt="{"Insigne EEM" if insigne() else "EEM"}" src="{logo_uri()}"')
    h = rep(h, "ESORSEM · Niveaux 3 et 4 (brigade – GTIA)", "EEM · Niveaux 3 et 4 (brigade – GTIA)")
    h = rep(h, 'content="#1E2227"', f'content="{CHARTE["bandeau_debut"]}"')
    # enregistrements séparés de ceux de MaisDot (même site, même poste)
    h = h.replace('"medot-esorsem-', '"medot-eem-')
    # vidéos partagées avec MaisDot (dossier parent) ; sinon dossier videos/ posé à côté du fichier
    h = rep(h, 'src="videos/${f}.mp4" onerror="this.parentNode.classList.add(\'err\')"',
            'src="../videos/${f}.mp4" onerror="if(this.dataset.r)this.parentNode.classList.add(\'err\');else{this.dataset.r=1;this.src=\'videos/${f}.mp4\';this.load()}"')
    # couleurs de marque hors feuille de style : schéma du cycle, documents Word et fiches
    h = rep(h, 'const fill=reu?"#B3121F":', f'const fill=reu?"{CHARTE["marque"]}":')
    h = rep(h, 'stroke=reu?"#7E0C16":', f'stroke=reu?"{CHARTE["marque_fonce"]}":')
    h = h.replace("h1{color:#7E0C16", "h1{color:" + CHARTE["marque_fonce"]).replace("h2{color:#B3121F", "h2{color:" + CHARTE["marque"])
    return re.sub(r"<title>[^<]*</title>", "<title>MaisDot EEM – Parcours d’apprentissage de la MEDOT</title>", h, count=1)


def dico(D, lang, garde):
    """Traductions propres à l'EEM, déduites des traductions déjà relues quand c'est possible, puis retrait
    de toute entrée liée à l'exercice ou au professeur. garde : textes réellement présents dans l'outil."""
    for k in [k for k in D if "ESORSEM" in k and k != "ESORSEM"]:
        D[k.replace("ESORSEM", "EEM")] = D.pop(k).replace("ESORSEM", "EEM")
    titre = D["MEDOT – Parcours d’apprentissage"]
    D["MaisDot EEM – Parcours d’apprentissage de la MEDOT"] = titre.replace("MEDOT", "MaisDot EEM", 1) + " (MEDOT)"
    k = next(k for k in D if k.startswith(": les gabarits de l’étape, à remplir sur un cas. Pour voir un exemple"))
    D[": les gabarits de l’étape, à remplir sur un cas."] = re.split(r"(?<=\.) ", D[k])[0]
    for k in [k for k in D if k.endswith(" (exemple VIENNE)")]:
        D[k[:-len(" (exemple VIENNE)")]] = re.sub(r"\s*\([^()]*VIENNE[^()]*\)$", "", D[k])
    note, *autres = NEUF
    v = D[note.replace("Sur ton cas :", "Cas VIENNE (ou ton propre cas) :")]
    D[note] = {"en": "On your case:", "it": "Sul tuo caso:", "es": "Sobre tu caso:", "ar": "على حالتك:", "de": "An deinem Fall:"}[lang] + v[v.index(":") + 1:]
    for k in autres:
        D[k] = NEUF[k][lang]
    for k in [k for k in D if INTERDIT.search(k) or INTERDIT.search(D[k])]:
        assert k not in garde, f"texte encore affiché mais traduction interdite ({lang}) : {k[:90]} => {D[k][:90]}"
        del D[k]


def controle(h):
    m = INTERDIT.search(re.sub(r"base64,[A-Za-z0-9+/=]+", "", h))
    assert not m, "reste à retirer : " + h[max(0, m.start() - 80):m.end() + 80] if m else ""


def annexes():
    """Manifeste et service worker de l'appli EEM, déduits de ceux de MaisDot."""
    OUT.mkdir(exist_ok=True)
    m = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    m.update(name="MaisDot EEM – Parcours d’apprentissage de la MEDOT", short_name="MaisDot EEM", theme_color=CHARTE["bandeau_debut"])
    (OUT / "manifest.webmanifest").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s = (ROOT / "sw.js").read_text(encoding="utf-8")
    s = rep(s, '"maisdot-v"', '"maisdot-eem-v"')
    (OUT / "sw.js").write_text(rep(s, "/* MaisDot –", "/* Généré par build.py. MaisDot EEM –"), encoding="utf-8")
