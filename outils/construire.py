#!/usr/bin/env python3
"""Construit les pages du site à partir de outils/contenu/*.html.

Usage : python3 outils/construire.py   (aucune dépendance)

Chaque fichier de contenu commence par des lignes « cle: valeur », puis une ligne « --- »,
puis le corps de la page. Le nom du fichier donne l'adresse : `cartbridge__installation.html`
devient `cartbridge/installation.html`. Dans le corps, {R} est le chemin vers la racine du site.
"""
import json
import pathlib
import re

RACINE = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://davidgrd69.github.io/"
MAIL = "support.atoutmodules@gmail.com"
PIQUE = (RACINE / "outils/pique.txt").read_text().strip()

MENU = [("index.html#modules", "Modules"), ("index.html#tarifs", "Tarifs"),
        ("pilotes.html", "Boutiques pilotes"), ("a-propos.html", "À propos")]


def lire(chemin):
    tete, corps = chemin.read_text(encoding="utf-8").split("\n---\n", 1)
    infos = dict(l.split(": ", 1) for l in tete.splitlines() if l.strip())
    return infos, corps


def espaces(html):
    """Pose les espaces insécables du français, hors balises, styles et scripts."""
    morceaux = re.split(r"(<script.*?</script>|<[^>]+>)", html, flags=re.S)
    for i in range(0, len(morceaux), 2):
        t = morceaux[i]
        t = re.sub(r" ([:;?!»€%])", "\u00a0\\1", t).replace("« ", "«\u00a0")
        morceaux[i] = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u202f", t)
    return "".join(morceaux)


def page(infos, corps, sortie):
    r = "/" if infos.get("absolu") else "../" * sortie.count("/")
    adresse = SITE + re.sub(r"(^|/)index\.html$", r"\1", sortie)
    menu = "".join(
        f'<a href="{r}{h}"{" aria-current=page" if h == sortie else ""}>{t}</a>' for h, t in MENU)
    module = infos.get("module", "")
    contact = MAIL.replace("@", f"+{module}@") if module else MAIL
    donnees = ""
    if infos.get("offres"):
        prix = [{"@type": "Offer", "price": p, "priceCurrency": "EUR"} for p in infos["offres"].split(",")]
        donnees = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "SoftwareApplication", "name": infos["nom"],
            "applicationCategory": "BusinessApplication", "operatingSystem": "PrestaShop",
            "description": infos["description"], "url": adresse, "offers": prix,
            "publisher": {"@type": "Organization", "name": "Atout Modules", "url": SITE}},
            ensure_ascii=False) + "</script>\n"
    corps = (corps.replace("{R}", r).replace("{MAIL}", contact)
             .replace("{PIQUE}", f'<svg viewBox="53 40.5 33 37" aria-hidden="true"><path fill="currentColor" d="{PIQUE}"/></svg>'))
    robots = '<meta name="robots" content="noindex">\n' if infos.get("absolu") else f'<link rel="canonical" href="{adresse}">\n'
    return espaces(f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{infos['titre']}</title>
<meta name="description" content="{infos['description']}">
{robots}<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Atout Modules">
<meta property="og:title" content="{infos['titre']}">
<meta property="og:description" content="{infos['description']}">
<meta property="og:url" content="{adresse}">
<meta property="og:image" content="{SITE}assets/img/partage.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#14213D">
<link rel="icon" href="{r}favicon.ico" sizes="32x32">
<link rel="icon" href="{r}assets/logos/atout-modules.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="stylesheet" href="{r}assets/site.css">
{donnees}</head>
<body class="{module}">
<a class="saut" href="#contenu">Aller au contenu</a>
<header class="site"><div class="large">
<a class="marque" href="{r}index.html"><img src="{r}assets/logos/atout-modules.svg" alt="" width="36" height="36">Atout Modules</a>
<nav class="menu" aria-label="Menu principal">{menu}</nav>
<a class="bouton" href="mailto:{contact}">Me contacter</a>
</div></header>
<main id="contenu">
{corps.strip()}
</main>
<footer class="site"><div class="large">
<div class="colonnes">
<div><a class="marque" href="{r}index.html"><img src="{r}assets/logos/atout-modules.svg" alt="" width="36" height="36">Atout Modules</a>
<p style="margin-top:14px;max-width:24em">Des modules PrestaShop simples, au prix juste, conçus et suivis par David Grousseaud, ingénieur informatique.</p></div>
<div><h2>Modules</h2><ul><li><a href="{r}dolibridge/index.html">DoliBridge</a></li><li><a href="{r}cartbridge/index.html">CartBridge</a></li><li><a href="{r}lightsearch/index.html">LightSearch</a></li></ul></div>
<div><h2>Atout Modules</h2><ul><li><a href="{r}index.html#tarifs">Tarifs</a></li><li><a href="{r}pilotes.html">Boutiques pilotes</a></li><li><a href="{r}a-propos.html">À propos</a></li><li><a href="{r}mentions-legales.html">Mentions légales</a></li></ul></div>
<div><h2>Écrire</h2><p><a href="mailto:{contact}">{contact.replace("@", "<wbr>@")}</a><br>Réponse sous 2 jours ouvrés, du lundi au vendredi.</p></div>
</div>
<div class="legal"><p>David Grousseaud EI · Paris · SIREN 945 305 373 (RNE) · TVA non applicable, art. 293 B du CGI.</p>
<p>Atout Modules est indépendant de PrestaShop, Dolibarr et HubSpot, dont les noms appartiennent à leurs propriétaires respectifs. Les captures montrent des boutiques et des clients fictifs.</p></div>
</div></footer>
</body>
</html>
""")


def main():
    adresses = []
    for f in sorted((RACINE / "outils/contenu").glob("*.html")):
        infos, corps = lire(f)
        sortie = f.name.replace("__", "/")
        cible = RACINE / sortie
        cible.parent.mkdir(exist_ok=True)
        cible.write_text(page(infos, corps, sortie), encoding="utf-8")
        if not infos.get("absolu"):
            adresses.append(SITE + re.sub(r"(^|/)index\.html$", r"\1", sortie))
        print(sortie)
    (RACINE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{a}</loc></url>\n" for a in adresses) + "</urlset>\n")
    (RACINE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")


if __name__ == "__main__":
    main()
