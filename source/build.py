"""Builds the ThumbiT website (thumbittaxis.com) into ./site.

Pages: home, executive, privacy, terms, support (help + contact), delete-account, app, 404.
Plain HTML and CSS, no cookies, no tracking. The only script is on /app (the QR code on the drivers'
window stickers points there): it sends an iPhone to the App Store and an Android phone to Google
Play, using nothing but the phone's type. No cookies, nothing stored or sent anywhere.
"""
import html
import json
import os
import shutil
import sys

import markdown

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "..", "docs")
LOGO = SRC  # logo images are kept next to this script
EMAIL = "support@thumbittaxis.com"
DOMAIN = "thumbittaxis.com"

# Where /app sends people (the QR code on the window stickers). Fill in each store link once the
# app is live there; while one is empty, those phones get the website booking page instead.
APP_STORE_URL = "https://apps.apple.com/gb/app/thumbit-taxis/id6822330519"
PLAY_STORE_URL = ""  # "https://play.google.com/store/apps/details?id=com.thumbit.passenger" once live
BOOK_ONLINE_URL = "https://dispatch.thumbittaxis.com/book"

# The "Request an account" form on /partners/ posts here (a plain web form: no script). The
# function saves the request for ThumbiT and sends the browser on to /partners/thanks/.
PARTNER_REQUEST_URL = "https://hcbcsboitgzycyygwrvx.supabase.co/functions/v1/partner-request"
PARTNER_SIGN_IN_URL = "https://dispatch.thumbittaxis.com/partner-account"

CSS = """
:root{--bg:#F8F8F5;--surface:#FFFFFF;--ink:#14213D;--muted:#5B6275;--line:#E4E4DE;
--amber:#FFB703;--amber-ink:#8A5300;--graphite:#0C0D10;--soft:#FFF4D6}
@media (prefers-color-scheme:dark){:root{--bg:#0C0D10;--surface:#16181D;--ink:#F5F5F4;
--muted:#A8A29E;--line:#2A2D34;--amber-ink:#FFC94D;--soft:#2A2310}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--amber-ink)}
a:focus-visible{outline:3px solid var(--amber);outline-offset:2px;border-radius:4px}
header{background:var(--graphite);color:#F5F5F4}
.bar{max-width:880px;margin:0 auto;padding:14px 16px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:#F5F5F4;text-decoration:none;font-weight:800;font-size:20px;letter-spacing:-.01em}
.brand img{height:40px;width:auto;display:block}
nav{margin-left:auto;display:flex;gap:4px;flex-wrap:wrap}
nav a{color:#D6D3D1;text-decoration:none;padding:6px 10px;border-radius:8px;font-size:15px}
nav a:hover,nav a[aria-current=page]{background:#23262D;color:#fff}
main{max-width:760px;margin:0 auto;padding:32px 16px 56px}
h1{font-size:34px;line-height:1.15;letter-spacing:-.02em;margin:0 0 6px}
h2{font-size:22px;margin:36px 0 8px;letter-spacing:-.01em}
h3{font-size:18px;margin:24px 0 6px}
p,li{color:var(--ink)}
em{color:var(--muted)}
.lead{font-size:20px;color:var(--muted);margin:0 0 24px}
.table-wrap{overflow-x:auto;margin:12px 0 20px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}
table{border-collapse:collapse;width:100%;min-width:520px;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}
tr:last-child td{border-bottom:0}
th{background:var(--soft);font-weight:700}
.hero{text-align:center;padding:24px 0 8px}
.hero img{width:320px;max-width:100%;height:auto}
.hero h1{font-size:46px;margin-top:20px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:28px 0}
.card{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:18px}
.card h3{margin:0 0 4px}
.card p{margin:0;color:var(--muted);font-size:15px}
.cta{display:inline-block;background:var(--amber);color:#14213D;font-weight:800;text-decoration:none;padding:14px 22px;border-radius:14px;margin:6px}
.cta.secondary{background:transparent;color:var(--ink);border:1px solid var(--line)}
details{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:10px 0}
summary{cursor:pointer;font-weight:700}
details p{margin:10px 0 2px}
.note{background:var(--soft);border-radius:12px;padding:14px 16px;margin:16px 0}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.steps{margin:12px 0 0;padding:0;list-style:none;counter-reset:step}
.steps li{counter-increment:step;position:relative;padding:14px 0 14px 52px;border-bottom:1px solid var(--line)}
.steps li:last-child{border-bottom:0}
.steps li::before{content:counter(step);position:absolute;left:0;top:12px;width:36px;height:36px;border-radius:50%;background:var(--amber);color:#14213D;font-weight:800;display:grid;place-items:center}
.steps strong{display:block}
.steps span{color:var(--muted);font-size:16px}
.ask{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:20px;margin:16px 0 8px}
.ask label{display:block;font-weight:700;font-size:15px;margin:14px 0 4px}
.ask label small{font-weight:400;color:var(--muted)}
.ask input,.ask textarea{width:100%;font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:11px 12px}
.ask input:focus-visible,.ask textarea:focus-visible{outline:3px solid var(--amber);outline-offset:1px}
.ask textarea{min-height:96px;resize:vertical}
.ask button{font:inherit;font-weight:800;background:var(--amber);color:#14213D;border:0;border-radius:14px;padding:14px 22px;margin-top:18px;cursor:pointer;width:100%}
.ask .fine{font-size:14px;color:var(--muted);margin:12px 0 0}
.ask .trap{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
@media (min-width:620px){.ask .pair{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}.ask button{width:auto}}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:14px}
footer .bar{flex-direction:column;align-items:flex-start;gap:6px;padding:20px 16px 32px}
footer a{color:var(--muted)}
"""

NAV = [("/", "Home"), ("/executive/", "Executive"), ("/partners/", "Hotels & venues"), ("/support/", "Help"), ("/terms/", "Passenger Terms"), ("/privacy/", "Privacy")]


def page(path, title, body, description):
    links = "".join(
        f'<a href="{href}"{" aria-current=page" if href == path else ""}>{label}</a>' for href, label in NAV
    )
    full_title = "ThumbiT – licensed local taxis, booked in a tap" if path == "/" else f"{title} – ThumbiT"
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#0C0D10">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://{DOMAIN}/og-image.png">
<meta property="og:url" content="https://{DOMAIN}{path}">
<link rel="canonical" href="https://{DOMAIN}{path}">
<style>{CSS}</style>
</head>
<body>
<header><div class="bar">
<a class="brand" href="/"><img src="/thumbit-logo-on-dark.png" alt="ThumbiT" width="141" height="40"></a>
<nav aria-label="Main">{links}</nav>
</div></header>
<main>
{body}
</main>
<footer><div class="bar">
<div>ThumbiT is a booking app run by Clotted Code Ltd (company number 17638135), trading as ThumbiT. Journeys are provided by independent, licensed taxi and private hire firms.</div>
<div><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="/terms/">Passenger Terms</a> · <a href="/privacy/">Privacy Policy</a> · <a href="/delete-account/">Delete your account</a></div>
<div>© 2026 ThumbiT</div>
</div></footer>
</body>
</html>
"""


# The Executive page has its own look (dark, with a serif headline), so it is a whole page of its
# own rather than a body dropped into page(). Still plain HTML and CSS: no scripts, no cookies, no
# fonts or pictures fetched from anywhere else. The photograph (source/executive-hero.jpg) was
# supplied by the owner.
EXEC_CSS = """
:root{--night:#0E1626;--ink:#14213D;--champagne:#D9C7A0;--ivory:#F3EEE3;--slate:#9AA3B5;--rule:#2A3550;--amber:#FFB703}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--night);color:var(--ivory);font:17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--champagne)}
a:focus-visible{outline:2px solid var(--amber);outline-offset:3px;border-radius:4px}
.wrap{max-width:1040px;margin-inline:auto;padding-inline:24px}
.top{display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding-block:18px}
.top img{height:36px;width:auto;display:block}
.top nav{margin-left:auto;display:flex;gap:2px;flex-wrap:wrap}
.top nav a{color:var(--slate);text-decoration:none;padding:6px 10px;border-radius:8px;font-size:15px}
.top nav a:hover,.top nav a[aria-current=page]{color:var(--ivory)}
h1,h2,h3{font-family:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;font-weight:400;letter-spacing:-.01em;margin:0}
h1{font-size:clamp(40px,7.4vw,84px);line-height:1.02;max-width:13ch}
h2{font-size:clamp(28px,4vw,42px);line-height:1.1;max-width:20ch}
h3{font-size:24px;line-height:1.2}
p{margin:0}
.hero{padding-block:clamp(32px,7vw,88px);display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:clamp(28px,5vw,72px);align-items:center}
.hero figure{margin:0}
.hero img{display:block;width:100%;height:auto;aspect-ratio:20/21;object-fit:cover;border-radius:4px}
.hero p{font-size:clamp(18px,2.1vw,22px);color:var(--slate);max-width:34em;margin-top:22px}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}
.btn{display:inline-block;text-decoration:none;font-weight:700;padding:14px 24px;border-radius:999px;background:var(--amber);color:var(--ink)}
.btn.quiet{background:transparent;color:var(--ivory);border:1px solid var(--rule)}
.btn.quiet:hover{border-color:var(--champagne)}
.road{border-top:1px solid var(--rule)}
section{padding-block:clamp(56px,9vw,112px)}
.types{margin-top:40px;border-top:1px solid var(--rule)}
.type{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:8px 40px;padding:28px 0;border-bottom:1px solid var(--rule)}
.type p{color:var(--slate)}
.type p + p{margin-top:8px;color:var(--ivory)}
.steps{list-style:none;margin:40px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px;counter-reset:step}
.steps li{counter-increment:step;border-top:1px solid var(--champagne);padding-top:18px}
.steps li::before{content:counter(step);display:block;font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-size:40px;line-height:1;color:var(--champagne);margin-bottom:14px}
.steps h3{font-size:21px}
.steps p{color:var(--slate);margin-top:8px}
.assure{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px 56px;margin-top:40px}
.assure p{color:var(--slate);margin-top:6px}
.firms{background:var(--ivory);color:var(--ink)}
.firms a{color:var(--ink)}
.firms h2{max-width:18ch}
.firms .lead{font-size:20px;color:#4A5268;max-width:36em;margin-top:18px}
.firms ul{margin:32px 0 0;padding:0;list-style:none;border-top:1px solid #D8D0BE;max-width:44em}
.firms li{padding:16px 0;border-bottom:1px solid #D8D0BE}
.firms .btn{background:var(--ink);color:var(--ivory)}
.small{font-size:15px;color:var(--slate);max-width:48em;margin-top:28px}
.firms .small{color:#4A5268}
footer{border-top:1px solid var(--rule);color:var(--slate);font-size:14px;padding-block:24px 36px}
footer div + div{margin-top:6px}
footer a{color:var(--slate)}
@media (max-width:820px){.hero{grid-template-columns:1fr}}
@media (max-width:720px){.type{grid-template-columns:1fr}.steps{grid-template-columns:1fr}.assure{grid-template-columns:1fr}}
"""

def executive_page():
    path = "/executive/"
    title = "ThumbiT Executive – executive cars from licensed local firms"
    description = "Executive saloons, luxury cars and executive people carriers from licensed local firms, at a fixed price agreed before you travel."
    links = "".join(
        f'<a href="{href}"{" aria-current=page" if href == path else ""}>{label}</a>' for href, label in NAV
    )
    join = f"mailto:{EMAIL}?subject=ThumbiT%20Executive%20for%20my%20firm"
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#0E1626">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://{DOMAIN}/og-image.png">
<meta property="og:url" content="https://{DOMAIN}{path}">
<link rel="canonical" href="https://{DOMAIN}{path}">
<style>{EXEC_CSS}</style>
</head>
<body>
<header class="wrap top">
<a href="/"><img src="/thumbit-logo-on-dark.png" alt="ThumbiT" width="127" height="36"></a>
<nav aria-label="Main">{links}</nav>
</header>
<main>
<div class="wrap hero">
<div>
<h1>The car you asked for, at the price you agreed.</h1>
<p>ThumbiT Executive is an executive saloon, a luxury car or an executive people carrier from a licensed local firm. You choose the car and see its fixed price before you book.</p>
<div class="actions">
<a class="btn" href="/app/">Book in the ThumbiT app</a>
<a class="btn quiet" href="#firms">For taxi and private hire firms</a>
</div>
</div>
<figure><img src="/executive-hero.jpg" alt="The bonnet emblem and grille of a luxury saloon at night" width="1400" height="1470"></figure>
</div>
<div class="road"></div>

<section class="wrap" aria-labelledby="cars">
<h2 id="cars">Three kinds of car</h2>
<div class="types">
<div class="type"><h3>Executive saloon</h3><div><p>A Mercedes E-Class, BMW 5 Series or similar.</p><p>For the airport, a meeting, or a journey you'd like to be quiet and comfortable.</p></div></div>
<div class="type"><h3>Luxury car or limousine</h3><div><p>A Mercedes S-Class, a limousine, or a wedding and event car.</p><p>For the days that matter: weddings, proms, anniversaries, and guests you want to look after.</p></div></div>
<div class="type"><h3>Executive people carrier</h3><div><p>A Mercedes V-Class or similar.</p><p>For a group travelling together, with room for everyone's luggage.</p></div></div>
</div>
<p class="small">Each firm lists the cars it runs, so the car you see when you book is the kind of car that arrives. Executive cars are offered where a local firm provides them.</p>
</section>

<section class="wrap" aria-labelledby="how">
<h2 id="how">How you book one</h2>
<ol class="steps">
<li><h3>Enter your journey</h3><p>Pickup, destination and when, in the ThumbiT app.</p></li>
<li><h3>Choose your car</h3><p>On the price screen you see each local firm's executive cars, with a fixed price for your journey.</p></li>
<li><h3>Travel</h3><p>Your booking goes to the firm you chose. Follow your driver on the map as they arrive.</p></li>
</ol>
</section>

<section class="wrap" aria-labelledby="know">
<h2 id="know">What you can count on</h2>
<div class="assure">
<div><h3>A fixed price</h3><p>The firm's own price for your journey, shown before you book. Your booking goes to that firm only, and that price is what is recorded when the journey ends.</p></div>
<div><h3>Licensed firms and drivers</h3><p>Every executive journey is private hire, with a licensed local firm and a licensed driver.</p></div>
<div><h3>A standard taxi if no executive car is free</h3><p>We ask you first, and show you the standard price. Nothing changes unless you say yes.</p></div>
<div><h3>Electric or hybrid, if you prefer</h3><p>On any booking you can say you'd prefer an electric or hybrid car. One is sent when it's free.</p></div>
</div>
<p class="small">A £1.50 booking fee is paid in the app. Your fare is paid to the driver unless the app says otherwise.</p>
</section>

<section class="firms" id="firms" aria-labelledby="firmsh">
<div class="wrap">
<h2 id="firmsh">For firms with executive cars</h2>
<p class="lead">The Executive fleet is an add-on to ThumbiT dispatch. It puts your executive cars in front of local passengers, at prices you set yourself.</p>
<ul>
<li>Mark each car as an executive saloon, a luxury car or limousine, or an executive people carrier.</li>
<li>Set your own price per mile and minimum fare for each kind of car.</li>
<li>Executive bookings are private hire at your agreed price, and are only offered to a driver in the right kind of car.</li>
<li>Your office can add executive bookings on the dispatch desk in the same way.</li>
</ul>
<div class="actions"><a class="btn" href="{join}">Ask about the Executive fleet</a></div>
<p class="small">The Executive fleet is switched on for each firm by ThumbiT. Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we'll talk it through.</p>
</div>
</section>
</main>
<footer><div class="wrap">
<div>ThumbiT is a booking app run by Clotted Code Ltd (company number 17638135), trading as ThumbiT. Journeys are provided by independent, licensed taxi and private hire firms.</div>
<div><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="/terms/">Passenger Terms</a> · <a href="/privacy/">Privacy Policy</a> · <a href="/delete-account/">Delete your account</a></div>
<div>© 2026 ThumbiT</div>
</div></footer>
</body>
</html>
"""


def md(text):
    out = markdown.markdown(text, extensions=["tables", "sane_lists"])
    return out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")


def write(rel, content):
    dest = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        f.write(content)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    for name in ["favicon.png", "apple-touch-icon.png", "og-image.png", "thumbit-icon-192.png", "thumbit-logo-on-dark.png", "thumbit-logo-on-light.png", "executive-hero.jpg"]:
        shutil.copy(os.path.join(LOGO, name), os.path.join(OUT, name))

    home = f"""
<section class="hero">
<picture><source srcset="/thumbit-logo-on-dark.png" media="(prefers-color-scheme: dark)"><img src="/thumbit-logo-on-light.png" alt="ThumbiT" width="320" height="91"></picture>
<h1 class="sr">ThumbiT</h1>
<p class="lead">Licensed local taxis, booked in a tap.</p>
<p><a class="cta" href="/support/">How it works</a><a class="cta secondary" href="mailto:{EMAIL}">Contact us</a></p>
<p><a class="cta" href="{APP_STORE_URL}">Download on the App Store</a></p>
<p><em>The Android app is coming soon to Google Play.</em></p>
</section>
<div class="cards">
<div class="card"><h3>Licensed local drivers</h3><p>Every trip is with a licensed local taxi or private hire firm.</p></div>
<div class="card"><h3>See your price first</h3><p>Fares use the official council tariff for your pickup area.</p></div>
<div class="card"><h3>Pay the driver</h3><p>Only a £1.50 booking fee is paid in the app. Pay your fare by cash or card.</p></div>
<div class="card"><h3>Safety built in</h3><p>Track your driver, share your trip and use Emergency SOS.</p></div>
</div>
"""
    write("index.html", page("/", "Home", home, "Book licensed local taxis in a tap with the ThumbiT app."))

    for slug, title, desc in [
        ("privacy", "Privacy Policy", "How ThumbiT collects, uses and protects your personal data."),
        ("terms", "Passenger Terms", "The terms that apply when you book a taxi with ThumbiT."),
    ]:
        text = open(os.path.join(SRC, f"{slug}.md")).read()
        write(f"{slug}/index.html", page(f"/{slug}/", title, md(text), desc))

    faq = json.load(open(os.path.join(SRC, "faq.json")))
    items = "".join(
        f"<details><summary>{html.escape(q['q'])}</summary><p>{html.escape(q['a'])}</p></details>" for q in faq
    )
    support = f"""
<h1>Help</h1>
<p class="lead">Answers to common questions, and how to reach us.</p>
<h2>Contact us</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a>. We aim to reply within 5 working days.</p>
<p>In the app you can also use <strong>Settings → Report a problem</strong>. For anything about a trip that's booked, open it in <strong>My bookings</strong> and tap the button to call the taxi firm.</p>
<div class="note"><strong>In an emergency, call 999.</strong> During a trip, the Emergency SOS button on your trip screen lets you call 999 or send a silent alert with your location.</div>
<h2>Questions</h2>
{items}
<h2>Your account</h2>
<p><a href="/delete-account/">How to delete your account</a> · <a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Passenger Terms</a></p>
"""
    write("support/index.html", page("/support/", "Help", support, "Help with the ThumbiT taxi booking app, and how to contact us."))

    delete = f"""
<h1>Delete your account</h1>
<p class="lead">You can delete your ThumbiT account at any time.</p>
<h2>In the app</h2>
<ol>
<li>Open the ThumbiT app and tap <strong>Settings</strong>.</li>
<li>Tap <strong>Delete my account</strong>.</li>
<li>Tap <strong>Yes, delete my account</strong> to confirm.</li>
</ol>
<h2>By email</h2>
<p>If you can't use the app, email <a href="mailto:{EMAIL}?subject=Delete%20my%20account">{EMAIL}</a> from the email address on your account, or tell us your mobile number, and we'll delete it for you.</p>
<h2>What happens next</h2>
<ul>
<li>Your account, saved places, family profiles and trusted contacts are erased after 30 days. Sign in before then if you change your mind.</li>
<li>Please cancel any upcoming bookings first.</li>
<li>Booking and payment records we must keep by law are kept for 6 years, then deleted. See our <a href="/privacy/">Privacy Policy</a>.</li>
</ul>
"""
    write("delete-account/index.html", page("/delete-account/", "Delete your account", delete, "How to delete your ThumbiT account and data."))

    store_buttons = "".join(
        f'<a class="cta" href="{html.escape(url)}">{label}</a>'
        for url, label in [(APP_STORE_URL, "Download on the App Store"), (PLAY_STORE_URL, "Get it on Google Play")]
        if url
    )
    app_page = f"""
<section class="hero">
<picture><source srcset="/thumbit-logo-on-dark.png" media="(prefers-color-scheme: dark)"><img src="/thumbit-logo-on-light.png" alt="ThumbiT" width="320" height="91"></picture>
<h1>Get the ThumbiT app</h1>
<p class="lead">Licensed local taxis, booked in a tap.</p>
<p>{store_buttons}<a class="cta{' secondary' if store_buttons else ''}" href="{BOOK_ONLINE_URL}">Book online now</a></p>
</section>
<script>
(function () {{
  var ua = navigator.userAgent || "";
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && "ontouchend" in document);
  var android = /Android/.test(ua);
  var go = ios ? {json.dumps(APP_STORE_URL)} : android ? {json.dumps(PLAY_STORE_URL)} : "";
  if (go) location.replace(go);
}})();
</script>
"""
    write("app/index.html", page("/app/", "Get the app", app_page, "Get the ThumbiT taxi app for iPhone or Android, or book online."))

    write("executive/index.html", executive_page())

    # Hotels, venues, schools and care homes: taxis on account. The form is a plain web form (no
    # script); the box named "website" is hidden from people and only ever filled in by robots.
    partners_page = f"""
<h1>Taxis on account for your guests</h1>
<p class="lead">Hotels, venues, schools and care homes book licensed local taxis from one page, and get one invoice from the taxi firm. No app to install and no card to hand over.</p>
<p><a class="cta" href="#ask">Request an account</a><a class="cta secondary" href="{PARTNER_SIGN_IN_URL}">Partner sign in</a></p>

<h2>How it works</h2>
<ol class="steps">
<li><strong>Ask for an account</strong><span>Fill in the short form on this page. It takes a minute.</span></li>
<li><strong>A local firm sets you up</strong><span>We put you in touch with a licensed taxi firm near you. They open your account and send you your own booking page.</span></li>
<li><strong>Book from your page</strong><span>Type the guest's name, where from, where to, the date and time, and your own reference if you use one. There is no sign-in and nothing to pay.</span></li>
<li><strong>One invoice from the firm</strong><span>The firm invoices you for the journeys on your account. You can see every invoice, and what is owing, on one page.</span></li>
</ol>

<h2>What you can count on</h2>
<div class="cards">
<div class="card"><h3>Your guest isn't asked to pay</h3><p>The driver's job says the journey is on your account, so no money changes hands in the car.</p></div>
<div class="card"><h3>Your own reference</h3><p>Add a room number, an order number or a name to each booking. It appears on your invoice.</p></div>
<div class="card"><h3>Licensed local firms</h3><p>Every journey is with a licensed taxi or private hire firm and a licensed driver.</p></div>
<div class="card"><h3>No password to remember</h3><p>To see your invoices you sign in with a link we email you.</p></div>
</div>

<div class="note"><strong>Who you pay.</strong> The taxi firm does the journeys, so the taxi firm invoices you and you pay the firm directly. ThumbiT is the booking system that connects you. A partner account costs you nothing, and ThumbiT never handles your money.</div>

<h2 id="ask">Request an account</h2>
<form class="ask" method="post" action="{PARTNER_REQUEST_URL}">
<label for="business_name">Business name</label>
<input id="business_name" name="business_name" type="text" required minlength="2" maxlength="120" autocomplete="organization">
<div class="pair">
<div><label for="contact_name">Your name</label>
<input id="contact_name" name="contact_name" type="text" required minlength="2" maxlength="120" autocomplete="name"></div>
<div><label for="town">Town or postcode</label>
<input id="town" name="town" type="text" required minlength="2" maxlength="120" autocomplete="postal-code"></div>
</div>
<div class="pair">
<div><label for="email">Email</label>
<input id="email" name="email" type="email" required maxlength="200" autocomplete="email"></div>
<div><label for="phone">Phone <small>(if you'd like a call)</small></label>
<input id="phone" name="phone" type="tel" maxlength="30" autocomplete="tel"></div>
</div>
<label for="usual_firm">A taxi firm you already use <small>(if you have one)</small></label>
<input id="usual_firm" name="usual_firm" type="text" maxlength="120">
<label for="message">Anything we should know <small>(for example, how often you book)</small></label>
<textarea id="message" name="message" maxlength="1000"></textarea>
<div class="trap" aria-hidden="true"><label for="website">Leave this box empty</label><input id="website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<button type="submit">Request an account</button>
<p class="fine">We use these details to reply to you and to put you in touch with a local taxi firm. See our <a href="/privacy/">Privacy Policy</a>.</p>
</form>
<p>Rather write to us? Email <a href="mailto:{EMAIL}?subject=Taxis%20on%20account">{EMAIL}</a>.</p>

<h2 id="advertise">Advertise in the ThumbiT app</h2>
<p>Local businesses can have a short advert on the home screen of the ThumbiT passenger app: your name, one line about an offer, and your website or phone number. Tell us what you'd like shown. We check every advert before it appears, and we'll reply by email.</p>
<form class="ask" method="post" action="{PARTNER_REQUEST_URL}">
<input type="hidden" name="kind" value="advert">
<label for="ad_business_name">Business name <small>(as it should appear)</small></label>
<input id="ad_business_name" name="business_name" type="text" required minlength="2" maxlength="60" autocomplete="organization">
<label for="ad_offer">Your offer, in one line <small>(for example, 10% off Sunday lunch)</small></label>
<input id="ad_offer" name="offer" type="text" maxlength="120">
<label for="ad_site">Your website <small>(where a tap should go)</small></label>
<input id="ad_site" name="site" type="text" maxlength="300" inputmode="url" autocomplete="url">
<div class="pair">
<div><label for="ad_contact_name">Your name</label>
<input id="ad_contact_name" name="contact_name" type="text" required minlength="2" maxlength="120" autocomplete="name"></div>
<div><label for="ad_town">Town or postcode</label>
<input id="ad_town" name="town" type="text" required minlength="2" maxlength="120" autocomplete="postal-code"></div>
</div>
<div class="pair">
<div><label for="ad_email">Email</label>
<input id="ad_email" name="email" type="email" required maxlength="200" autocomplete="email"></div>
<div><label for="ad_phone">Phone <small>(shown on the advert if you give one)</small></label>
<input id="ad_phone" name="phone" type="tel" maxlength="30" autocomplete="tel"></div>
</div>
<label for="ad_message">Anything we should know</label>
<textarea id="ad_message" name="message" maxlength="1000"></textarea>
<div class="trap" aria-hidden="true"><label for="ad_website">Leave this box empty</label><input id="ad_website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<button type="submit">Send my advert</button>
<p class="fine">We use these details to reply to you and to prepare your advert. See our <a href="/privacy/">Privacy Policy</a>.</p>
</form>
"""
    write("partners/index.html", page("/partners/", "Taxis on account for hotels and venues", partners_page, "Hotels, venues, schools and care homes: book licensed local taxis on account from one page, with one invoice from the taxi firm."))
    write("partners/thanks/index.html", page("/partners/thanks/", "Request sent", f'<h1>Thank you. Your request is with us.</h1><p class="lead">We\'ll reply by email and put you in touch with a local taxi firm.</p><p>If it\'s urgent, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p><p><a class="cta secondary" href="/partners/">Back to the page</a></p>', "Your request for a ThumbiT partner account has been sent."))
    write("partners/advert-sent/index.html", page("/partners/advert-sent/", "Advert sent", f'<h1>Thank you. Your advert is with us.</h1><p class="lead">We check every advert before it appears in the app, and we\'ll reply by email.</p><p>If it\'s urgent, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p><p><a class="cta secondary" href="/partners/">Back to the page</a></p>', "Your advert for the ThumbiT passenger app has been sent."))
    write("partners/sorry/index.html", page("/partners/sorry/", "Request not sent", f'<h1>That didn\'t go through.</h1><p class="lead">Please check the business name, your name, your town and your email address, then try again.</p><p><a class="cta" href="/partners/#ask">Try again</a></p><p>Or email <a href="mailto:{EMAIL}?subject=Taxis%20on%20account">{EMAIL}</a> and we\'ll set it up from there.</p>', "Your request for a ThumbiT partner account was not sent."))

    write("404.html", page("/404", "Page not found", '<h1>Page not found</h1><p class="lead">Sorry, that page doesn\'t exist.</p><p><a class="cta" href="/">Go to the home page</a></p>', "Page not found"))
    write("CNAME", f"{DOMAIN}\n")
    write(".nojekyll", "")
    print("built", OUT)


if __name__ == "__main__":
    main()
