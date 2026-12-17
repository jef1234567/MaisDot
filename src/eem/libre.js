/* Outil libre EEM (eem/index.html) : l'énoncé VIENNE est consultable, le corrigé est retiré au build.
   Le corrigé n'existe que dans eem/classroom-professeur.html. */
function eemSujet(){const P=String(DEMO_SITU.situation||DEMO_SITU.resume).split(/\n\s*\n/).filter(p=>!/^AVERTISSEMENT/.test(p));
 openModal(`<h3>Sujet VIENNE – 33(AZ)BB</h3><p class="ref">Repère horaire : J = 16 juin, heures en ZOULOU (160501Z = J 05h01).</p>${P.map(p=>`<p>${esc(p).replace(/\n/g,"<br>")}</p>`).join("")}`);}
function clsInit(){const sw=document.querySelector("header .demo-sw");if(!sw)return;
 const b=document.createElement("button");b.type="button";b.className="btn s";b.id="sujetBtn";b.textContent="Sujet VIENNE";b.onclick=eemSujet;sw.replaceWith(b);}
{const hm=home;home=function(){return hm().replace(/Pour voir un exemple sur le thème VIENNE[^<]*<b>« Exemple VIENNE »<\/b>[^<]*<\/li>/,"Le sujet d’exercice VIENNE est accessible par le bouton <b>« Sujet VIENNE »</b> en haut de l’écran.</li>");};}
