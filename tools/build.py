"""Build win11.pcninja.pro in English (/), Spanish (/es/) and Hebrew (/he/).

To publish a new ISO: add a forwarding sub-domain at the registrar, move the current
LATEST builds into the top of OLDER, put the new ones in LATEST (and LATEST_VER), then run:
python tools/build.py

The technician guide (/guide/ and /guide/wds/ in each language) keeps its text in
tools/guide_en.py, guide_es.py and guide_he.py, and its command samples in tools/guide_code.py.
"""
import html as _html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guide_code, guide_en, guide_es, guide_he  # noqa: E402

GUIDE_TEXT = {"en": guide_en, "es": guide_es, "he": guide_he}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://win11.pcninja.pro"

# ---- The ISOs -------------------------------------------------------------
# type: aio = All-in-one installer (needs internet), pre = preinstalled image (offline), two = 2 options
# The latest version comes in two builds, shown as two cards. new=True highlights a card.
LATEST_VER = "Windows 11 Pro 26H2"
LATEST = [
    {"type": "aio", "size": "8.5 GB", "url": "https://aio11.pcninja.pro", "new": False},
    {"type": "pre", "size": "11.6 GB", "url": "https://3in11.pcninja.pro", "new": True},
]
OLDER = [
    ("Windows 11 Pro 25H2 v2", "pre", "10 GB", "https://3in11pro25h2.pcninja.pro"),
    ("Windows 11 Pro 25H2 v2", "aio", "7.4 GB", "https://aio25h2v2.pcninja.pro"),
    ("Windows 11 Pro 24H2", "aio", "5 GB", "https://ninja11pro24h2.pcninja.pro"),
    ("Windows 11 Pro 24H2", "pre", "7.5 GB", "https://3in11pro24h2.pcninja.pro"),
    ("Windows 11 Pro 23H2", "aio", "5.8 GB", "https://ninja11pro23h2.pcninja.pro"),
    ("Windows 10 Pro 22H2", "two", "5 GB", "https://ninja10pro22h2.pcninja.pro"),
    ("Windows 10 Pro 21H2", "pre", "8.4 GB", "https://ninja10pro21h2.pcninja.pro"),
    ("Windows 10 Pro 21H1", "pre", "7.8 GB", "https://ninja10pro21h1.pcninja.pro"),
    ("Windows 10 Ninjutsu v1.0", "pre", "17.8 GB", "https://ninjutsu.pcninja.pro"),
]

# ---- Text -----------------------------------------------------------------
T = {
 "en": dict(
  title="Windows ISOs - PcNinja",
  desc="Clean Windows 11 Pro ISOs from PcNinja. Each ISO has three install options: Full, Basic apps or Vanilla.",
  nav_home="PcNinja", nav_help="Remote support", nav_office="WinTool",
  latest="Latest", lang_line="English", size="Size", update="Offline update: March 2026", dl_iso="Download ISO",
  aio="All-in-one · needs internet", pre="Preinstalled · works offline", two="2 install options",
  sum="One system, two ways to get it. <b>All-in-one</b> is smaller and downloads Office and Chrome during setup, so it needs internet. <b>Preinstalled</b> already has everything inside, is bigger, and installs without internet.",
  new="New",
  c_aio="All-in-one", c_aio_t="Smaller download. The programs download during setup.", c_aio_net="Needs internet during setup",
  c_pre="Preinstalled", c_pre_t="Everything is already inside the ISO. Good for a PC without a network.", c_pre_net="Works without internet",
  dl_aio="Download All-in-one", dl_pre="Download Preinstalled",
  opts_h="Every ISO has the same three install options", option="option", pro="Pro edition only",
  intro="Every build starts from Microsoft's official image, and I keep only the Professional edition. Home, Education and the other editions are not included.",
  o1="Full", o1_t="Fully working system with Office, Chrome and 7-Zip.",
  o2="Basic apps", o2_t="Windows Pro with the same apps as Full: Office, Chrome and 7-Zip.",
  o3="Vanilla", o3_t="Microsoft's Windows Pro image only, nothing added.",
  legacy="I’ve used these images for clean installs of Windows 11 on modern PCs and on older PCs with Legacy BIOS that fall outside Microsoft’s hardware requirements.",
  support='If you downloaded a Windows image from me and need help installing or upgrading it, <a href="https://help.pcninja.pro/en/contact/">contact me for PcNinja support</a>.',
  notes_h="Before you install",
  n1="The ISO language is always English (en-US). You can add your own display language after setup in Settings &gt; Time &amp; language. A step-by-step guide is coming.",
  n2="Don't use Rufus options to bypass hardware checks.",
  n3="Setup logs in automatically as the local Administrator. The <code>autounattend.xml</code> file at the ISO root does that, and it also sets the language and region, skips Setup's hardware checks and more. Deleting it removes all of those settings, not only the automatic sign-in.",
  how_h="How I build these ISOs", how_t="Every release starts from Microsoft's official en-US media. I keep only Windows 11 Pro, build the All-in-one image with the apps first, then install it on a reference machine, capture it with WDS and combine Full, Basic and Vanilla into one image. The technician guide shows each step with DISM, Sysprep and Oscdimg examples, so you can swap in your own apps.", how_guide="Read the technician guide", how_wds="WDS capture and troubleshooting",
  n4="All-in-one installs need internet (Office and Chrome download during setup). Preinstalled images work offline.",
  n5='Only need Office? Use <a href="https://wintool.pcninja.pro/">WinTool</a>: Office, Windows Update and Windows upgrades in one app.',
  older_h="Earlier versions", th_ver="Version", th_type="Type", th_size="Size", dl="Download",
  f_home="PcNinja home", f_help="Remote support", f_office="WinTool", f_gh="GitHub"),
 "es": dict(
  title="ISOs de Windows - PcNinja",
  desc="ISOs limpias de Windows 11 Pro de PcNinja. Cada ISO tiene tres opciones de instalación: Completa, Programas básicos o Vanilla.",
  nav_home="PcNinja", nav_help="Soporte remoto", nav_office="WinTool",
  latest="Última versión", lang_line="Inglés", size="Tamaño", update="Actualización offline: marzo de 2026", dl_iso="Descargar ISO",
  aio="All-in-one · requiere internet", pre="Preinstalado · funciona sin internet", two="2 opciones de instalación",
  sum="El mismo sistema, de dos formas. <b>All-in-one</b> es más pequeño y descarga Office y Chrome durante la instalación, así que necesita internet. <b>Preinstalado</b> ya trae todo dentro, es más grande y se instala sin internet.",
  new="Nuevo",
  c_aio="All-in-one", c_aio_t="Descarga más pequeña. Los programas se descargan durante la instalación.", c_aio_net="Requiere internet durante la instalación",
  c_pre="Preinstalado", c_pre_t="Todo viene ya dentro de la ISO. Ideal para un equipo sin red.", c_pre_net="Funciona sin internet",
  dl_aio="Descargar All-in-one", dl_pre="Descargar Preinstalado",
  opts_h="Cada ISO tiene las mismas tres opciones de instalación", option="opción", pro="Solo edición Pro",
  intro="Cada build parte de la imagen oficial de Microsoft y conservo solo la edición Professional. Home, Education y las demás ediciones no están incluidas.",
  o1="Completa", o1_t="Sistema totalmente funcional con Office, Chrome y 7-Zip.",
  o2="Programas básicos", o2_t="Windows Pro con los mismos programas que la Completa: Office, Chrome y 7-Zip.",
  o3="Vanilla", o3_t="Solo la imagen de Windows Pro de Microsoft, sin nada añadido.",
  legacy="He usado estas imágenes para instalar Windows 11 desde cero tanto en equipos modernos como en equipos antiguos con BIOS heredada (Legacy BIOS) que no cumplen los requisitos de hardware de Microsoft.",
  support='Si descargaste una de mis imágenes de Windows y necesitas ayuda para instalar o actualizar el sistema, <a href="https://help.pcninja.pro/es/contact/">escríbeme al soporte de PcNinja</a>.',
  notes_h="Antes de instalar",
  n1="El idioma de la ISO es siempre inglés (en-US). Puedes añadir tu idioma después de instalar, en Configuración &gt; Hora e idioma. Pronto habrá una guía paso a paso.",
  n2="No uses las opciones de Rufus para saltarte la comprobación de hardware.",
  n3="La instalación inicia sesión automáticamente como Administrador local. Lo hace el archivo <code>autounattend.xml</code> de la raíz de la ISO, que también fija el idioma y la región, omite las comprobaciones de hardware de Setup y más. Si lo borras, se pierden todos esos ajustes, no solo el inicio de sesión automático.",
  how_h="Cómo creo estas ISOs", how_t="Cada versión parte del medio oficial en-US de Microsoft. Conservo solo Windows 11 Pro, creo primero la imagen All-in-one con los programas, después la instalo en un equipo de referencia, la capturo con WDS y combino Completa, Básica y Vanilla en una sola imagen. La guía técnica muestra cada paso con ejemplos de DISM, Sysprep y Oscdimg, para que puedas usar tus propios programas.", how_guide="Leer la guía técnica", how_wds="Captura con WDS y solución de problemas",
  n4="Las instalaciones All-in-one necesitan internet (Office y Chrome se descargan durante la instalación). Las imágenes preinstaladas funcionan sin conexión.",
  n5='¿Solo necesitas Office? Usa <a href="https://wintool.pcninja.pro/">WinTool</a>: Office, Windows Update y la actualización de Windows en una sola app.',
  older_h="Versiones anteriores", th_ver="Versión", th_type="Tipo", th_size="Tamaño", dl="Descargar",
  f_home="Inicio PcNinja", f_help="Soporte remoto", f_office="WinTool", f_gh="GitHub"),
 "he": dict(
  title="קבצי ISO של Windows - PcNinja",
  desc="קבצי ISO נקיים של Windows 11 Pro מבית PcNinja. בכל ISO יש שלוש אפשרויות התקנה: מלאה, תוכנות בסיסיות או Vanilla.",
  nav_home="PcNinja", nav_help="תמיכה מרחוק", nav_office="WinTool",
  latest="הגרסה האחרונה", lang_line="אנגלית", size="גודל", update="עדכון אופליין: מרץ 2026", dl_iso="הורדת ISO",
  aio="All-in-one · דורש אינטרנט", pre="מותקן מראש · עובד בלי אינטרנט", two="2 אפשרויות התקנה",
  sum="אותה מערכת בשתי צורות. <b>All-in-one</b> קטן יותר ומוריד את Office ו-Chrome בזמן ההתקנה, ולכן צריך אינטרנט. <b>מותקן מראש</b> מגיע עם הכול כבר בפנים, גדול יותר ומותקן בלי אינטרנט.",
  new="חדש",
  c_aio="All-in-one", c_aio_t="הורדה קטנה יותר. התוכנות יורדות בזמן ההתקנה.", c_aio_net="צריך אינטרנט בזמן ההתקנה",
  c_pre="מותקן מראש", c_pre_t="הכול כבר נמצא בתוך ה-ISO. מתאים למחשב בלי רשת.", c_pre_net="עובד בלי אינטרנט",
  dl_aio="הורדת All-in-one", dl_pre="הורדת מותקן מראש",
  opts_h="בכל ISO יש אותן שלוש אפשרויות התקנה", option="אפשרות", pro="מהדורת Pro בלבד",
  intro="כל Build שלי מתחיל מה-Image הרשמי של Microsoft, ואני משאיר בו רק את מהדורת Professional. מהדורות Home, Education ושאר המהדורות לא כלולות.",
  o1="מלאה", o1_t="מערכת עובדת לגמרי עם Office, 7-Zip ו-Chrome.",
  o2="תוכנות בסיסיות", o2_t="Windows Pro עם אותן תוכנות כמו במלאה: Office, 7-Zip ו-Chrome.",
  o3="Vanilla", o3_t="רק ה-Image של Windows Pro מ-Microsoft, בלי שום תוספת.",
  legacy="השתמשתי באימג'ים האלה להתקנה נקייה של Windows 11 גם במחשבים חדשים וגם במחשבים ישנים עם Legacy BIOS שאינם עומדים בדרישות החומרה של Microsoft.",
  support='אם הורדתם ממני אימג׳ של Windows ואתם צריכים עזרה בהתקנה או בשדרוג, <a href="https://help.pcninja.pro/aboutMe/contact/">אפשר לפנות אליי לתמיכה דרך PcNinja</a>.',
  notes_h="לפני ההתקנה",
  n1="שפת ה-ISO היא תמיד אנגלית (en-US). אפשר להוסיף את השפה שלכם אחרי ההתקנה, בהגדרות &gt; שעה ושפה. מדריך מפורט בדרך.",
  n2="אל תשתמשו באפשרויות של Rufus לעקיפת בדיקות החומרה.",
  n3="ההתקנה נכנסת אוטומטית למשתמש Administrator המקומי. את זה עושה הקובץ <code>autounattend.xml</code> שבתיקיית השורש של ה-ISO, והוא גם קובע שפה ואזור, מדלג על בדיקות החומרה של Setup ועוד. מחיקה שלו מבטלת את כל ההגדרות האלה, לא רק את הכניסה האוטומטית.",
  how_h="איך אני בונה את קבצי ה-ISO", how_t="כל גרסה מתחילה מהמדיה הרשמית של Microsoft באנגלית (en-US). אני משאיר רק את Windows 11 Pro, בונה קודם את ה-Image של All-in-one עם התוכנות, מתקין אותו על מחשב ייחוס, לוכד אותו עם WDS ומשלב את המלאה, הבסיסית ו-Vanilla ב-Image אחד. מדריך הטכנאים מראה כל שלב עם דוגמאות של DISM, ‏Sysprep ו-Oscdimg, כדי שתוכלו להכניס תוכנות משלכם.", how_guide="למדריך הטכנאים", how_wds="לכידה עם WDS ופתרון תקלות",
  n4="התקנות All-in-one צריכות אינטרנט (Office ו-Chrome יורדים במהלך ההתקנה). תמונות שמותקנות מראש עובדות בלי אינטרנט.",
  n5='צריכים רק Office? השתמשו ב-<a href="https://wintool.pcninja.pro/">WinTool</a>: Office, Windows Update ושדרוג Windows באפליקציה אחת.',
  older_h="גרסאות קודמות", th_ver="גרסה", th_type="סוג", th_size="גודל", dl="הורדה",
  f_home="PcNinja - דף הבית", f_help="תמיכה מרחוק", f_office="WinTool", f_gh="GitHub"),
}
LANGS = [  # code, path, dir, label, help site
    ("en", "/", "ltr", "EN", "https://help.pcninja.pro/en/", "https://www.pcninja.pro/"),
    ("es", "/es/", "ltr", "ES", "https://help.pcninja.pro/es/", "https://www.pcninja.pro/es/"),
    ("he", "/he/", "rtl", "עב", "https://help.pcninja.pro/", "https://www.pcninja.pro/he/"),
]
PATHS = {c: p for c, p, *_ in LANGS}

# Only the home address "/" redirects: to the language picked with the buttons
# (remembered in this browser), else to the browser's language (es / he), else English.
LANG_JS = """(function(){var P=%s,K='pcninja-lang',s=null,q=/[?&]lang=(en|es|he)\\b/.exec(location.search);
try{if(q){localStorage.setItem(K,q[1]);}s=localStorage.getItem(K);}catch(e){}
if(q){history.replaceState(null,'',location.pathname+location.hash);return;}
if(location.pathname!=='/')return;
if(!s){var L=navigator.languages||[navigator.language||''];for(var i=0;i<L.length;i++){var c=String(L[i]).slice(0,2).toLowerCase();if(c==='iw')c='he';if(P[c]){s=c;break;}}}
if(s&&s!=='en'&&P[s])location.replace(P[s]+location.hash);})();""" % (
    "{" + ",".join("%s:'%s'" % (c, p) for c, p in PATHS.items()) + "}")

PAGE = """<!doctype html>
<html lang="{lang}" dir="{dir}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{site}{path}">
{alternates}
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{site}{path}">
  <meta property="og:image" content="https://www.pcninja.pro/assets/logo-512.png">
  <meta name="theme-color" content="#012456">
  <link rel="icon" type="image/png" href="/assets/favicon.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/site.css">
  <script>{langjs}</script>
</head>
<body>
  <header class="topbar">
    <div class="wrap">
      <a class="brand" href="{path}"><img src="/assets/logo.png" alt="" width="40" height="40"><span>Win11 Pc Ninja</span></a>
      <div class="menus">
        <ul class="nav">
          <li><a href="{www}">{nav_home}</a></li>
          <li><a href="{help}">{nav_help}</a></li>
          <li><a href="https://wintool.pcninja.pro/">{nav_office}</a></li>
        </ul>
{langs}
      </div>
    </div>
  </header>

  <main>
    <div class="latest">
      <div class="wrap">
        <span class="tag">{latest}</span>
        <h1>{l_ver}</h1>
        <ul class="meta">
          <li>{lang_line}</li>
          <li>{pro}</li>
          <li>{update}</li>
        </ul>
        <p class="sum">{sum}</p>
        <div class="builds">
{cards}
        </div>
      </div>
    </div>

    <section>
      <div class="wrap">
        <h2 class="h2">{opts_h}</h2>
        <p class="intro">{intro}</p>
        <ol class="opts">
          <li class="opt"><span class="k">{option} 1</span><h3>{o1}</h3><p>{o1_t}</p></li>
          <li class="opt"><span class="k">{option} 2</span><h3>{o2}</h3><p>{o2_t}</p></li>
          <li class="opt"><span class="k">{option} 3</span><h3>{o3}</h3><p>{o3_t}</p></li>
        </ol>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="howto">
          <h2>{how_h}</h2>
          <p>{how_t}</p>
          <div class="links"><a class="btn btn-line" href="{gpath}">{how_guide}</a><a class="btn btn-line" href="{gpath}wds/">{how_wds}</a></div>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="note">
          <h2>{notes_h}</h2>
          <ul>
            <li>{legacy}</li>
            <li>{n1}</li>
            <li>{n2}</li>
            <li>{n3}</li>
            <li>{n4}</li>
            <li>{support}</li>
            <li>{n5}</li>
          </ul>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <h2 class="h2">{older_h}</h2>
        <div class="tbl">
          <table>
            <thead><tr><th>{th_ver}</th><th>{th_type}</th><th class="size">{th_size}</th><th><span hidden>{dl}</span></th></tr></thead>
            <tbody>
{rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <span>Win11 Pc Ninja</span>
      <ul>
        <li><a href="{www}">{f_home}</a></li>
        <li><a href="{help}">{f_help}</a></li>
        <li><a href="https://wintool.pcninja.pro/">{f_office}</a></li>
        <li><a href="{gpath}">{f_guide}</a></li>
        <li><a href="https://github.com/JavierTorresFelendler">{f_gh}</a></li>
      </ul>
    </div>
  </footer>
</body>
</html>
"""

GUIDE_PAGE = """<!doctype html>
<html lang="{lang}" dir="{dir}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{site}{path}">
{alternates}
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{site}{path}">
  <meta property="og:image" content="https://www.pcninja.pro/assets/logo-512.png">
  <meta name="theme-color" content="#012456">
  <link rel="icon" type="image/png" href="/assets/favicon.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/site.css">
  <script>{langjs}</script>
</head>
<body>
  <header class="topbar">
    <div class="wrap">
      <a class="brand" href="{home}"><img src="/assets/logo.png" alt="" width="40" height="40"><span>Win11 Pc Ninja</span></a>
      <div class="menus">
        <ul class="nav">
          <li><a href="{www}">{nav_home}</a></li>
          <li><a href="{help}">{nav_help}</a></li>
          <li><a href="https://wintool.pcninja.pro/">{nav_office}</a></li>
        </ul>
{langs}
      </div>
    </div>
  </header>

  <main>
    <div class="guide-hero">
      <div class="wrap">
        <ol class="crumbs">{crumbs}</ol>
        <h1>{h1}</h1>
        <p class="lede">{lede}</p>
      </div>
    </div>
    <div class="wrap guide">
      <nav class="toc" aria-label="{toc}">
        <h2>{toc}</h2>
        <ol>
{toc_items}
        </ol>
      </nav>
      <article class="doc">
{body}
      </article>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <span>Win11 Pc Ninja</span>
      <ul>
        <li><a href="{home}">{crumb_home}</a></li>
        <li><a href="{www}">{f_home}</a></li>
        <li><a href="{help}">{f_help}</a></li>
        <li><a href="https://github.com/JavierTorresFelendler">{f_gh}</a></li>
      </ul>
    </div>
  </footer>
</body>
</html>
"""

# Pages: key -> path below each language root
PAGES = {"home": "", "guide": "guide/", "wds": "guide/wds/"}


def page_path(code, key):
    return PATHS[code] + PAGES[key]


def alternates_for(key):
    out = "\n".join('  <link rel="alternate" hreflang="%s" href="%s%s">' % (c, SITE, page_path(c, key)) for c in PATHS)
    return out + '\n  <link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, page_path("en", key))


def langs_for(code, key):
    # Each language button goes to the same page in that language; ?lang= saves the choice.
    return '        <ul class="langs" aria-label="Language">' + "".join(
        '<li><a href="%s?lang=%s" hreflang="%s" lang="%s"%s>%s</a></li>' % (
            page_path(c, key), c, c, c, ' aria-current="true"' if c == code else "", lb)
        for c, _p, _d, lb, *_ in LANGS) + "</ul>"


def code_block(key):
    label, text = guide_code.CODE[key]
    return ('<figure class="code"><figcaption class="lbl">%s</figcaption><pre dir="ltr"><code>%s</code></pre></figure>'
            % (_html.escape(label), _html.escape(text, quote=False)))


def fill(text, code, ui):
    text = re.sub(r"\[\[code:(\w+)\]\]", lambda m: code_block(m.group(1)), text)
    text = re.sub(r"\[\[ui:(\w+)\]\]", lambda m: ui[m.group(1)], text)
    for key in PAGES:
        text = text.replace("[[%s]]" % key, page_path(code, key))
    assert "[[" not in text, "unresolved marker: " + text[text.index("[["):][:40]
    return text


def write(path, html):
    dest = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", os.path.relpath(dest, ROOT))


def build_guide(code, d, help_url, www, key):
    mod, t = GUIDE_TEXT[code], T[code]
    ui = mod.UI
    g = mod.GUIDE if key == "guide" else mod.WDS
    crumbs = ['<li><a href="%s">%s</a></li>' % (page_path(code, "home"), ui["crumb_home"])]
    if key == "wds":
        crumbs.append('<li><a href="%s">%s</a></li>' % (page_path(code, "guide"), ui["crumb_guide"]))
    toc_items = "\n".join('          <li><a href="#%s">%s</a></li>' % (sid, name) for sid, name, _ in g["sections"])
    body = "\n".join('        <section id="%s">\n          <h2>%s</h2>%s        </section>' % (
        sid, name, fill(html, code, ui)) for sid, name, html in g["sections"])
    return GUIDE_PAGE.format(
        lang=code, dir=d, site=SITE, path=page_path(code, key), alternates=alternates_for(key), langjs=LANG_JS,
        langs=langs_for(code, key), home=page_path(code, "home"), www=www, help=help_url,
        nav_home=t["nav_home"], nav_help=t["nav_help"], nav_office=t["nav_office"],
        f_home=t["f_home"], f_help=t["f_help"], f_gh=t["f_gh"], crumb_home=ui["crumb_home"],
        crumbs="".join(crumbs), title=g["title"], desc=g["desc"], h1=g["h1"], lede=g["lede"],
        toc=ui["toc"], toc_items=toc_items, body=body)


def main():
    urls = []
    for code, path, d, _label, help_url, www in LANGS:
        t = T[code]
        rows = "\n".join(
            '              <tr><td class="ver">%s</td><td class="type">%s</td><td class="size num">%s</td>'
            '<td class="dl"><a class="btn btn-line" href="%s">%s</a></td></tr>' % (v, t[ty], sz, url, t["dl"])
            for v, ty, sz, url in OLDER)
        cards = "\n".join(
            '          <div class="build%s">\n'
            '            <h2>%s%s</h2>\n'
            '            <p>%s</p>\n'
            '            <ul><li>%s</li><li>%s <b class="num" dir="ltr">%s</b></li></ul>\n'
            '            <a class="btn %s" href="%s">%s</a>\n'
            '          </div>' % (
                " rec" if b["new"] else "",
                t["c_" + b["type"]], ' <span class="pill">%s</span>' % t["new"] if b["new"] else "",
                t["c_%s_t" % b["type"]], t["c_%s_net" % b["type"]], t["size"], b["size"],
                "btn-primary" if b["new"] else "btn-ghost", b["url"], t["dl_" + b["type"]])
            for b in LATEST)
        html = PAGE.format(lang=code, dir=d, path=path, site=SITE, alternates=alternates_for("home"), langjs=LANG_JS,
                           langs=langs_for(code, "home"), help=help_url, www=www, rows=rows, cards=cards,
                           gpath=page_path(code, "guide"), f_guide=GUIDE_TEXT[code].UI["nav_guide"], l_ver=LATEST_VER, **t)
        write(path, html)
        for key in ("guide", "wds"):
            write(page_path(code, key), build_guide(code, d, help_url, www, key))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for key in PAGES:
            for c in PATHS:
                f.write("  <url><loc>%s%s</loc></url>\n" % (SITE, page_path(c, key)))
        f.write("</urlset>\n")

if __name__ == "__main__":
    main()
