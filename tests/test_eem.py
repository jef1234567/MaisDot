#!/usr/bin/env python3
"""Contrôles propres à la déclinaison EEM : ni VIENNE ni professeur, textes et traductions, travaux séparés de MaisDot,
vidéos partagées, appli installée (caches distincts). Exécution : python3 tests/test_eem.py
Jeu complet : MAISDOT_CIBLE=eem python3 tests/test_app.py"""
import functools, http.server, json, pathlib, sys, threading, subprocess
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
KO = []


def ck(c, m):
    print("OK  " if c else "KO  ", m)
    if not c:
        KO.append(m)


import eem_build
h = (ROOT / "eem/index.html").read_text(encoding="utf-8")
try:
    eem_build.controle(h); ck(True, "aucune mention de VIENNE, du professeur ou de l'instructeur dans le fichier")
except AssertionError as e:
    ck(False, str(e))
ck(sorted(x.name for x in (ROOT / "eem").glob("*.html")) == ["index.html"], "un seul outil dans eem/")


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
    # toutes les pages, tous les onglets : rien ne doit s'afficher, et aucun lien vers MaisDot ou Classroom
    bad = p.evaluate("""()=>{const R=/VIENNE|\\bVienne|CHARENTE|\\((AZ|MI)\\)|[Pp]rofesseur|[Ii]nstructeur|[Cc]lassroom|[Cc]orrigé (?!;)/,out=[];
      M.forEach(m=>["c","e","a"].forEach(t=>{go(m.id,t);const x=document.body.innerText.match(R);if(x)out.push(m.id+"/"+t+" : "+x[0]);}));go("accueil");return out;}""")
    ck(not bad, f"rien à l'écran sur tout le parcours {bad[:5]}")
    ln = p.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(x=>!x.startsWith('#'))")
    ck(not ln, f"aucun lien sortant {ln}")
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
        ck("Parcours" not in p.title() + t and "les gabarits de l" not in t and "Pour changer de poste" not in t and "Tes saisies" not in t, f"textes EEM traduits ({l})")
        p.evaluate("go(M.find(m=>(m.apply||[]).some(b=>b.id==='gnfb')).id,'c')"); p.wait_for_timeout(200); u = p.inner_text("#main")
        p.evaluate("go(cur,'a')"); p.wait_for_timeout(200); u += p.inner_text("#main")
        ck("Concevoir" not in u and "Sur ton cas" not in u, f"module franchissement traduit ({l})")
        p.evaluate("go('accueil')")
    ck(not err, "erreurs JS : " + "; ".join(err[:3]))
    b.close()
print("ÉCHEC" if KO else "TOUT EST OK"); sys.exit(1 if KO else 0)
