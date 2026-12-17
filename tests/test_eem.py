#!/usr/bin/env python3
"""Contrôles propres à la déclinaison EEM : corrigé absent, textes et traductions, travaux séparés de MaisDot,
vidéos partagées, appli installée (caches distincts). Exécution : python3 tests/test_eem.py
Jeu complet : MAISDOT_CIBLE=eem python3 tests/test_app.py ; MAISDOT_CIBLE=eem python3 tests/test_classroom.py"""
import functools, http.server, json, pathlib, sys, threading, subprocess
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
KO = []


def ck(c, m):
    print("OK  " if c else "KO  ", m)
    if not c:
        KO.append(m)


# --- contenu des fichiers : aucune phrase du corrigé dans les versions stagiaires
src = (ROOT / "build.py").read_text(encoding="utf-8").split("eem_build.annexes()")[0]
g = {"__file__": str(ROOT / "build.py"), "__name__": "b"}
exec(compile(src, "build.py", "exec"), g)
longs = {s for s in g["demo_strings"]() if len(s) > 60}
kept = "\n".join(g["strip_corrige"](f, (g["SRC"] / f).read_text(encoding="utf-8")) for f in g["FILES"]) + (g["SRC"] / "app.html").read_text(encoding="utf-8")
longs = {s for s in longs if s not in kept and json.dumps(s, ensure_ascii=False)[1:-1] not in kept}
prof = (ROOT / "eem/classroom-professeur.html").read_text(encoding="utf-8")
for f in ("index.html", "classroom-eleve.html"):
    h = (ROOT / "eem" / f).read_text(encoding="utf-8")
    n = [s for s in longs if s in h]
    ck(len(longs) > 100 and not n, f"{f} : aucune des {len(longs)} phrases longues du corrigé ({n[:2]})")
ck(sum(s in prof for s in longs) > 100, "classroom-professeur.html : corrigé présent")


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f"http://127.0.0.1:{srv.server_port}/"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context()
    p = c.new_page()
    err = []
    p.on("pageerror", lambda e: err.append(str(e)))
    p.goto(U + "index.html"); p.wait_for_selector("#navList a")
    p.evaluate("S.v.mis={bat:'ESORSEM'};save()")
    p.evaluate("navigator.serviceWorker.ready.then(()=>1)")
    p.goto(U + "eem/index.html"); p.wait_for_selector("#navList a")
    ck(p.evaluate("!S.v.mis"), "travaux séparés de ceux de MaisDot")
    ck("EEM" in p.inner_text("header") and "ESORSEM" not in p.inner_text("header") and "EEM" in p.title(), "en-tête et titre EEM")
    ck(p.evaluate("Object.keys(DEMO.v).length+DEMO.tcidr.length") == 0 and p.locator("#demoSw").count() == 0, "pas d'exemple corrigé")
    t = p.inner_text("#main")
    ck("Sujet VIENNE" in t and "xemple VIENNE" not in t, "accueil : renvoi au sujet VIENNE")
    p.click("#sujetBtn"); ck("SITUATION GÉNÉRALE" in p.inner_text("#modal") and "AVERTISSEMENT" not in p.inner_text("#modal"), "sujet VIENNE")
    p.evaluate("closeModal()")
    p.wait_for_timeout(1500)
    p.evaluate("navigator.serviceWorker.getRegistration('./').then(r=>r&&r.scope)")
    ks = p.evaluate("caches.keys()")
    ck("maisdot-v1" in ks and "maisdot-eem-v1" in ks, f"caches distincts : {ks}")
    vids = p.evaluate("Object.values(VID).flat().map(v=>v[0])")
    ck(all((ROOT / "videos" / (v + ".mp4")).exists() for v in vids), f"{len(vids)} vidéos trouvées")
    ck(p.evaluate("document.querySelector('#main video').getAttribute('src')").startswith("../videos/"), "vidéos du dossier partagé")
    c.set_offline(True); p.reload(); p.wait_for_selector("#navList a"); ck("EEM" in p.title(), "fonctionne hors connexion"); c.set_offline(False)
    # poste hors ligne : eem/index.html copié seul avec videos/ à côté
    for l in ("en", "it", "es", "ar", "de"):
        p.evaluate(f"localStorage.setItem('medot-eem-lang','{l}')"); p.reload(); p.wait_for_selector("#navList a"); p.wait_for_timeout(250)
        t = p.inner_text("header") + p.inner_text("#main")
        ck("Parcours" not in p.title() + t and "Le sujet d" not in t and "en haut de l’écran" not in t and "Pour créer un cas" not in t, f"textes EEM traduits ({l})")
    ck(not err, "erreurs JS : " + "; ".join(err[:3]))
    b.close()
print("ÉCHEC" if KO else "TOUT EST OK"); sys.exit(1 if KO else 0)
