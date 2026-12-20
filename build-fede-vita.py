import json, re
from urllib.parse import quote
SITE = 'https://www.unitapastoralesacrafamiglia.it'
T = open('vita-parrocchiale.html', encoding='utf-8').read()

# ---------- HEAD ----------
head_end = T.index('<link rel="stylesheet" href="assets/css/style.css">')
head = T[:head_end]
repl = {
    "<title>Vita Parrocchiale — gruppi, catechesi e carità · Unità Pastorale Sacra Famiglia</title>":
        "<title>Fede e vita concreta — avvisi e informazioni utili · Unità Pastorale Sacra Famiglia</title>",
    'content="La vita della comunità dell\'Unità Pastorale Sacra Famiglia: catechesi, coro liturgico, ministranti, Caritas, gruppi giovani e famiglie, e i tempi forti dell\'anno liturgico a Campobello di Licata."':
        'content="Avvisi della comunità, appuntamenti della Chiesa e informazioni utili per la vita di ogni giorno a Campobello di Licata: Novena e programma di Natale 2026 (Messa della Vigilia, Presepe Vivente, Festa della Sacra Famiglia, tombolata, Epifania), viaggi e pellegrinaggi (Ss. Crocifisso di San Giovanni Gemini e Presepe Vivente di Cammarata, Fatima e Santiago de Compostela), coro dei bambini «Matite Colorate», Coro del Sabato con chitarra, doposcuola gratuito, Oratorio Terza Età, presentazione dei libri sul Beato Rosario Livatino, anno pastorale, catechismo, corso di Cresima per gli adulti, festa dei bambini per Tutti i Santi, Rosario per la pace, Carta Dedicata a te, tempi di attesa del CUP."',
    'content="vita parrocchiale campobello, catechesi, caritas, gruppi giovani, coro liturgico, ministranti, anno liturgico"':
        'content="avvisi parrocchia campobello di licata, novena di natale 2026 campobello di licata, messa della vigilia di natale, orari messe natale campobello, presepe vivente campobello di licata, festa della sacra famiglia, tombolata parrocchia, pellegrinaggio crocifisso san giovanni gemini, presepe vivente cammarata 2027, pellegrinaggio fatima santiago de compostela 2027, viaggi parrocchia campobello,anno pastorale 2026 2027, iscrizioni catechismo, corso cresima adulti campobello, festa di tutti i santi bambini, ognissanti campobello di licata, coro bambini matite colorate, coro del sabato chitarra, doposcuola gratuito campobello di licata, oratorio giovanni paolo ii, oratorio terza età campobello, ricamo uncinetto tombolo, presentazione libri rosario livatino, il profumo dell’onestà don angelo chillura, rosario per la pace, carta dedicata a te 2026, cup tempi di attesa intramoenia"',
    'href="https://www.unitapastoralesacrafamiglia.it/vita-parrocchiale.html">': 'href="https://www.unitapastoralesacrafamiglia.it/fede-e-vita.html">',
    '<meta property="og:title" content="Vita Parrocchiale — gruppi, catechesi e carità">': '<meta property="og:title" content="Fede e vita concreta — avvisi e informazioni utili">',
    '<meta property="og:description" content="Catechesi, coro, ministranti, Caritas, gruppi giovani e famiglie: la comunità che cammina insieme.">':
        '<meta property="og:description" content="Gli appuntamenti della comunità e le informazioni che aiutano nella vita di ogni giorno.">',
    'content="https://www.unitapastoralesacrafamiglia.it/vita-parrocchiale.html">': 'content="https://www.unitapastoralesacrafamiglia.it/fede-e-vita.html">',
    '<meta name="twitter:title" content="Vita Parrocchiale — Unità Pastorale Sacra Famiglia">': '<meta name="twitter:title" content="Fede e vita concreta — Unità Pastorale Sacra Famiglia">',
}
for a, b in repl.items():
    assert a in head, a[:60]
    head = head.replace(a, b)

# ---------- HEADER (dal <body> all'hero) ----------
body_start = T.index('<body>')
hero_start = T.index('<section class="page-hero">')
header = T[body_start:hero_start]

# ---------- FOOTER + cookie (senza lightbox galleria) ----------
foot_start = T.index('<!-- ===== FOOTER') if '<!-- ===== FOOTER' in T else T.index('<footer')
foot_end = T.index('<!-- ===== LIGHTBOX GALLERIA ===== -->')
footer = T[foot_start:foot_end]

I = {
 'cal': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
 'clock': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 'check': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
 'zoom': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4M11 8v6M8 11h6"/></svg>',
 'ext': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
 'info': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
 'infinity': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18.2 8.2a5 5 0 1 1 0 7.6L12 12 5.8 8.2a5 5 0 1 0 0 7.6L12 12Z"/></svg>',
 'note': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
 'book': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V6a2 2 0 0 1 2-2h5v15H6a2 2 0 0 0-2 2ZM20 19V6a2 2 0 0 0-2-2h-5v15h5a2 2 0 0 1 2 2Z"/></svg>',
 'bolt': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/></svg>',
 'yarn': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="10" cy="14" r="7"/><path d="M4.6 10.4c3.4.2 7.6 3.2 8.8 9.6M6.4 7.9c3.8.6 8.2 4.7 9.2 10.3M10 7c2.6 1.6 5.2 5 5.9 8.2M15 9l7-7"/></svg>',
 'books': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5V5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2Zm0 0A2 2 0 0 0 6 21h13"/><path d="M9 7h6M9 10.5h4"/></svg>',
 'heart': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-4.3-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 12c0 4.7-7 9-7 9Z"/></svg>',
 'quote': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 7h4v4c0 3-1.5 5-4 6l-.8-1.4C7.6 14.8 8.3 13.6 8.4 12H7V7Zm8 0h4v4c0 3-1.5 5-4 6l-.8-1.4c1.4-.8 2.1-2 2.2-3.6H15V7Z"/></svg>',
}

# icone social per la barra di condivisione di ogni avviso
SH = {
 'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2a9.9 9.9 0 0 0-8.5 14.98L2 22l5.16-1.5A9.9 9.9 0 1 0 12.04 2Zm0 18.06a8.2 8.2 0 0 1-4.18-1.15l-.3-.18-3.06.9.9-2.98-.2-.31a8.17 8.17 0 1 1 6.84 3.72Zm4.5-6.12c-.25-.12-1.46-.72-1.69-.8-.23-.09-.39-.13-.56.12-.16.25-.64.8-.78.97-.14.16-.29.18-.54.06-.25-.12-1.04-.38-1.98-1.22-.73-.65-1.23-1.46-1.37-1.7-.14-.25-.02-.39.11-.51.11-.11.25-.29.37-.43.12-.15.16-.25.25-.41.08-.17.04-.31-.02-.43-.06-.13-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.42h-.48a.92.92 0 0 0-.67.31c-.23.25-.87.85-.87 2.08s.9 2.41 1.02 2.58c.12.16 1.76 2.69 4.27 3.77.6.26 1.06.41 1.42.52.6.19 1.14.16 1.57.1.48-.07 1.46-.6 1.67-1.18.2-.58.2-1.07.14-1.18-.06-.1-.23-.16-.48-.29Z"/></svg>',
 'fb': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21.9v-7.4H16l.4-3h-2.9V9.6c0-.86.25-1.45 1.49-1.45H16.6V5.47a21 21 0 0 0-2.3-.12c-2.28 0-3.84 1.39-3.84 3.95v2.2H7.9v3h2.56v7.4A10 10 0 1 1 13.5 21.9Z"/></svg>',
 'ig': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/></svg>',
 'link': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1.1 1.1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1.1-1.1"/></svg>',
}

def share_bar(key, poster, title_it, title_en, when_it, when_en):
    """Barra «Condividi» dell'avviso: il link punta alla pagina ponte avviso/<key>.html
    (anteprima dedicata per WhatsApp/Facebook, generata da build-share-avvisi.js),
    che rimanda all'avviso nella bacheca. main.js → initShareBars()."""
    url = f'{SITE}/avviso/{key}.html'
    wa = 'https://wa.me/?text=' + quote(f'*{title_it}*\n{when_it}\n\n{url}', safe='')
    fb = 'https://www.facebook.com/sharer/sharer.php?u=' + quote(url, safe='')
    at = lambda v: v.replace('"', '&quot;')
    return f'''<div class="fv-share" data-share-bar data-url="{url}" data-title-it="{at(title_it)}" data-title-en="{at(title_en)}" data-when-it="{at(when_it)}" data-when-en="{at(when_en)}" data-img="assets/img/avvisi/{poster}.jpg" data-file="{key}.jpg">
              <span class="fv-share-lbl"><span data-lang-it>Condividi</span><span data-lang-en>Share</span></span>
              <div class="fv-share-btns">
                <a class="sh sh-wa" data-sh="wa" href="{wa}" target="_blank" rel="noopener">{SH["wa"]}<span>WhatsApp</span></a>
                <a class="sh sh-fb" data-sh="fb" href="{fb}" target="_blank" rel="noopener">{SH["fb"]}<span>Facebook</span></a>
                <button class="sh sh-ig" data-sh="ig" type="button">{SH["ig"]}<span>Instagram</span></button>
                <button class="sh sh-link" data-sh="link" type="button">{SH["link"]}<span data-lang-it>Copia link</span><span data-lang-en>Copy link</span></button>
              </div>
            </div>'''

CATS = {
  'parrocchia': ('La nostra comunità', 'Our community'),
  'chiesa': ('Chiesa universale', 'Universal Church'),
  'vita': ('Vita concreta', 'Everyday life'),
  'viaggi': ('Viaggi e pellegrinaggi', 'Trips and pilgrimages'),
}

def li(items):
    return ''.join(f'<li>{I["check"]}<span><span data-lang-it>{it}</span><span data-lang-en>{en}</span></span></li>' for it, en in items)

def when(rows):
    out = ''
    for ico, it, en in rows:
        out += f'<div class="fv-when-row">{I[ico]}<span><span data-lang-it>{it}</span><span data-lang-en>{en}</span></span></div>'
    return out

def item(key, cat, start, end, d, m_it, m_en, y, poster, poster_alt, title_it, title_en, rows, text_it, text_en, facts, extra='', credit='', flag_it='', flag_en='', evergreen=False, weekly=None, wico='note', badge=None, thumb=''):
    # thumb = miniatura diversa dalla locandina (es. la colonna di una giornata): al clic si apre sempre la locandina intera
    # badge = (giornoJS|None, m_it, m_en, y_it, y_en): riquadro data con icona e due righe (es. «Tutto il 2026»)
    # weekly = (giornoJS | (giornoJS, giornoJS, …), m_it, m_en, y_it, y_en): appuntamento settimanale su uno o più giorni
    wdays = ','.join(str(x) for x in (weekly[0] if isinstance(weekly[0], (tuple, list)) else (weekly[0],))) if weekly else ''
    if weekly or badge:
        b = weekly or badge
        date_html = f'<div class="fv-date evergreen weekly" aria-hidden="true">{I[wico]}<span class="m"><span data-lang-it>{b[1]}</span><span data-lang-en>{b[2]}</span></span><span class="y"><span data-lang-it>{b[3]}</span><span data-lang-en>{b[4]}</span></span></div>'
    else:
      date_html = (f'<div class="fv-date evergreen" aria-hidden="true">{I["infinity"]}<span class="m"><span data-lang-it>Sempre</span><span data-lang-en>Always</span></span><span class="y"><span data-lang-it>valido</span><span data-lang-en>useful</span></span></div>'
                 if evergreen else
                 f'<div class="fv-date" aria-hidden="true"><span class="d">{d}</span><span class="m"><span data-lang-it>{m_it}</span><span data-lang-en>{m_en}</span></span><span class="y">{y}</span></div>')
    flag = f'<span class="fv-flag"><span data-lang-it>{flag_it}</span><span data-lang-en>{flag_en}</span></span>' if flag_it else ''
    return f'''
      <article class="fv-item" id="{key}" data-cat="{cat}"{f' data-weekly="{wdays}"' if weekly else ''}{f' data-start="{start}"' if start else ''}{f' data-end="{end}"' if end else ''} data-reveal>
        {date_html}
        <div class="fv-card">
          <button class="fv-poster" type="button" data-poster="assets/img/avvisi/{poster}.jpg" data-caption-it="{title_it}" data-caption-en="{title_en}" aria-label="Apri la locandina: {title_it}">
            <img src="assets/img/avvisi/{thumb or poster}-t.jpg" alt="{poster_alt}" loading="lazy" width="560" height="560">
            <span class="fv-zoom">{I["zoom"]}<span data-lang-it>Locandina</span><span data-lang-en>Poster</span></span>
          </button>
          <div class="fv-body">
            <div class="fv-tags"><span class="fv-tag {cat}"><span data-lang-it>{CATS[cat][0]}</span><span data-lang-en>{CATS[cat][1]}</span></span>{flag}<span class="fv-status" hidden></span></div>
            <h3 data-lang-it>{title_it}</h3><h3 data-lang-en>{title_en}</h3>
            <div class="fv-when">{when(rows)}</div>
            <p data-lang-it>{text_it}</p>
            <p data-lang-en>{text_en}</p>
            <ul class="fv-facts">{li(facts)}</ul>
            {extra}
            {credit}
            {share_bar(key, poster, title_it, title_en, rows[0][1], rows[0][2])}
          </div>
        </div>
      </article>'''

DL_CATECHISMO = '''<div class="dl-box" id="moduli-catechismo">
              <p class="dl-head"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg><span data-lang-it>Moduli da scaricare</span><span data-lang-en>Forms to download</span></p>
              <div class="dl-list">
                <a class="dl-item" id="modulo-iscrizione-catechismo" href="assets/doc/modulo-iscrizione-catechismo-2026-2027.pdf" target="_blank" rel="noopener" type="application/pdf">
                  <span class="dl-ico" aria-hidden="true">PDF</span>
                  <span class="dl-txt"><b><span data-lang-it>Modulo di iscrizione 2026/2027</span><span data-lang-en>Enrolment form 2026/2027</span></b><small><span data-lang-it>2 pagine · 115 KB</span><span data-lang-en>2 pages · 115 KB · in Italian</span></small></span>
                  <span class="dl-go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v12M7 11l5 5 5-5M5 20h14"/></svg></span>
                </a>
                <a class="dl-item" id="informativa-privacy-catechismo" href="assets/doc/informativa-privacy-catechismo.pdf" target="_blank" rel="noopener" type="application/pdf">
                  <span class="dl-ico" aria-hidden="true">PDF</span>
                  <span class="dl-txt"><b><span data-lang-it>Informativa e consenso privacy</span><span data-lang-en>Privacy notice and consent</span></b><small><span data-lang-it>1 pagina · 86 KB</span><span data-lang-en>1 page · 86 KB · in Italian</span></small></span>
                  <span class="dl-go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v12M7 11l5 5 5-5M5 20h14"/></svg></span>
                </a>
              </div>
              <ol class="dl-steps">
                <li><b>1</b><span data-lang-it>Stampa entrambi i moduli</span><span data-lang-en>Print both forms</span></li>
                <li><b>2</b><span data-lang-it>Compila e firma (entrambi i genitori)</span><span data-lang-en>Fill in and sign (both parents)</span></li>
                <li><b>3</b><span data-lang-it>Consegnali in parrocchia</span><span data-lang-en>Hand them in at the parish</span></li>
              </ol>
            </div>'''

items = []

# ★ Natale 2026 — Novena (16–24 dicembre) e programma delle feste fino al Battesimo di Gesù (10 gennaio 2027).
#   Trascritto dalla locandina del parroco (images/avvisi/natale-2026.jpg); in evidenza anche in home (#natale-2026).
#   Tuple: (classe, giorno IT, giorno EN, titolo IT, titolo EN, nota IT, nota EN, righe, piede IT, piede EN)
GM, SG = 'Chiesa di Gesù e Maria', 'Chiesa di San Giuseppe'
GM_EN, SG_EN = 'Church of Gesù e Maria', 'Church of San Giuseppe'
def messe(*rows):
    return [(t, f'Santa Messa · {GM if c == "gm" else SG}', f'Holy Mass · {GM_EN if c == "gm" else SG_EN}') for t, c in rows]
NAT_DAYS = [
  ('', 'Dal 16 al 24 dicembre', 'From 16 to 24 December', 'Novena di Natale in parrocchia', 'Christmas Novena in the parishes',
   'Secondo i giorni di alternanza delle due parrocchie.', 'Following the alternating days of the two parishes.', [
    ('17:00', 'Rosario', 'Rosary'),
    ('17:30', 'Santa Messa con la Novena di Natale', 'Holy Mass with the Christmas Novena')],
   "<strong>Novena nei quartieri</strong> (bisogna prenotarsi): chi ha fatto un bel presepe può chiedere al Parroco di fare la Novena e la benedizione nella propria casa, invitando il vicinato.",
   "<strong>Novena in the neighbourhoods</strong> (booking required): anyone who has made a nice nativity scene can ask the parish priest to hold the Novena and the blessing in their home, inviting the neighbours."),
  (' is-eve', 'Giovedì 24 dicembre', 'Thursday 24 December', 'Vigilia di Natale · Parrocchia Gesù e Maria', 'Christmas Eve · Gesù e Maria parish', '', '', [
    ('10:00', 'Scambio degli auguri con i sacerdoti: ognuno può passare liberamente in parrocchia per un saluto', 'Exchange of Christmas greetings with the priests: everyone is welcome to drop in at the parish to say hello'),
    ('16:45', 'Confessioni, fino alle 19:00', 'Confessions, until 7 pm'),
    ('20:00', '<strong>Santa Messa della Vigilia di Natale</strong>', '<strong>Christmas Eve Holy Mass</strong>')], '', ''),
  (' is-feast', 'Venerdì 25 dicembre', 'Friday 25 December', 'Natale del Signore', 'The Nativity of the Lord', '', '',
   messe(('9:30', 'gm'), ('11:00', 'sg'), ('18:00', 'gm'), ('18:30', 'sg')), '', ''),
  ('', 'Sabato 26 dicembre', 'Saturday 26 December', 'Apertura del Presepe Vivente', 'Opening of the Living Nativity', '', '', [
    *messe(('17:30', 'gm')),
    ('18:30', '<strong>Inaugurazione e apertura del Presepe Vivente</strong>', '<strong>Inauguration and opening of the Living Nativity</strong>')], '', ''),
  (' is-feast', 'Domenica 27 dicembre', 'Sunday 27 December', 'Festa della Sacra Famiglia', 'Feast of the Holy Family',
   'Rinnovo delle promesse matrimoniali e benedizione delle famiglie presenti.', 'Renewal of marriage vows and blessing of the families present.',
   messe(('9:30', 'gm'), ('18:00', 'gm'), ('18:30', 'sg')), '', ''),
  ('', 'Lunedì 28 dicembre', 'Monday 28 December', "Tombolata dell'Unità Pastorale", 'Pastoral Unit tombola night', '', '', [
    ('19:30', 'Tombolata nel salone di San Giuseppe', 'Tombola in the San Giuseppe parish hall')],
   'Ognuno porta un dolce o un panettone da condividere e una bibita.', 'Everyone brings a dessert or a panettone to share and a drink.'),
  ('', 'Giovedì 31 dicembre', 'Thursday 31 December', "Ringraziamento di fine anno", 'End-of-year thanksgiving', '', '', [
    ('10:00', 'Santa Messa di Ringraziamento e canto del <em>Te Deum</em>', 'Holy Mass of Thanksgiving and singing of the <em>Te Deum</em>')], '', ''),
  ('', 'Venerdì 1° gennaio 2027', 'Friday 1 January 2027', 'Maria Santissima Madre di Dio', 'Mary, Mother of God', '', '',
   messe(('9:30', 'gm'), ('18:00', 'gm'), ('18:30', 'sg')), '', ''),
  ('', 'Domenica 3 gennaio', 'Sunday 3 January', "Pellegrinaggio e gita dell'Unità Pastorale", 'Pastoral Unit pilgrimage and outing',
   'A San Giovanni Gemini e Cammarata: <a href="#pellegrinaggio-crocifisso-cammarata-2027">programma e prenotazioni</a>.', 'To San Giovanni Gemini and Cammarata: <a href="#pellegrinaggio-crocifisso-cammarata-2027">programme and booking</a>.',
   messe(('9:30', 'gm'), ('18:00', 'gm')),
   'In questa domenica la Santa Messa si celebra <strong>solamente nella Chiesa di Gesù e Maria</strong>.', 'On this Sunday Holy Mass is celebrated <strong>only in the Church of Gesù e Maria</strong>.'),
  ('', 'Mercoledì 6 gennaio 2027', 'Wednesday 6 January 2027', 'Epifania del Signore', 'Epiphany of the Lord', '', '', [
    *messe(('9:30', 'gm'), ('18:00', 'gm'), ('18:30', 'sg'))[:2],
    ('18:30', 'Santa Messa · Chiesa di San Giuseppe, <strong>con la presenza dei Re Magi</strong>; a seguire la processione verso la Grotta', 'Holy Mass · Church of San Giuseppe, <strong>with the Three Kings</strong>; followed by the procession to the Grotto')], '', ''),
  ('', 'Domenica 10 gennaio', 'Sunday 10 January', 'Battesimo di Gesù', 'Baptism of the Lord',
   'Durante la Messa, rinnovo delle Promesse battesimali.', 'During Mass, renewal of baptismal promises.',
   messe(('9:30', 'gm'), ('18:00', 'gm'), ('18:30', 'sg')), '', ''),
]

def nat_program():
    out = ''
    for cls, d_it, d_en, g_it, g_en, n_it, n_en, rows, f_it, f_en in NAT_DAYS:
        lis = ''.join(f'<li><time>{t}</time><span><span data-lang-it>{it}</span><span data-lang-en>{en}</span></span></li>' for t, it, en in rows)
        note = f'<p class="imm-note"><span data-lang-it>{n_it}</span><span data-lang-en>{n_en}</span></p>' if n_it else ''
        foot = f'<p class="imm-foot"><span data-lang-it>{f_it}</span><span data-lang-en>{f_en}</span></p>' if f_it else ''
        out += (f'<li class="imm-day{cls}"><div class="imm-day-h"><b><span data-lang-it>{d_it}</span><span data-lang-en>{d_en}</span></b>'
                f'<em><span data-lang-it>{g_it}</span><span data-lang-en>{g_en}</span></em></div>{note}<ul>{lis}</ul>{foot}</li>')
    return f'''<details class="imm-program" open>
              <summary><span data-lang-it>Il programma giorno per giorno</span><span data-lang-en>The programme day by day</span></summary>
              <ol class="imm-days">{out}</ol>
            </details>
            <div class="proc-tradition">{I["heart"]}<p><span data-lang-it><strong>Lotteria di Beneficenza</strong>, aperta per tutto il periodo della Novena e di Natale. Vieni e vedi!</span><span data-lang-en><strong>Charity Lottery</strong>, open throughout the Novena and Christmas season. Come and see!</span></p></div>'''

items.append(item('natale-2026', 'parrocchia', '2026-12-16', '2027-01-10', '', '', '', '',
  'natale-2026', "Locandina dell'Unità Pastorale Sacra Famiglia di Campobello di Licata per la Novena di Natale dal 16 al 24 dicembre 2026: la Sacra Famiglia nella grotta, con Gesù Bambino nella mangiatoia, la stella cometa e il programma delle celebrazioni fino al Battesimo di Gesù del 10 gennaio 2027",
  'Natale 2026: Novena e programma delle feste', 'Christmas 2026: Novena and programme of celebrations',
  [('cal', 'Dal 16 dicembre 2026 al 10 gennaio 2027 · Novena e celebrazioni di Natale', 'From 16 December 2026 to 10 January 2027 · Novena and Christmas celebrations'),
   ('clock', 'Giovedì 24 dicembre, ore 20:00 · Santa Messa della Vigilia di Natale a Gesù e Maria', 'Thursday 24 December, 8 pm · Christmas Eve Holy Mass at Gesù e Maria'),
   ('pin', 'Chiese di Gesù e Maria e di San Giuseppe', 'Churches of Gesù e Maria and San Giuseppe')],
  "L'Unità Pastorale si prepara al <strong>Natale del Signore</strong> con la Novena, in parrocchia e nelle case, e vive insieme le feste fino al Battesimo di Gesù: la Messa della Vigilia, il Presepe Vivente, la <strong>Festa della Sacra Famiglia</strong> che dà il nome alla nostra comunità, la tombolata, il <em>Te Deum</em> di fine anno, il pellegrinaggio e l'Epifania con i Re Magi.",
  "The Pastoral Unit prepares for the <strong>Nativity of the Lord</strong> with the Novena, in church and in people's homes, and celebrates together until the Baptism of the Lord: Christmas Eve Mass, the Living Nativity, the <strong>Feast of the Holy Family</strong> that gives our community its name, the tombola night, the year-end <em>Te Deum</em>, the pilgrimage and the Epiphany with the Three Kings.",
  [("<strong>Novena dal 16 al 24 dicembre</strong>: ore 17:00 Rosario e ore 17:30 Santa Messa con la Novena, secondo l'alternanza delle parrocchie; nei quartieri, presso le famiglie che lo chiedono al Parroco.", "<strong>Novena from 16 to 24 December</strong>: 5 pm Rosary and 5:30 pm Holy Mass with the Novena, alternating between the parishes; in the neighbourhoods, in the homes of families who ask the parish priest."),
   ("<strong>Vigilia, giovedì 24 dicembre</strong> (Gesù e Maria): confessioni dalle 16:45 alle 19:00 e alle <strong>20:00</strong> la Messa della Vigilia.", "<strong>Christmas Eve, Thursday 24 December</strong> (Gesù e Maria): confessions from 4:45 to 7 pm and at <strong>8 pm</strong> Christmas Eve Mass."),
   ("<strong>Natale, venerdì 25 dicembre</strong>: Sante Messe alle 9:30 e 18:00 a Gesù e Maria, alle 11:00 e 18:30 a San Giuseppe.", "<strong>Christmas Day, Friday 25 December</strong>: Holy Mass at 9:30 am and 6 pm at Gesù e Maria, at 11 am and 6:30 pm at San Giuseppe."),
   ("<strong>Domenica 27 dicembre, Festa della Sacra Famiglia</strong>: rinnovo delle promesse matrimoniali e benedizione delle famiglie.", "<strong>Sunday 27 December, Feast of the Holy Family</strong>: renewal of marriage vows and blessing of families.")],
  extra=nat_program() + f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Oggi, nella città di Davide, è nato per voi un Salvatore, che è Cristo Signore»</span><span data-lang-en>“To you is born this day in the city of David a Saviour, who is Christ the Lord”</span> <cite>Lc 2,11</cite></p></blockquote>',
  flag_it='Tempo di Natale', flag_en='Christmas season',
  badge=(None, '16 dic', '16 Dec', '10 gen', '10 Jan'), wico='cal'))

# ★ Festa dell'Immacolata 2026 — novena e festa (29 novembre – 8 dicembre), Chiesa di Gesù e Maria.
#   Programma trascritto dalla locandina (images/avvisi/festa-immacolata-2026.jpg); in evidenza anche in home (#festa-immacolata).
IMM_DAYS = [
  ('Domenica 29 novembre', 'Sunday 29 November', 'Giornata delle Famiglie', 'Day of Families', '', '', [
    ('9:30', 'Santa Messa presieduta da P. Augustino', 'Holy Mass presided by Fr Augustino'),
    ('11:00', 'Santa Messa presieduta da P. Marco con i bambini e i ragazzi del catechismo e le famiglie', 'Holy Mass presided by Fr Marco with the catechism children and young people and their families'),
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta da don Giuseppe Cumbo, Vicario Generale', 'Holy Mass presided by Fr Giuseppe Cumbo, Vicar General')],
   "Inaugurazione e apertura della <strong>Lotteria</strong> nel salone della Parrocchia.", "Opening of the <strong>Lottery</strong> in the parish hall."),
  ('Lunedì 30 novembre', 'Monday 30 November', 'Giornata degli anziani e dei nonni', 'Day of the elderly and grandparents', '', '', [
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta da don Alessio Caruana e benedizione dei nonni e degli anziani', 'Holy Mass presided by Fr Alessio Caruana and blessing of grandparents and the elderly')], '', ''),
  ('Martedì 1° dicembre', 'Tuesday 1 December', 'Giornata di preghiera per gli ammalati', 'Day of prayer for the sick', '', '', [
    ('17:30', "Rosario (animato dai Ministri straordinari dell'Eucaristia) e Novena", 'Rosary (led by the Extraordinary Ministers of the Eucharist) and Novena'),
    ('18:00', 'Santa Messa presieduta da don Gioacchino Scimè e Unzione degli infermi per i malati presenti', 'Holy Mass presided by Fr Gioacchino Scimè and Anointing of the Sick for the sick who are present')], '', ''),
  ('Mercoledì 2 dicembre', 'Wednesday 2 December', 'Giornata per la Vita e Giornata della Carità', 'Day for Life and Day of Charity',
   'Raccolta di generi alimentari e prodotti per neonati e bambini a sostegno del Centro di aiuto alla Vita; raccolta di offerte e generi alimentari per i poveri.',
   'Collection of food and products for newborns and children in support of the Pro-Life Help Centre; collection of offerings and food for the poor.', [
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta da don Leo Argento, con la benedizione dei neonati e delle mamme in attesa', 'Holy Mass presided by Fr Leo Argento, with the blessing of newborns and expectant mothers')], '', ''),
  ('Giovedì 3 dicembre', 'Thursday 3 December', 'Giornata degli emigranti e dei disoccupati', 'Day of emigrants and the unemployed', '', '', [
    ('17:30', 'Rosario', 'Rosary'),
    ('18:00', 'Santa Messa con P. Augustino', 'Holy Mass with Fr Augustino')], '', ''),
  ('Venerdì 4 dicembre', 'Friday 4 December', 'Giornata della Carità · primo venerdì del mese', 'Day of Charity · first Friday of the month',
   'Raccolta di offerte e generi alimentari per i poveri.', 'Collection of offerings and food for the poor.', [
    ('17:00', 'Adorazione, Rosario e Novena', 'Adoration, Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta da don Salvatore Falzone, Cappellano dei Carabinieri', 'Holy Mass presided by Fr Salvatore Falzone, Chaplain of the Carabinieri'),
    ('19:00', 'Concerto dei bambini del coro «Matite Colorate» dell\'Unità Pastorale', 'Concert by the children of the Pastoral Unit\'s “Matite Colorate” choir')], '', ''),
  ('Sabato 5 dicembre', 'Saturday 5 December', 'Giornata delle Vocazioni', 'Day of Vocations', '', '', [
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta dal Rettore del Seminario, don Giuseppe Agrò, con la presenza del Seminario', 'Holy Mass presided by the Rector of the Seminary, Fr Giuseppe Agrò, with the seminarians'),
    ('19:00', 'Agape fraterna: ognuno porta qualcosa (tavola calda, dolce o bibita)', 'Fraternal agape: everyone brings something (savoury food, a dessert or a drink)')], '', ''),
  ('Domenica 6 dicembre', 'Sunday 6 December', 'Giornata degli imprenditori e dei lavoratori', 'Day of entrepreneurs and workers', '', '', [
    ('9:30', 'Santa Messa presieduta da P. Augustino', 'Holy Mass presided by Fr Augustino'),
    ('11:00', 'Santa Messa presieduta da P. Marco con i bambini e i ragazzi del catechismo e le famiglie', 'Holy Mass presided by Fr Marco with the catechism children and young people and their families'),
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa', 'Holy Mass')], '', ''),
  ('Lunedì 7 dicembre', 'Monday 7 December', 'Vigilia dell\'Immacolata', 'Eve of the Immaculate Conception', '', '', [
    ('17:30', 'Rosario e Novena', 'Rosary and Novena'),
    ('18:00', 'Santa Messa presieduta dall\'Arcivescovo, don Alessandro Damiano', 'Holy Mass presided by the Archbishop, Alessandro Damiano'),
    ('19:00', 'Primi Vespri nella Solennità dell\'Immacolata', 'First Vespers of the Solemnity of the Immaculate Conception'),
    ('19:45', '<strong>Falò dell\'Immacolata e tradizionale «muffulittata»</strong>', '<strong>Bonfire of the Immaculate and the traditional “muffulittata”</strong>')], '', ''),
  ('Martedì 8 dicembre', 'Tuesday 8 December', 'Solennità dell\'Immacolata Concezione', 'Solemnity of the Immaculate Conception', '', '', [
    ('9:30', 'Santa Messa presieduta da P. Augustino', 'Holy Mass presided by Fr Augustino'),
    ('11:00', 'Santa Messa solenne presieduta dal Vescovo emerito di Nicosia, don Salvatore Muratore', 'Solemn Holy Mass presided by the Bishop Emeritus of Nicosia, Salvatore Muratore'),
    ('18:00', 'Santa Messa presieduta da don Giuseppe Costanza, animata dal Coro polifonico «Alma Laetitia Cantorum»', 'Holy Mass presided by Fr Giuseppe Costanza, with the polyphonic choir “Alma Laetitia Cantorum”'),
    ('', 'A seguire la <strong>Processione</strong>, con la presenza delle Autorità civili e militari del paese', 'Followed by the <strong>Procession</strong>, with the town\'s civil and military authorities')],
   'Prima che il Simulacro rientri in chiesa, <strong>Atto di affidamento della città alla Vergine Immacolata</strong>.', 'Before the statue re-enters the church, <strong>Act of entrustment of the town to the Immaculate Virgin</strong>.'),
]

def imm_program():
    out = ''
    for i, (d_it, d_en, g_it, g_en, n_it, n_en, rows, f_it, f_en) in enumerate(IMM_DAYS):
        cls = ' is-feast' if i == len(IMM_DAYS) - 1 else (' is-eve' if i == len(IMM_DAYS) - 2 else '')
        lis = ''.join(f'<li><time>{t}</time><span><span data-lang-it>{it}</span><span data-lang-en>{en}</span></span></li>' for t, it, en in rows)
        note = f'<p class="imm-note"><span data-lang-it>{n_it}</span><span data-lang-en>{n_en}</span></p>' if n_it else ''
        foot = f'<p class="imm-foot"><span data-lang-it>{f_it}</span><span data-lang-en>{f_en}</span></p>' if f_it else ''
        out += (f'<li class="imm-day{cls}"><div class="imm-day-h"><b><span data-lang-it>{d_it}</span><span data-lang-en>{d_en}</span></b>'
                f'<em><span data-lang-it>{g_it}</span><span data-lang-en>{g_en}</span></em></div>{note}<ul>{lis}</ul>{foot}</li>')
    return f'''<details class="imm-program" open>
              <summary><span data-lang-it>Il programma giorno per giorno</span><span data-lang-en>The programme day by day</span></summary>
              <ol class="imm-days">{out}</ol>
            </details>'''

items.append(item('festa-immacolata-2026', 'parrocchia', '2026-11-29', '2026-12-08', '', '', '', '',
  'festa-immacolata-2026', "Locandina del programma della Festa dell'Immacolata 2026 della Comunità ecclesiale di Campobello di Licata e dell'Unità Pastorale Sacra Famiglia: il simulacro dorato dell'Immacolata tra i gigli, la chiesa di Gesù e Maria illuminata di sera e il programma dal 29 novembre all'8 dicembre",
  "Festa dell'Immacolata 2026: novena e programma", 'Feast of the Immaculate Conception 2026: novena and programme',
  [('cal', 'Dal 29 novembre all\'8 dicembre · ogni sera Rosario e Novena e Santa Messa alle 18:00', 'From 29 November to 8 December · every evening Rosary, Novena and Holy Mass at 6 pm'),
   ('clock', 'Lunedì 7 dicembre, ore 19:45 · Falò dell\'Immacolata e «muffulittata»', 'Monday 7 December, 7:45 pm · Bonfire of the Immaculate and “muffulittata”'),
   ('pin', 'Chiesa di Gesù e Maria', 'Church of Gesù e Maria')],
  "La Comunità ecclesiale di Campobello di Licata e l'Unità Pastorale Sacra Famiglia si preparano alla <strong>Solennità dell'Immacolata</strong> con dieci giorni di preghiera: ogni giornata è dedicata a una parte della comunità, dalle famiglie agli ammalati, dai nonni ai lavoratori. Il programma culmina nel falò della sera del 7 dicembre e, l'8 dicembre, nella Messa solenne e nella processione per le vie del paese.",
  "The Church community of Campobello di Licata and the Sacra Famiglia Pastoral Unit prepare for the <strong>Solemnity of the Immaculate Conception</strong> with ten days of prayer: each day is dedicated to a part of the community, from families to the sick, from grandparents to workers. The programme culminates in the bonfire on the evening of 7 December and, on 8 December, in the solemn Mass and the procession through the town.",
  [("<strong>Domenica 29 novembre</strong>: apertura con la Giornata delle Famiglie e inaugurazione della Lotteria nel salone della Parrocchia.", "<strong>Sunday 29 November</strong>: opening with the Day of Families and the start of the Lottery in the parish hall."),
   ("<strong>Mercoledì 2 e venerdì 4 dicembre</strong>: raccolte per i poveri e per il Centro di aiuto alla Vita (generi alimentari, prodotti per neonati e bambini).", "<strong>Wednesday 2 and Friday 4 December</strong>: collections for the poor and for the Pro-Life Help Centre (food, products for newborns and children)."),
   ("<strong>Lunedì 7 dicembre</strong>: Messa presieduta dall'Arcivescovo, Primi Vespri e alle 19:45 il <strong>falò dell'Immacolata</strong> con la tradizionale «muffulittata».", "<strong>Monday 7 December</strong>: Mass presided by the Archbishop, First Vespers and at 7:45 pm the <strong>bonfire of the Immaculate</strong> with the traditional “muffulittata”."),
   ("<strong>Martedì 8 dicembre</strong>: Messe alle 9:30, 11:00 (solenne, con il Vescovo emerito di Nicosia) e 18:00, poi la <strong>processione</strong> e l'Atto di affidamento della città alla Vergine Immacolata.", "<strong>Tuesday 8 December</strong>: Masses at 9:30 am, 11 am (solemn, with the Bishop Emeritus of Nicosia) and 6 pm, then the <strong>procession</strong> and the Act of entrustment of the town to the Immaculate Virgin.")],
  extra=imm_program() + f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Ave, piena di grazia, il Signore è con te»</span><span data-lang-en>“Hail, full of grace, the Lord is with you”</span> <cite>Lc 1,28</cite></p></blockquote>',
  flag_it='Festa della comunità', flag_en='Community feast',
  badge=(None, '29 nov', '29 Nov', '8 dic', '8 Dec'), wico='cal'))

# ★ Processione dell'Immacolata — martedì 8 dicembre 2026, dopo la Messa delle 18:00, partenza e rientro a Gesù e Maria.
#   Mappa del parroco (images/avvisi/percorso-processione-immacolata-2026.jpg, ritagliata dalla foto del foglio) +
#   immagine del simulacro col nuovo mantello (images/avvisi/processione-immacolata-2026.jpg = locandina/anteprima social).
PROC_VIE = ['Via Napoli', 'Via Mazzini', 'Via Nicotera', 'Via Montenero', 'Via Libertà', 'Via Gen. Medici', 'Via Solferino',
            'Via Montenero', 'Largo Martiri di Modena', 'Via della Resistenza', 'Via Taranto', 'Via Indipendenza', 'Via Montalbo',
            'Via XXI Aprile', "Via D'Azeglio", 'Via Cascino', 'Via Vittorio Emanuele', 'Via Napoli']

def proc_route():
    vie = ''.join(f'<li>{v}</li>' for v in PROC_VIE)
    return f'''<div class="proc-route">
              <button class="proc-map" type="button" data-poster="assets/img/avvisi/percorso-processione-immacolata-2026.jpg" data-caption-it="Il percorso della processione dell'Immacolata · martedì 8 dicembre 2026" data-caption-en="The route of the Immaculate Conception procession · Tuesday 8 December 2026" aria-label="Apri la mappa del percorso della processione">
                <img src="assets/img/avvisi/percorso-processione-immacolata-2026-t.jpg" alt="Mappa di Campobello di Licata con il percorso della processione dell'Immacolata segnato in verde, dalla Chiesa di Gesù e Maria in Via Napoli fino alla Chiesa di San Giuseppe e ritorno" loading="lazy" width="560" height="776">
                <span class="fv-zoom">{I["zoom"]}<span data-lang-it>Ingrandisci la mappa</span><span data-lang-en>Enlarge the map</span></span>
              </button>
              <div class="proc-steps">
                <p class="proc-h">{I["pin"]}<span data-lang-it>Le vie del percorso</span><span data-lang-en>The streets of the route</span></p>
                <ol class="proc-list">
                  <li class="proc-end"><span data-lang-it>Partenza: Chiesa di Gesù e Maria</span><span data-lang-en>Start: Church of Gesù e Maria</span></li>
                  {vie}
                  <li class="proc-end"><span data-lang-it>Rientro: Chiesa di Gesù e Maria</span><span data-lang-en>Return: Church of Gesù e Maria</span></li>
                </ol>
              </div>
            </div>
            <div class="proc-tradition">{I["heart"]}<p><span data-lang-it><strong>Secondo la nostra bella tradizione</strong>, chi vuole può accogliere il passaggio della Madre Celeste mettendo alle finestre e ai balconi <strong>coperte o lenzuola bianche, luci e altarini</strong>. Dio ci benedica.</span><span data-lang-en><strong>Following our beautiful tradition</strong>, anyone who wishes can welcome the passing of our Heavenly Mother by hanging <strong>white blankets or sheets, lights and small altars</strong> from windows and balconies. God bless us.</span></p></div>'''

items.append(item('processione-immacolata-2026', 'parrocchia', '2026-12-08', '2026-12-08', '8', 'dicembre', 'December', '2026',
  'processione-immacolata-2026', "Il simulacro dell'Immacolata della Chiesa di Gesù e Maria con il nuovo mantello di velluto blu ricamato in oro, la corona e l'aureola di dodici stelle, tra gigli bianchi, rose gialle e due lumi accesi",
  "Processione dell'Immacolata: il percorso", 'Procession of the Immaculate Conception: the route',
  [('clock', 'Martedì 8 dicembre · dopo la Santa Messa delle 18:00', 'Tuesday 8 December · after the 6 pm Holy Mass'),
   ('pin', 'Partenza e rientro: Chiesa di Gesù e Maria', 'Start and return: Church of Gesù e Maria')],
  "Nella sera della Solennità il <strong>Simulacro dell'Immacolata</strong> esce dalla Chiesa di Gesù e Maria e attraversa le vie del paese, passando anche davanti alla Chiesa di San Giuseppe, per tornare poi a Gesù e Maria. Ecco il percorso, con la mappa da ingrandire.",
  "On the evening of the Solemnity the <strong>statue of the Immaculate Virgin</strong> leaves the Church of Gesù e Maria and passes through the streets of the town, including in front of the Church of San Giuseppe, before returning to Gesù e Maria. Here is the route, with a map you can enlarge.",
  [("La processione segue la <strong>Santa Messa delle 18:00</strong>, animata dal Coro polifonico «Alma Laetitia Cantorum», con la presenza delle Autorità civili e militari.", "The procession follows the <strong>6 pm Holy Mass</strong>, with the polyphonic choir “Alma Laetitia Cantorum”, in the presence of the civil and military authorities."),
   ("Prima che il Simulacro rientri in chiesa, <strong>Atto di affidamento della città alla Vergine Immacolata</strong>.", "Before the statue re-enters the church, <strong>Act of entrustment of the town to the Immaculate Virgin</strong>."),
   ("Il programma completo della festa è nell'avviso <a href=\"#festa-immacolata-2026\">Festa dell'Immacolata 2026</a>.", "The full programme of the feast is in the notice <a href=\"#festa-immacolata-2026\">Feast of the Immaculate Conception 2026</a>.")],
  extra=proc_route(),
  flag_it='Percorso e mappa', flag_en='Route and map'))


# 0) Coro dei bambini «Matite Colorate» — ogni venerdì 18:15, iscrizioni aperte
items.append(item('coro-matite-colorate', 'parrocchia', '', '', '', '', '', '',
  'coro-matite-colorate', 'Locandina: iscrizioni aperte al coro dei bambini «Matite Colorate», ogni venerdì alle 18:15 nella Chiesa di San Giuseppe',
  'Coro dei bambini «Matite Colorate»: iscrizioni aperte', "Children's choir “Matite Colorate”: enrolment open",
  [('clock', 'Ogni venerdì, alle ore 18:15', 'Every Friday at 6:15 pm'),
   ('pin', 'Chiesa di San Giuseppe', 'Church of San Giuseppe')],
  "La nostra Unità Pastorale invita tutti i bambini a vivere insieme la gioia del canto e della musica. «Matite Colorate» è un'occasione per stare insieme, fare amicizia e scoprire quanto è bello cantare e lodare il Signore con il cuore!",
  "Our Pastoral Unit invites all children to share the joy of singing and music. “Matite Colorate” (Coloured Pencils) is a chance to be together, make friends and discover how beautiful it is to sing and praise the Lord with all their heart!",
  [("Iscrizioni aperte a <strong>tutti i bambini</strong>: vi aspettiamo con gioia, non mancate!", "Enrolment is open to <strong>all children</strong>: we look forward to seeing you, don't miss it!"),
   ("Tante piccole voci, tanti colori, un unico grande coro.", "Many little voices, many colours, one great choir."),
   ("Per informazioni rivolgetevi ai sacerdoti in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.", "For information ask the priests at the parish or <a href=\"contatti.html\">write to us</a>.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Cantare è bello, ma cantare per Dio lo è ancora di più!»</span><span data-lang-en>“Singing is beautiful, but singing for God is even more so!”</span></p></blockquote>',
  flag_it='Iscrizioni aperte', flag_en='Enrolment open',
  weekly=(5, 'Ogni venerdì', 'Every Friday', 'ore 18:15', '6:15 pm')))

# 0a) Coro del Sabato con chitarra — prove ogni giovedì 19:00–20:00, Chiesa di Gesù e Maria
items.append(item('coro-del-sabato', 'parrocchia', '', '', '', '', '', '',
  'coro-del-sabato', "Locandina: Coro del Sabato con chitarra, cantiamo insieme per lodare il Signore e rendere più bella la nostra preghiera. Prove ogni giovedì dalle 19:00 alle 20:00 presso la Chiesa di Gesù e Maria, Campobello di Licata",
  'Coro del Sabato con chitarra', 'Saturday Choir with guitar',
  [('clock', 'Prove ogni giovedì, dalle 19:00 alle 20:00', 'Rehearsals every Thursday, 7–8 pm'),
   ('pin', 'Chiesa di Gesù e Maria', 'Church of Gesù e Maria')],
  "<strong>Cantiamo insieme</strong> per lodare il Signore e rendere più bella la nostra preghiera! Il Coro del Sabato, accompagnato dalla chitarra, si ritrova per le prove ogni giovedì sera nella Chiesa di Gesù e Maria: chi ama cantare è il benvenuto.",
  "<strong>Let's sing together</strong> to praise the Lord and make our prayer more beautiful! The Saturday Choir, accompanied by guitar, meets for rehearsals every Thursday evening in the Church of Gesù e Maria: anyone who loves singing is welcome.",
  [("Prove <strong>ogni giovedì</strong>, dalle <strong>19:00</strong> alle <strong>20:00</strong>.", "Rehearsals <strong>every Thursday</strong>, from <strong>7</strong> to <strong>8 pm</strong>."),
   ("Non servono esperienze particolari: basta il desiderio di cantare e di pregare insieme.", "No special experience needed: just the wish to sing and pray together."),
   ("Per informazioni rivolgetevi ai sacerdoti in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.", "For information ask the priests at the parish or <a href=\"contatti.html\">write to us</a>.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«La musica del cuore, per il cuore di Dio.»</span><span data-lang-en>“Music from the heart, for the heart of God.”</span></p></blockquote>',
  flag_it='Aperto a tutti', flag_en='Open to all',
  weekly=(4, 'Ogni giovedì', 'Every Thursday', 'ore 19:00–20:00', '7–8 pm')))

# 0b) Doposcuola gratuito — ogni giovedì 15:30–17:30 all'Oratorio, dal 1° ottobre 2026
items.append(item('doposcuola', 'parrocchia', '2026-10-01', '', '', '', '', '',
  'doposcuola-2026', "Locandina della Comunità Ecclesiale di Campobello di Licata: servizio doposcuola gratuito tutti i giovedì dalle 15:30 alle 17:30 all'Oratorio, con bambini che studiano e disegnano insieme attorno a un tavolo. Tutti i bambini sono i benvenuti",
  'Servizio doposcuola gratuito', 'Free after-school service',
  [('clock', 'Tutti i giovedì, dalle 15:30 alle 17:30 · dal 1° ottobre', 'Every Thursday, 3:30–5:30 pm · from 1 October'),
   ('pin', 'Oratorio Cittadino «Giovanni Paolo II»', '«Giovanni Paolo II» town Oratory')],
  "È ripartito il doposcuola della nostra comunità: un servizio <strong>gratuito</strong> di aiuto nei compiti, accompagnamento, condivisione e crescita insieme. <strong>Tutti i bambini sono i benvenuti!</strong>",
  "Our community's after-school club is back: a <strong>free</strong> service offering homework help, guidance, sharing and growing together. <strong>All children are welcome!</strong>",
  [("Il servizio è <strong>gratuito</strong> e aperto a <strong>tutti i bambini</strong>.", "The service is <strong>free of charge</strong> and open to <strong>all children</strong>."),
   ("Ogni giovedì pomeriggio, dalle <strong>15:30</strong> alle <strong>17:30</strong>, a partire dal 1° ottobre.", "Every Thursday afternoon, from <strong>3:30</strong> to <strong>5:30 pm</strong>, starting on 1 October."),
   ("Per informazioni rivolgetevi ai sacerdoti in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.", "For information ask the priests at the parish or <a href=\"contatti.html\">write to us</a>.")],
  flag_it='Gratuito', flag_en='Free',
  weekly=(4, 'Ogni giovedì', 'Every Thursday', 'ore 15:30–17:30', '3:30–5:30 pm'), wico='book'))

# 0c) Oratorio Terza Età… per tutte le età — ogni martedì (Oratorio Gesù e Maria) e ogni venerdì (Oratorio S. Giuseppe) alle 15:45
items.append(item('oratorio-terza-eta', 'parrocchia', '', '', '', '', '', '',
  'oratorio-terza-eta', "Locandina dell'Unità Pastorale Sacra Famiglia, parrocchie S. Giuseppe e Gesù e Maria: Oratorio Terza Età per tutte le età, ogni venerdì alle 15:45 nell'Oratorio S. Giuseppe e ogni martedì alle 15:45 nell'Oratorio Gesù e Maria. Momenti di stare insieme con ricamo, uncinetto, lavoro a maglia e ai ferri, tombolo e merletto ad ago",
  'Oratorio Terza Età… per tutte le età!', 'Third Age Oratory… for all ages!',
  [('clock', 'Ogni martedì e ogni venerdì, alle ore 15:45', 'Every Tuesday and every Friday at 3:45 pm'),
   ('pin', "Martedì nell'Oratorio Gesù e Maria · venerdì nell'Oratorio S. Giuseppe", 'Tuesdays at the Gesù e Maria Oratory · Fridays at the San Giuseppe Oratory')],
  "<strong>Momenti di stare insieme… ognuno con il proprio talento e arte!</strong> Le parrocchie di San Giuseppe e di Gesù e Maria aprono i loro oratori per pomeriggi di compagnia, amicizia e lavori fatti a mano: un appuntamento pensato per la terza età, ma aperto davvero a tutte le età.",
  "<strong>Time to be together… everyone with their own talent and craft!</strong> The parishes of San Giuseppe and Gesù e Maria open their oratories for afternoons of company, friendship and handicrafts: a gathering designed for older people, but truly open to all ages.",
  [("<strong>Ricamo, uncinetto, lavoro a maglia e ai ferri, tombolo, merletto ad ago</strong>: porta il tuo lavoro e la tua arte, o vieni a imparare.", "<strong>Embroidery, crochet, knitting, bobbin lace and needle lace</strong>: bring your work and your craft, or come and learn."),
   ("<strong>Ogni martedì</strong> alle <strong>15:45</strong> nell'Oratorio Gesù e Maria e <strong>ogni venerdì</strong> alle <strong>15:45</strong> nell'Oratorio S. Giuseppe.", "<strong>Every Tuesday</strong> at <strong>3:45 pm</strong> at the Gesù e Maria Oratory and <strong>every Friday</strong> at <strong>3:45 pm</strong> at the San Giuseppe Oratory."),
   ("Per informazioni rivolgetevi ai sacerdoti in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.", "For information ask the priests at the parish or <a href=\"contatti.html\">write to us</a>.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Dai il tuo contributo e soprattutto la tua presenza.»</span><span data-lang-en>“Give your contribution and, above all, your presence.”</span></p></blockquote>',
  flag_it='Aperto a tutte le età', flag_en='Open to all ages',
  weekly=((2, 5), 'Martedì e venerdì', 'Tue &amp; Fri', 'ore 15:45', '3:45 pm'), wico='yarn'))

# 1) 1–7 ottobre — Rosario per la pace con Papa Leone XIV
items.append(item('rosario-per-la-pace', 'chiesa', '2026-10-01', '2026-10-07', '1', 'ottobre', 'October', '2026',
  'rosario-papa-leone', 'Locandina: con Papa Leone XIV il 1° ottobre il Rosario per la pace',
  'Con Papa Leone XIV, il Rosario per la pace', 'With Pope Leo XIV, the Rosary for peace',
  [('clock', '1° ottobre, ore 17:00 · Grotta di Lourdes, Giardini Vaticani', '1 October, 5 pm · Lourdes Grotto, Vatican Gardens'),
   ('cal', 'Settimana di preghiera dal 1° al 7 ottobre, festa della Madonna del Rosario', 'Week of prayer from 1 to 7 October, feast of Our Lady of the Rosary')],
  "Il Papa reciterà il Rosario per la pace con centinaia di bambini in Vaticano, uniti ai bambini di tutto il mondo. È l'iniziativa «Un milione di bambini recita il Rosario», promossa da Aiuto alla Chiesa che Soffre, che quest'anno si ispira al messaggio di Fatima: «Alla fine, il mio Cuore Immacolato trionferà».",
  "The Pope will pray the Rosary for peace with hundreds of children in the Vatican, united with children all over the world. It is the “One Million Children Praying the Rosary” initiative, promoted by Aid to the Church in Need, inspired this year by the message of Fatima: “In the end, my Immaculate Heart will triumph”.",
  [("Uniamoci anche noi: in famiglia, a scuola o in parrocchia, scegliamo un giorno della settimana per pregare il Rosario con i bambini.", "Let us join in too: at home, at school or in the parish, choose a day of the week to pray the Rosary with the children."),
   ("Nata in Venezuela nel 2005, l'iniziativa si ispira alle parole attribuite a san Pio da Pietrelcina: «Quando un milione di bambini reciterà il Rosario, il mondo cambierà».", "Born in Venezuela in 2005, the initiative is inspired by words attributed to St Pio of Pietrelcina: “When a million children pray the Rosary, the world will change”."),
   ("Quest'anno aderisce per la prima volta anche il World Rosary Day.", "This year World Rosary Day joins in for the first time.")],
  credit=f'<p class="fv-credit">{I["info"]}<span><span data-lang-it>Fonte:</span><span data-lang-en>Source:</span> <a href="https://www.vaticannews.va/it/papa/news/2026-09/papa-rosario-centinaia-di-bambini-vaticano.html" target="_blank" rel="noopener">Vatican News</a> · <span data-lang-it>grafica</span><span data-lang-en>artwork</span>: Cooperatores Veritatis</span></p>'))

# 2) Domenica 4 ottobre — Inizio anno pastorale + mandato
items.append(item('anno-pastorale-2026-2027', 'parrocchia', '2026-10-04', '2026-10-04', '4', 'ottobre', 'October', '2026',
  'anno-pastorale-2026', 'Locandina: inizio del nuovo anno pastorale 2026/2027 e consegna del mandato agli operatori pastorali',
  'Inizio del nuovo anno pastorale 2026/2027', 'Opening of the 2026/2027 pastoral year',
  [('clock', 'Domenica 4 ottobre · ore 18:00 raduno davanti alla Chiesa Gesù e Maria e breve processione verso San Giuseppe', 'Sunday 4 October · 6 pm gathering in front of Gesù e Maria and short procession to San Giuseppe'),
   ('pin', 'Ore 18:30 · Santa Messa solenne nella Chiesa di San Giuseppe', '6:30 pm · Solemn Holy Mass at the Church of San Giuseppe')],
  "Con l'inizio del nuovo anno pastorale la comunità si ritrova per affidare al Signore il cammino che ci attende e invocare la Sua benedizione su tutte le persone che, con disponibilità e amore, svolgono un servizio nella vita delle nostre parrocchie.",
  "As the new pastoral year begins, the community gathers to entrust the journey ahead to the Lord and to ask His blessing on all those who, with generosity and love, serve in the life of our parishes.",
  [("Durante la celebrazione sarà conferito il <strong>Mandato Pastorale a tutti gli Operatori Pastorali</strong>: segno di comunione, corresponsabilità e disponibilità a servire la Chiesa e la comunità.", "During the celebration the <strong>Pastoral Mandate will be conferred on all pastoral workers</strong>: a sign of communion, shared responsibility and readiness to serve the Church and the community."),
   ("Siamo tutti invitati a partecipare con gioia a questo momento di preghiera e di fraternità.", "Everyone is invited to take part joyfully in this moment of prayer and fraternity.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Servite il Signore con gioia»</span><span data-lang-en>“Serve the Lord with gladness”</span> <cite>Sal 100,2</cite></p></blockquote>'))

# 3) Catechismo — iscrizioni aperte + inaugurazione 11 ottobre
items.append(item('anno-catechistico-2026-2027', 'parrocchia', '2026-10-11', '2026-10-11', '11', 'ottobre', 'October', '2026',
  'catechismo-2026', 'Locandina: iscrizioni al nuovo anno catechistico e inaugurazione domenica 11 ottobre',
  'Nuovo anno catechistico: iscrizioni aperte', 'New catechism year: enrolment open',
  [('clock', 'Domenica 11 ottobre, ore 11:00 · inaugurazione con la Santa Messa solenne', 'Sunday 11 October, 11 am · opening with a solemn Holy Mass'),
   ('pin', 'Parrocchia San Giuseppe, con la partecipazione delle famiglie', 'Parish of San Giuseppe, together with the families')],
  "Sono aperte le iscrizioni al nuovo anno catechistico. Vi aspettiamo per iniziare insieme questo nuovo cammino di fede!",
  "Enrolment for the new catechism year is open. We look forward to starting this new journey of faith together!",
  [("Età per l'iscrizione: <strong>7 anni</strong> (seconda elementare).", "Enrolment age: <strong>7 years old</strong> (second year of primary school)."),
   ("Il modulo di iscrizione e l'informativa privacy si possono <strong>scaricare qui sotto</strong> oppure ritirare in parrocchia nei giorni in cui viene celebrata la Santa Messa.", "The enrolment form and the privacy notice can be <strong>downloaded below</strong> or collected at the parish on the days Holy Mass is celebrated.")],
  extra=DL_CATECHISMO,
  flag_it='Iscrizioni aperte', flag_en='Enrolment open'))

# 3b) Corso di Cresima per gli adulti — primo incontro venerdì 16 ottobre, ore 19:00
items.append(item('cresima-adulti-2026', 'parrocchia', '2026-10-16', '2026-10-16', '16', 'ottobre', 'October', '2026',
  'cresima-adulti-2026', "Locandina della Comunità Ecclesiale di Campobello di Licata: aperte le iscrizioni al corso di Cresima per gli adulti, primo incontro venerdì 16 ottobre alle ore 19:00 nella Chiesa di San Giuseppe, con la colomba dello Spirito Santo e la croce tra le fiamme",
  'Corso di Cresima per gli adulti: iscrizioni aperte', 'Confirmation course for adults: enrolment open',
  [('clock', 'Venerdì 16 ottobre, ore 19:00 · primo incontro', 'Friday 16 October, 7 pm · first meeting'),
   ('pin', 'Chiesa di San Giuseppe', 'Church of San Giuseppe')],
  "Sono aperte le iscrizioni al corso di Cresima per gli adulti. Un'occasione per riscoprire la fede, prepararsi a ricevere il Sacramento della Cresima e vivere insieme un nuovo cammino.",
  "Enrolment is open for the Confirmation course for adults. A chance to rediscover the faith, prepare to receive the Sacrament of Confirmation and walk a new path together.",
  [("Il corso è rivolto a <strong>tutti gli adulti</strong> che desiderano ricevere il Sacramento della Confermazione.", "The course is open to <strong>all adults</strong> who wish to receive the Sacrament of Confirmation."),
   ("Per iscriversi o avere informazioni rivolgetevi ai sacerdoti in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.", "To enrol or for information ask the priests at the parish or <a href=\"contatti.html\">write to us</a>."),
   ("<strong>Passa parola!</strong> Ti aspettiamo!", "<strong>Spread the word!</strong> We look forward to seeing you!")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Riceverete la forza dallo Spirito Santo che scenderà su di voi, e di me sarete testimoni»</span><span data-lang-en>“You will receive power when the Holy Spirit comes upon you, and you will be my witnesses”</span> <cite>At 1,8</cite></p></blockquote>',
  flag_it='Iscrizioni aperte', flag_en='Enrolment open'))

# 3c) Festa di Tutti i Santi per i bambini — sabato 31 ottobre, 16:00–17:00, sagrato di San Giuseppe
items.append(item('festa-dei-santi-2026', 'parrocchia', '2026-10-31', '2026-10-31', '31', 'ottobre', 'October', '2026',
  'festa-dei-santi-2026', "Locandina: «Vogliamo fare festa? Festeggiamo i Santi.» Bambini vestiti da santi con cesti di fiori e una lanterna sotto la luna: invito ai bambini per sabato 31 ottobre dalle 16:00 alle 17:00 sul sagrato della Chiesa di San Giuseppe per festeggiare la Solennità di Tutti i Santi; i genitori sono invitati a portare qualcosa per la merenda",
  'Vogliamo fare festa? Festeggiamo i Santi!', "Shall we celebrate? Let's celebrate the Saints!",
  [('clock', 'Sabato 31 ottobre · dalle ore 16:00 alle 17:00', 'Saturday 31 October · 4 to 5 pm'),
   ('pin', 'Sagrato della Chiesa di San Giuseppe', 'In front of the Church of San Giuseppe')],
  "Bambini, vi aspettiamo sul sagrato della Chiesa di San Giuseppe per festeggiare insieme la <strong>Solennità di Tutti i Santi</strong>: un pomeriggio di festa alla vigilia di Ognissanti.",
  "Children, we look forward to seeing you in front of the Church of San Giuseppe to celebrate together the <strong>Solemnity of All Saints</strong>: an afternoon of celebration on the eve of All Saints' Day.",
  [("Appuntamento <strong>sabato 31 ottobre</strong>, dalle <strong>16:00</strong> alle <strong>17:00</strong>, sul sagrato della Chiesa di San Giuseppe.", "Meet us on <strong>Saturday 31 October</strong>, from <strong>4 pm</strong> to <strong>5 pm</strong>, in front of the Church of San Giuseppe."),
   ("<strong>I genitori sono invitati a portare qualcosa per la merenda!</strong>", "<strong>Parents are invited to bring something for an afternoon snack!</strong>"),
   ("<strong>A presto!</strong>", "<strong>See you soon!</strong>")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Siate santi, perché io sono santo»</span><span data-lang-en>“Be holy, for I am holy”</span> <cite>1 Pt 1,16</cite></p></blockquote>',
  flag_it='Per i bambini', flag_en='For children'))

# 3d) «Avvisi e celebrazioni» 31 ottobre – 2 novembre: una sola locandina, un avviso per giornata
#     (miniatura = colonna della giornata, ritagliata da build-avvisi.js; al clic si apre la locandina intera)
CEL_LINK = ('Tutti gli appuntamenti sono nella locandina «Avvisi e celebrazioni»: <strong>vi aspettiamo a braccia aperte!</strong>',
            'All the events are in the “Notices and celebrations” poster: <strong>we welcome you with open arms!</strong>')
items.append(item('sabato-31-ottobre-2026', 'parrocchia', '2026-10-31', '2026-10-31', '31', 'ottobre', 'October', '2026',
  'celebrazioni-santi-defunti-2026', "Dalla locandina «Avvisi e celebrazioni»: sabato 31 ottobre, ore 16:00 nella Parrocchia San Giuseppe festa al catechismo, festa di Tutti i Santi, con bambini vestiti da santi sotto una ghirlanda di bandierine; ore 17:30 Santa Messa nella Parrocchia Gesù e Maria",
  'Sabato 31 ottobre: festa al catechismo e Santa Messa', 'Saturday 31 October: catechism party and Holy Mass',
  [('clock', 'Sabato 31 ottobre · ore 16:00 festa al catechismo, ore 17:30 Santa Messa', 'Saturday 31 October · 4 pm catechism party, 5:30 pm Holy Mass'),
   ('pin', 'Parrocchia San Giuseppe (16:00) · Parrocchia Gesù e Maria (17:30)', 'Parish of San Giuseppe (4 pm) · Parish of Gesù e Maria (5:30 pm)')],
  "Il sabato che apre i giorni di Tutti i Santi e della Commemorazione dei defunti: nel pomeriggio la festa dei bambini del catechismo, poi la Santa Messa.",
  "The Saturday that opens the days of All Saints and of the Commemoration of the Faithful Departed: in the afternoon the catechism children's party, then Holy Mass.",
  [("Ore <strong>16:00</strong> · Parrocchia San Giuseppe: <strong>festa al catechismo, festa di Tutti i Santi</strong> (i dettagli nell'avviso <a href=\"#festa-dei-santi-2026\">«Festeggiamo i Santi»</a>).", "<strong>4 pm</strong> · Parish of San Giuseppe: <strong>catechism party, All Saints party</strong> (details in the <a href=\"#festa-dei-santi-2026\">“Let's celebrate the Saints”</a> notice)."),
   ("Ore <strong>17:30</strong> · Parrocchia Gesù e Maria: <strong>Santa Messa</strong>.", "<strong>5:30 pm</strong> · Parish of Gesù e Maria: <strong>Holy Mass</strong>."),
   CEL_LINK],
  thumb='celebrazioni-santi-defunti-2026-31ott'))

items.append(item('tutti-i-santi-2026', 'parrocchia', '2026-11-01', '2026-11-01', '1', 'novembre', 'November', '2026',
  'celebrazioni-santi-defunti-2026', "Dalla locandina «Avvisi e celebrazioni»: domenica 1° novembre, festa di Tutti i Santi, con la Madonna e il Bambino tra i santi; Sante Messe alle 9:30 a Gesù e Maria, alle 11:00 a San Giuseppe, alle 18:00 a Gesù e Maria e alle 18:30 a San Giuseppe",
  'Domenica 1° novembre: festa di Tutti i Santi', "Sunday 1 November: All Saints' Day",
  [('clock', 'Domenica 1° novembre · Sante Messe alle 9:30, 11:00, 18:00 e 18:30', 'Sunday 1 November · Holy Masses at 9:30 am, 11 am, 6 pm and 6:30 pm'),
   ('pin', 'Chiesa di Gesù e Maria (9:30 e 18:00) · Chiesa di San Giuseppe (11:00 e 18:30)', 'Church of Gesù e Maria (9:30 am and 6 pm) · Church of San Giuseppe (11 am and 6:30 pm)')],
  "Nella festa di Tutti i Santi la Chiesa celebra insieme tutti coloro che già godono della gioia di Dio: la comunità si ritrova attorno all'altare nelle due chiese.",
  "On All Saints' Day the Church celebrates together all those who already share in the joy of God: the community gathers around the altar in both churches.",
  [("Ore <strong>9:30</strong> · Santa Messa a <strong>Gesù e Maria</strong>.", "<strong>9:30 am</strong> · Holy Mass at <strong>Gesù e Maria</strong>."),
   ("Ore <strong>11:00</strong> · Santa Messa a <strong>San Giuseppe</strong>.", "<strong>11 am</strong> · Holy Mass at <strong>San Giuseppe</strong>."),
   ("Ore <strong>18:00</strong> · Santa Messa a <strong>Gesù e Maria</strong>.", "<strong>6 pm</strong> · Holy Mass at <strong>Gesù e Maria</strong>."),
   ("Ore <strong>18:30</strong> · Santa Messa a <strong>San Giuseppe</strong>.", "<strong>6:30 pm</strong> · Holy Mass at <strong>San Giuseppe</strong>."),
   CEL_LINK],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Rallegratevi ed esultate, perché grande è la vostra ricompensa nei cieli»</span><span data-lang-en>“Rejoice and be glad, for your reward is great in heaven”</span> <cite>Mt 5,12</cite></p></blockquote>',
  thumb='celebrazioni-santi-defunti-2026-1nov'))

items.append(item('commemorazione-defunti-2026', 'parrocchia', '2026-11-02', '2026-11-02', '2', 'novembre', 'November', '2026',
  'celebrazioni-santi-defunti-2026', "Dalla locandina «Avvisi e celebrazioni»: lunedì 2 novembre, Commemorazione dei fedeli defunti, con un cimitero illuminato dai lumini; ore 11:00 Santa Messa al cimitero, ore 17:30 Santa Messa per tutti gli iscritti al Suffragio perpetuo",
  'Lunedì 2 novembre: Commemorazione dei fedeli defunti', 'Monday 2 November: Commemoration of the Faithful Departed',
  [('clock', 'Lunedì 2 novembre · ore 11:00 Santa Messa al cimitero', 'Monday 2 November · 11 am Holy Mass at the cemetery'),
   ('clock', 'Ore 17:30 · Santa Messa per tutti gli iscritti al Suffragio perpetuo', '5:30 pm · Holy Mass for all those enrolled in the Perpetual Suffrage')],
  "Nel giorno in cui la Chiesa ricorda tutti i fedeli defunti, ci uniamo nella preghiera per i nostri cari, affidandoli alla misericordia del Signore.",
  "On the day the Church remembers all the faithful departed, we join in prayer for our loved ones, entrusting them to the mercy of the Lord.",
  [("Ore <strong>11:00</strong> · <strong>Santa Messa al cimitero</strong>.", "<strong>11 am</strong> · <strong>Holy Mass at the cemetery</strong>."),
   ("Ore <strong>17:30</strong> · <strong>Santa Messa per tutti gli iscritti al Suffragio perpetuo</strong>.", "<strong>5:30 pm</strong> · <strong>Holy Mass for all those enrolled in the Perpetual Suffrage</strong>."),
   CEL_LINK],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Io sono la risurrezione e la vita; chi crede in me, anche se muore, vivrà»</span><span data-lang-en>“I am the resurrection and the life. Whoever believes in me, though he die, yet shall he live”</span> <cite>Gv 11,25</cite></p></blockquote>',
  thumb='celebrazioni-santi-defunti-2026-2nov'))

# 4) Bonus sociale bollette 2026 — luce, gas, acqua, rifiuti (infografica UILM Novara)
items.append(item('bonus-sociale-bollette-2026', 'vita', '2026-01-01', '2026-12-31', '', '', '', '',
  'bonus-sociale-bollette-2026', 'Infografica: Bonus sociale bollette 2026, sconti su luce, gas, acqua e rifiuti per le famiglie con ISEE basso',
  'Bonus sociale bollette 2026: sconti su luce, gas, acqua e rifiuti', '2026 utility bill social bonus: discounts on electricity, gas, water and waste',
  [('info', "Valido per tutto il 2026 · riconosciuto in automatico con l'ISEE", "Valid throughout 2026 · granted automatically with the ISEE")],
  "Le famiglie con un <strong>ISEE basso</strong> hanno diritto a uno sconto sulle utenze domestiche. <strong>Non serve una domanda separata</strong>: basta presentare la DSU (Dichiarazione Sostitutiva Unica) all'INPS per ottenere l'ISEE 2026 e, se si rientra nelle soglie, i bonus luce, gas e acqua arrivano direttamente in bolletta.",
  "Families with a <strong>low ISEE</strong> (Italy's household means-test indicator) are entitled to a discount on household utilities. <strong>No separate application is needed</strong>: just submit the DSU (single self-declaration) to INPS to obtain the 2026 ISEE and, if you are within the thresholds, the electricity, gas and water bonuses are applied directly to your bills.",
  [("<strong>ISEE fino a 9.796&nbsp;€</strong> per la maggior parte delle famiglie; <strong>fino a 20.000&nbsp;€</strong> per i nuclei con almeno 4 figli a carico.", "<strong>ISEE up to €9,796</strong> for most families; <strong>up to €20,000</strong> for households with at least 4 dependent children."),
   ("<strong>Luce e gas</strong>: sconto sulla fornitura (per il gas varia in base al numero dei componenti, alla zona climatica e all'uso).", "<strong>Electricity and gas</strong>: a discount on the supply (for gas it depends on household size, climate zone and use)."),
   ("<strong>Acqua</strong>: agevolazione sui consumi idrici essenziali.", "<strong>Water</strong>: a reduction on essential water consumption."),
   ("<strong>Rifiuti</strong>: riduzione del <strong>25% della TARI</strong>, di norma riconosciuta l'anno successivo a quello dell'ISEE valido.", "<strong>Waste</strong>: a <strong>25% reduction of the TARI</strong> (waste tax), normally granted the year after the valid ISEE."),
   ("<strong>Contributo straordinario 2026 di 115&nbsp;€</strong> sulla bolletta elettrica per chi era titolare del bonus sociale elettrico al 21 febbraio 2026, senza domanda.", "<strong>Extraordinary 2026 contribution of €115</strong> on the electricity bill for those who held the electricity social bonus on 21 February 2026, with no application."),
   ("Il contratto della fornitura deve essere intestato a un componente del nucleo ISEE.", "The utility contract must be in the name of a member of the ISEE household.")],
  extra=r'''<p class="fv-help"><span data-lang-it>La DSU si può presentare gratuitamente presso un CAF (Centro di Assistenza Fiscale) o sul sito dell'INPS. Per la riduzione della TARI rivolgiti all'Ufficio Tributi del Comune. Se hai bisogno di una mano, parlane con i sacerdoti o con la Caritas parrocchiale, e condividi l'informazione con chi potrebbe averne bisogno.</span><span data-lang-en>The DSU can be submitted free of charge at a CAF (tax assistance centre) or on the INPS website. For the TARI reduction contact the Municipality's tax office. If you need help, speak to the priests or the parish Caritas — and share this with anyone who might need it.</span></p>''',
  credit=f'<p class="fv-credit">{I["info"]}<span><span data-lang-it>Grafica</span><span data-lang-en>Artwork</span>: UILM Novara · <span data-lang-it>verifica sempre le condizioni applicabili al tuo caso.</span><span data-lang-en>always check the conditions that apply to you.</span></span></p>',
  flag_it='Senza domanda', flag_en='No application', wico='bolt',
  badge=(None, 'Tutto il', 'All of', '2026', '2026')))

# 5) Carta Dedicata a te 2026–2027
items.append(item('carta-dedicata-a-te', 'vita', '2026-11-04', '2027-04-30', '4', 'novembre', 'November', '2026',
  'carta-dedicata-a-te-2026', 'Infografica: Carta Dedicata a te 2026–2027, 500 euro per ciascun anno e date importanti',
  'Carta «Dedicata a te» 2026–2027', '“Dedicata a te” card 2026–2027',
  [('cal', 'Dal 4 novembre 2026 la prima ricarica · da aprile 2027 la seconda', 'First top-up from 4 November 2026 · second from April 2027')],
  "Un contributo di <strong>500 euro per ciascun anno</strong> destinato all'acquisto di beni alimentari di prima necessità. <strong>Non è necessario presentare domanda</strong>: i beneficiari sono individuati da INPS e Comuni e la carta si ritira agli uffici postali.",
  "A contribution of <strong>€500 per year</strong> for buying essential food. <strong>No application is needed</strong>: beneficiaries are identified by INPS and the municipalities and the card is collected at the post office.",
  [("<strong>4 novembre 2026</strong>: prima ricarica 2026.", "<strong>4 November 2026</strong>: first 2026 top-up."),
   ("<strong>Entro il 16 dicembre 2026</strong> va fatto il primo pagamento con la ricarica, altrimenti il contributo si perde.", "<strong>By 16 December 2026</strong> the first payment must be made with the top-up, otherwise the contribution is lost."),
   ("<strong>Da aprile 2027</strong>: seconda ricarica.", "<strong>From April 2027</strong>: second top-up."),
   ("Le carte emesse negli anni precedenti restano valide per i beneficiari confermati nelle nuove liste.", "Cards issued in previous years remain valid for beneficiaries confirmed in the new lists.")],
  extra='<p class="fv-help"><span data-lang-it>Per sapere se rientri tra i beneficiari rivolgiti ai Servizi sociali del Comune. Se hai bisogno di una mano, parlane con i sacerdoti o con la Caritas parrocchiale: condividi l\'informazione con chi potrebbe averne bisogno.</span><span data-lang-en>To find out whether you are a beneficiary, contact the Municipality\'s social services. If you need help, speak to the priests or the parish Caritas — and share this with anyone who might need it.</span></p>',
  credit=f'<p class="fv-credit">{I["info"]}<span><span data-lang-it>Grafica</span><span data-lang-en>Artwork</span>: Giovanna Cutri</span></p>'))

# 5b) Lunedì 16 novembre — Presentazione dei libri (don Angelo Chillura; Luigi D'Angelo sul Beato Rosario Livatino)
items.append(item('presentazione-libri-2026', 'parrocchia', '2026-11-16', '2026-11-16', '16', 'novembre', 'November', '2026',
  'presentazione-libri-2026', "Locandina della Comunità Ecclesiale di Campobello di Licata: presentazione dei testi dedicati al Beato Rosario Livatino, con le copertine dei libri «Il profumo dell'onestà» a cura di Angelo Chillura e «Rosario Livatino tra magistratura e fede operosa» di Luigi D'Angelo e la facciata della Chiesa di San Giuseppe; lunedì 16 novembre 2026, ore 17:30 Santa Messa e ore 18:30 conferenza di presentazione, relatori don Angelo Chillura e don Giuseppe Livatino",
  'Presentazione dei testi dedicati al Beato Rosario Livatino', 'Presentation of the books dedicated to Blessed Rosario Livatino',
  [('clock', 'Lunedì 16 novembre · ore 17:30 Santa Messa, ore 18:30 conferenza', 'Monday 16 November · 5:30 pm Holy Mass, 6:30 pm talk'),
   ('pin', 'Chiesa di San Giuseppe, Campobello di Licata', 'Church of San Giuseppe, Campobello di Licata')],
  "La Comunità Ecclesiale di Campobello di Licata presenta due libri dedicati al <strong>Beato Rosario Livatino</strong>, il giudice martire: <em>un uomo che ha testimoniato con la vita la fede e l'onestà</em>. Dopo la Santa Messa, la conferenza con i relatori. <strong>La cittadinanza è invitata a partecipare.</strong>",
  "The Church community of Campobello di Licata presents two books dedicated to <strong>Blessed Rosario Livatino</strong>, the martyred judge: <em>a man who bore witness with his life to faith and honesty</em>. After Holy Mass, a talk with the speakers. <strong>All citizens are warmly invited.</strong>",
  [("<strong>«Il profumo dell'onestà»</strong> — <em>Il beato Rosario Angelo Livatino: un uomo cristianamente realizzato</em>. Atti del Convegno di Agrigento del 27 novembre 2025, a cura di <strong>don Angelo Chillura</strong> (Biblioteca Lucchesiana, 2026).", "<strong>«Il profumo dell'onestà»</strong> (The scent of honesty) — <em>Blessed Rosario Angelo Livatino: a man fulfilled as a Christian</em>. Proceedings of the Agrigento conference of 27 November 2025, edited by <strong>Fr Angelo Chillura</strong> (Biblioteca Lucchesiana, 2026)."),
   ("<strong>«Rosario Livatino tra magistratura e fede operosa»</strong> di <strong>Luigi D'Angelo</strong> (Biblioteca Lucchesiana, 2026).", "<strong>«Rosario Livatino tra magistratura e fede operosa»</strong> (Rosario Livatino: between the judiciary and active faith) by <strong>Luigi D'Angelo</strong> (Biblioteca Lucchesiana, 2026)."),
   ("Relatori: <strong>don Angelo Chillura</strong> e <strong>don Giuseppe Livatino</strong>.", "Speakers: <strong>Fr Angelo Chillura</strong> and <strong>Fr Giuseppe Livatino</strong>."),
   ("Ore <strong>17:30</strong> Santa Messa · ore <strong>18:30</strong> conferenza, nella Chiesa di San Giuseppe.", "<strong>5:30 pm</strong> Holy Mass · <strong>6:30 pm</strong> talk, in the Church of San Giuseppe.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Quando moriremo, nessuno ci verrà a chiedere quanto siamo stati credenti, ma credibili»</span><span data-lang-en>“When we die, no one will ask us how much we believed, but how believable we were”</span> <cite>Beato Rosario Livatino</cite></p></blockquote>'
        '<p class="fv-help"><span data-lang-it>L\'incontro si è svolto lunedì 16 novembre: <a href="vita-parrocchiale.html#incontro-beato-livatino">guarda le foto della serata</a>.</span><span data-lang-en>The evening took place on Monday 16 November: <a href="vita-parrocchiale.html#incontro-beato-livatino">see the photos</a>.</span></p>',
  flag_it='Aperto a tutti', flag_en='Open to all'))

# 5d) Mercoledì 25 novembre — Giornata internazionale contro la violenza sulle donne: Adorazione, Messa per le vittime, marcia silenziosa
#     Foto dell'altare con il programma (images/avvisi/violenza-donne-2026.jpg) + immagine-slogan (violenza-donne-2026-slogan.jpg)
SLOGAN_VD = ("Solo un piccolo uomo usa violenza sulle donne per sentirsi grande", "Only a small man uses violence against women to feel big")
items.append(item('giornata-contro-violenza-donne-2026', 'parrocchia', '2026-11-25', '2026-11-25', '25', 'novembre', 'November', '2026',
  'violenza-donne-2026', "L'altare allestito per il 25 novembre 2026: un telo con le foto delle donne vittime di femminicidio, un drappo rosso con fiori e scarpe rosse e la statua del Cristo Risorto; in sovrimpressione il programma: ore 16:30 Adorazione, ore 17:30 Messa di preghiera per le vittime e dopo marcia silenziosa verso Piazza Marconi",
  'Giornata contro la violenza sulle donne: preghiera per le vittime', 'Day against violence towards women: prayer for the victims',
  [('clock', 'Mercoledì 25 novembre · ore 16:30 Adorazione, ore 17:30 Santa Messa', 'Wednesday 25 November · 4:30 pm Adoration, 5:30 pm Holy Mass'),
   ('pin', 'A seguire marcia silenziosa verso Piazza Marconi', 'Followed by a silent march to Piazza Marconi')],
  "Nella <strong>Giornata internazionale per l'eliminazione della violenza contro le donne</strong> la nostra comunità si è raccolta in preghiera per le vittime di femminicidio. Davanti all'altare, su un drappo rosso, i volti di tante donne uccise: <em>non numeri, ma nomi e storie</em> da affidare al Signore.",
  "On the <strong>International Day for the Elimination of Violence against Women</strong> our community gathered in prayer for the victims of femicide. Before the altar, on a red drape, the faces of so many women who were killed: <em>not numbers, but names and stories</em> to entrust to the Lord.",
  [("Ore <strong>16:30</strong> Adorazione eucaristica.", "<strong>4:30 pm</strong> Eucharistic Adoration."),
   ("Ore <strong>17:30</strong> Santa Messa di preghiera per le vittime.", "<strong>5:30 pm</strong> Holy Mass of prayer for the victims."),
   ("Dopo la Messa, <strong>marcia silenziosa verso Piazza Marconi</strong>: chi voleva portava un fiore o un cero.", "After Mass, a <strong>silent march to Piazza Marconi</strong>: anyone who wished brought a flower or a candle.")],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«{SLOGAN_VD[0]}»</span><span data-lang-en>“{SLOGAN_VD[1]}”</span></p></blockquote>'
        f'''
            <button class="fv-poster" type="button" style="max-width:320px;aspect-ratio:426/268;margin-top:1rem" data-poster="assets/img/avvisi/violenza-donne-2026-slogan.jpg" data-caption-it="{SLOGAN_VD[0]}" data-caption-en="{SLOGAN_VD[1]}" aria-label="Apri l'immagine: {SLOGAN_VD[0]}">
              <img src="assets/img/avvisi/violenza-donne-2026-slogan-t.jpg" alt="Immagine per la Giornata contro la violenza sulle donne: una mano tiene la parola UOMO in rosso nella scritta «Solo un piccolo uomo usa violenza sulle donne per sentirsi grande»" loading="lazy" width="426" height="268">
              <span class="fv-zoom">{I["zoom"]}<span data-lang-it>Immagine</span><span data-lang-en>Image</span></span>
            </button>'''
        '\n            <p class="fv-help"><span data-lang-it>Il momento di preghiera si è svolto mercoledì 25 novembre 2026.</span><span data-lang-en>The prayer gathering took place on Wednesday 25 November 2026.</span></p>',
  flag_it='Giornata internazionale', flag_en='International Day'))

# 5e) Venerdì 18 dicembre — Incontro per famiglie «Famiglia e Intelligenza Artificiale», Chiesa di San Giuseppe, ore 18:30
items.append(item('famiglia-e-intelligenza-artificiale', 'parrocchia', '2026-12-18', '2026-12-18', '18', 'dicembre', 'December', '2026',
  'famiglia-intelligenza-artificiale-2026', "Locandina dell'Unità Pastorale Sacra Famiglia di Campobello di Licata: incontro per famiglie «Famiglia e Intelligenza Artificiale. Educare, proteggere, crescere insieme in un mondo che cambia», con una famiglia davanti a uno schermo e un piccolo robot; venerdì 18 dicembre 2026 alle 18:30 nella Chiesa di San Giuseppe, relatore il Prof. Francesco Pira dell'Università di Messina, ingresso libero",
  'Famiglia e Intelligenza Artificiale: incontro per famiglie', 'Family and Artificial Intelligence: a meeting for families',
  [('clock', 'Venerdì 18 dicembre · ore 18:30', 'Friday 18 December · 6:30 pm'),
   ('pin', 'Chiesa di San Giuseppe, Campobello di Licata', 'Church of San Giuseppe, Campobello di Licata')],
  "Un incontro pensato per le famiglie: <strong>educare, proteggere, crescere insieme in un mondo che cambia</strong>. Genitori e figli di fronte all'intelligenza artificiale, con l'aiuto di un esperto. <strong>Ingresso libero.</strong>",
  "A meeting designed for families: <strong>educating, protecting and growing together in a changing world</strong>. Parents and children facing artificial intelligence, with the help of an expert. <strong>Free entry.</strong>",
  [("Relatore: <strong>Prof. Francesco Pira</strong>, Associato di Sociologia, Università di Messina.", "Speaker: <strong>Prof. Francesco Pira</strong>, Associate Professor of Sociology, University of Messina."),
   ("Parroco: <strong>P. Marco Damanti</strong>.", "Parish priest: <strong>Fr. Marco Damanti</strong>."),
   ("Venerdì <strong>18 dicembre 2026</strong>, ore <strong>18:30</strong>, nella Chiesa di San Giuseppe.", "Friday <strong>18 December 2026</strong>, <strong>6:30 pm</strong>, in the Church of San Giuseppe."),
   ("<strong>Ingresso libero</strong>: l'incontro è aperto a tutte le famiglie.", "<strong>Free entry</strong>: the meeting is open to all families.")],
  flag_it='Ingresso libero', flag_en='Free entry'))

# 5c) Raccolta fondi per la statua del Cristo Risorto (Gesù e Maria) — in corso, senza data:
#     richiamo della card #raccolte della home, con la locandina completa del parroco (30/10/2026)
IBAN_GM = '''<div class="iban-box">
              <span class="iban-val" data-iban><span class="ib-lbl">IBAN</span><span class="ib-part">IT48 U050 3482 8700</span> <span class="ib-part">0000 0002 596</span></span>
              <button type="button" data-copy-iban><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg><span data-lang-it>Copia</span><span data-lang-en>Copy</span></button>
            </div>'''
items.append(item('raccolta-cristo-risorto', 'parrocchia', '', '', '', '', '', '',
  'raccolta-cristo-risorto', "Locandina dell'Unità Pastorale Sacra Famiglia: raccolta fondi per la statua del Cristo Risorto della Gesù e Maria, con la statua del Risorto che regge lo stendardo con la croce; contributo in parrocchia a P. Marco o P. Augustino oppure con bonifico alla Parrocchia Gesù e Maria, causale «Statua del Cristo Risorto»",
  'Raccolta fondi per la statua del Cristo Risorto della Gesù e Maria', 'Fundraising for the statue of the Risen Christ of Gesù e Maria',
  [('heart', 'Raccolta in corso · in parrocchia o con bonifico', 'Ongoing appeal · at the parish or by bank transfer')],
  "<strong>Insieme possiamo fare tanto…</strong> conservare e tutelare le opere artistiche e di Fede della nostra comunità.",
  "<strong>Together we can do so much…</strong> preserving and protecting the works of art and faith of our community.",
  [("Se vuoi dare un tuo contributo puoi lasciarlo <strong>direttamente in parrocchia</strong> (P. Marco o P. Augustino).", "If you would like to contribute, you can hand your gift <strong>directly at the parish</strong> (Fr. Marco or Fr. Augustino)."),
   ("Oppure tramite <strong>bonifico</strong> intestato alla Parrocchia Gesù e Maria, Campobello di Licata · Banco BPM S.p.A., Campobello di Licata.", "Or by <strong>bank transfer</strong> to the Parrocchia Gesù e Maria, Campobello di Licata · Banco BPM S.p.A., Campobello di Licata."),
   ("Causale: <strong>«Statua del Cristo Risorto»</strong>.", "Payment reference: <strong>«Statua del Cristo Risorto»</strong>.")],
  extra=IBAN_GM + '\n            <p class="fv-help"><span data-lang-it>Trovi la raccolta anche nella <a href="index.html#raccolte">pagina principale</a>; per le offerte libere alle parrocchie vedi <a href="donazioni.html">Donazioni</a>.</span><span data-lang-en>You can also find this appeal on the <a href="index.html#raccolte">home page</a>; for free-will offerings to the parishes see <a href="donazioni.html">Donations</a>.</span></p>',
  wico='heart',
  badge=(None, 'Raccolta', 'Appeal', 'in corso', 'ongoing')))

# 6) CUP pieno — sempre valido
extra_cup = '''<div class="fv-classes" role="list">
              <div role="listitem"><b class="u">U</b><span><span data-lang-it>entro 72 ore</span><span data-lang-en>within 72 hours</span></span></div>
              <div role="listitem"><b class="b">B</b><span><span data-lang-it>entro 10 giorni</span><span data-lang-en>within 10 days</span></span></div>
              <div role="listitem"><b class="d">D</b><span><span data-lang-it>visita 30 gg · esame 60 gg</span><span data-lang-en>visit 30 days · test 60 days</span></span></div>
              <div role="listitem"><b class="p">P</b><span><span data-lang-it>entro 120 giorni</span><span data-lang-en>within 120 days</span></span></div>
            </div>
            <div class="fv-say"><span class="fv-say-lbl"><span data-lang-it>Al CUP chiedi:</span><span data-lang-en>At the CUP ask:</span></span>
              <p data-lang-it>«Mi potete attestare che non c'è disponibilità nei tempi di garanzia per la mia classe di priorità? Chiedo la prestazione in regime di intramoenia a carico del SSN, ai sensi dell'art. 3, comma 13, del D.Lgs. 124/1998.»</p>
              <p data-lang-en>“Can you certify that there is no availability within the guaranteed time for my priority class? I request the service privately within the hospital (intramoenia) at the expense of the National Health Service, under art. 3(13) of Legislative Decree 124/1998.”</p>
            </div>'''
items.append(item('cup-tempi-di-attesa', 'vita', '', '', '', '', '', '',
  'cup-tempi-attesa', 'Infografica: CUP pieno? Le classi di priorità della ricetta e il diritto alla visita in intramoenia',
  'CUP pieno? Un diritto che pochi conoscono', 'CUP fully booked? A right few people know',
  [('info', "Vale per tutte le prenotazioni con impegnativa del medico", "Applies to every booking with a doctor's referral")],
  "Sulla ricetta il medico indica una <strong>lettera di priorità</strong>: è il tempo massimo entro cui l'Azienda Sanitaria deve garantire la visita o l'esame. Se il CUP non ha posto entro quel tempo, non devi rinunciare né pagare a privato.",
  "On the referral the doctor marks a <strong>priority letter</strong>: it is the maximum time within which the health authority must provide the visit or test. If the CUP has no slot within that time, you do not have to give up or pay privately.",
  [("Hai diritto alla prestazione <strong>in intramoenia</strong> (libera professione in ospedale) pagando <strong>solo il ticket</strong>, non la differenza.", "You are entitled to the service <strong>intramoenia</strong> (private practice within the hospital) paying <strong>only the ticket</strong>, not the difference."),
   ("Se il CUP non risponde, devono indirizzarti all'Ufficio Liste d'Attesa o all'URP della tua ASP.", "If the CUP cannot help, they must refer you to the waiting-list office or the public relations office (URP) of your local health authority (ASP)."),
   ("Non accettare un rinvio di mesi come se fosse normale: fatti mettere per iscritto il superamento dei tempi.", "Do not accept a delay of months as normal: ask for the overrun to be put in writing.")],
  extra=extra_cup,
  credit=f'<p class="fv-credit">{I["info"]}<span><span data-lang-it>Grafica</span><span data-lang-en>Artwork</span>: Giovanna Cutri · <span data-lang-it>le modalità possono variare da Regione a Regione: in caso di dubbi rivolgiti all\'URP dell\'ASP di Agrigento.</span><span data-lang-en>procedures may vary by Region: if in doubt, contact the URP of ASP Agrigento.</span></span></p>',
  evergreen=True))

# ★ VIAGGI E PELLEGRINAGGI «…manchi solo tu» (sezione propria sopra la bacheca, richiesta di P. Marco del 3/12/2026).
#   Stesse card degli avvisi (stato automatico, locandina, Condividi → avviso/<id>.html), categoria 'viaggi'.
#   Per un nuovo viaggio: aggiungerlo a `trips` e alla sezione #viaggi-e-pellegrinaggi della home.
trips = []
INFO_MARCO = ("Per informazioni e prenotazioni rivolgetevi a <strong>P. Marco</strong> in parrocchia oppure <a href=\"contatti.html\">scriveteci</a>.",
              "For information and bookings ask <strong>Fr. Marco</strong> at the parish or <a href=\"contatti.html\">write to us</a>.")

# 1) Domenica 3 gennaio 2027 — Ss. Crocifisso di San Giovanni Gemini + pranzo + Presepe Vivente di Cammarata (€ 50)
trips.append(item('pellegrinaggio-crocifisso-cammarata-2027', 'viaggi', '2027-01-03', '2027-01-03', '3', 'gennaio', 'January', '2027',
  'pellegrinaggio-crocifisso-cammarata-2027', "Locandina dell'Unità Pastorale Sacra Famiglia di Campobello di Licata: domenica 3 gennaio 2027 pellegrinaggio al Santissimo Crocifisso di San Giovanni Gemini e Santa Messa, pranzo in ristorante e visita del Presepe Vivente di Cammarata, con le foto del Crocifisso, della corona di spine d'argento, del pullman e del presepe illuminato; 50 euro a persona, comprensivi di pullman, ristorante e ingresso al presepe",
  'Pellegrinaggio al Ss. Crocifisso di San Giovanni Gemini e Presepe Vivente di Cammarata', 'Pilgrimage to the Holy Crucifix of San Giovanni Gemini and the Living Nativity of Cammarata',
  [('cal', 'Domenica 3 gennaio 2027 · in pullman da Campobello di Licata', 'Sunday 3 January 2027 · by coach from Campobello di Licata'),
   ('pin', 'San Giovanni Gemini e Cammarata (AG)', 'San Giovanni Gemini and Cammarata (Agrigento)')],
  "Una giornata insieme per iniziare il nuovo anno: il <strong>pellegrinaggio al Santissimo Crocifisso di San Giovanni Gemini</strong> con la Santa Messa, il pranzo in ristorante e, nel pomeriggio, la visita del <strong>Presepe Vivente di Cammarata</strong>.",
  "A day together to begin the new year: the <strong>pilgrimage to the Holy Crucifix of San Giovanni Gemini</strong> with Holy Mass, lunch at a restaurant and, in the afternoon, a visit to the <strong>Living Nativity of Cammarata</strong>.",
  [("<strong>Pellegrinaggio al Ss. Crocifisso</strong> di San Giovanni Gemini e <strong>Santa Messa</strong>.", "<strong>Pilgrimage to the Holy Crucifix</strong> of San Giovanni Gemini and <strong>Holy Mass</strong>."),
   ("<strong>Pranzo in ristorante</strong>.", "<strong>Lunch at a restaurant</strong>."),
   ("Visita del <strong>Presepe Vivente di Cammarata</strong>.", "Visit to the <strong>Living Nativity of Cammarata</strong>."),
   ("<strong>50,00 € a persona</strong>: la quota comprende pullman, ristorante e ingresso al presepe.", "<strong>€50.00 per person</strong>: the price includes coach, restaurant and entry to the nativity."),
   INFO_MARCO],
  extra=f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Andiamo fino a Betlemme, vediamo questo avvenimento che il Signore ci ha fatto conoscere»</span><span data-lang-en>“Let us go to Bethlehem and see this thing that has happened, which the Lord has made known to us”</span> <cite>Lc 2,15</cite></p></blockquote>',
  flag_it='50 € a persona', flag_en='€50 per person'))

# 2) Fatima e Santiago de Compostela, 13–20 luglio 2027 (programma di Ecumenia · Oby Whan T.O.; prenotazioni da P. Marco)
FATIMA_DAYS = [
  ('1° giorno · martedì 13 luglio', 'Day 1 · Tuesday 13 July', 'Catania – Porto', 'Catania – Porto',
   "Ritrovo dei partecipanti all'aeroporto di Catania, disbrigo delle formalità d'imbarco e partenza per Porto. Arrivo, incontro con la guida e trasferimento in hotel. Sistemazione nelle camere riservate, cena e pernottamento.",
   "Meeting at Catania airport, check-in and departure for Porto. On arrival, meeting with the guide and transfer to the hotel. Room allocation, dinner and overnight stay."),
  ('2° giorno · mercoledì 14 luglio', 'Day 2 · Wednesday 14 July', 'Porto – Fatima', 'Porto – Fatima',
   "Prima colazione in hotel e visita guidata della città di Porto. Pranzo in ristorante. Nel pomeriggio partenza per Fatima. Arrivo e sistemazione nelle camere riservate dell'hotel. Cena e pernottamento.",
   "Breakfast at the hotel and guided tour of Porto. Lunch at a restaurant. In the afternoon departure for Fatima. Arrival and room allocation at the hotel. Dinner and overnight stay."),
  ('3° giorno · giovedì 15 luglio', 'Day 3 · Thursday 15 July', 'Fatima', 'Fatima',
   "Pensione completa in hotel. Dopo la Santa Messa, partenza per la Via Crucis a Los Valinhos (luogo delle Apparizioni dell'Angelo e della Vergine) e visita di Aljustrel, villaggio natale di Lucia, Francesco e Giacinta.",
   "Full board at the hotel. After Holy Mass, departure for the Way of the Cross at Los Valinhos (place of the apparitions of the Angel and of Our Lady) and visit to Aljustrel, the home village of Lucia, Francisco and Jacinta."),
  ('4° giorno · venerdì 16 luglio', 'Day 4 · Friday 16 July', 'Fatima – Lisbona', 'Fatima – Lisbon',
   "Prima colazione e partenza per Lisbona. Intera giornata dedicata alla visita della città: Piazza dos Restauradores, Piazza Don Pedro IV, quartiere d'Alfama con la chiesa di Sant'Antonio e la Cattedrale, Piazza del Commercio e Rossio. Pranzo. Nel pomeriggio il quartiere di Belém: esterno del Monastero dos Jerónimos, la Torre di Belém, simbolo della città, e il Monumento alle Scoperte. Rientro in serata a Fatima per la cena e il pernottamento.",
   "Breakfast and departure for Lisbon. A full day visiting the city: Restauradores Square, Dom Pedro IV Square, the Alfama district with the church of St Anthony and the Cathedral, Commerce Square and Rossio. Lunch. In the afternoon the Belém district: the outside of the Jerónimos Monastery, the Belém Tower, symbol of the city, and the Monument to the Discoveries. Return to Fatima in the evening for dinner and overnight stay."),
  ('5° giorno · sabato 17 luglio', 'Day 5 · Saturday 17 July', 'Fatima – Nazaré – Fatima', 'Fatima – Nazaré – Fatima',
   "Pensione completa in hotel. Dopo la Santa Messa, possibilità di visitare il museo del Santuario. Nel pomeriggio partenza per Nazaré e visita guidata della caratteristica spiaggia, con sosta al Santuario della Madonna di Nazaré.",
   "Full board at the hotel. After Holy Mass, an opportunity to visit the Sanctuary museum. In the afternoon departure for Nazaré and guided visit of its typical beach, with a stop at the Sanctuary of Our Lady of Nazaré."),
  ('6° giorno · domenica 18 luglio', 'Day 6 · Sunday 18 July', 'Fatima – Coimbra – Santiago de Compostela', 'Fatima – Coimbra – Santiago de Compostela',
   "Prima colazione e partenza per Coimbra: visita della famosa città universitaria e del Convento del Carmelo dove visse e morì Suor Lucia. Pranzo. Proseguimento per Santiago, sistemazione in hotel, cena e pernottamento.",
   "Breakfast and departure for Coimbra: visit of the famous university town and of the Carmelite Convent where Sister Lucia lived and died. Lunch. Continuation to Santiago, hotel check-in, dinner and overnight stay."),
  ('7° giorno · lunedì 19 luglio', 'Day 7 · Monday 19 July', 'Santiago de Compostela', 'Santiago de Compostela',
   "Prima colazione. Mattinata dedicata alla visita guidata del centro storico, con la possibilità di partecipare alla <strong>Messa del Pellegrino</strong> nella Cattedrale dove si trova la Tomba dell'Apostolo Giacomo il Maggiore. Pranzo. Nel pomeriggio visita al Monte do Gozo (ultimo tratto del Cammino a piedi fino a Santiago, 6 km) e tempo libero. Cena e pernottamento.",
   "Breakfast. Morning guided tour of the historic centre, with the opportunity to attend the <strong>Pilgrim's Mass</strong> in the Cathedral that holds the Tomb of the Apostle James the Greater. Lunch. In the afternoon visit to Monte do Gozo (the last stretch of the Way on foot to Santiago, 6 km) and free time. Dinner and overnight stay."),
  ('8° giorno · martedì 20 luglio', 'Day 8 · Tuesday 20 July', 'Santiago – Braga – Porto – Catania', 'Santiago – Braga – Porto – Catania',
   "Prima colazione e partenza per Braga: visita al Santuario del Bom Jesus. Pranzo in ristorante. Nel pomeriggio trasferimento all'aeroporto di Porto e partenza per Catania. Arrivo e fine dei servizi.",
   "Breakfast and departure for Braga: visit to the Sanctuary of Bom Jesus. Lunch at a restaurant. In the afternoon transfer to Porto airport and departure for Catania. Arrival and end of services."),
]
def fatima_program():
    days = ''.join(f'<li class="imm-day{" is-feast" if i == 6 else ""}"><div class="imm-day-h"><b><span data-lang-it>{d_it}</span><span data-lang-en>{d_en}</span></b>'
                   f'<em><span data-lang-it>{r_it}</span><span data-lang-en>{r_en}</span></em></div>'
                   f'<p class="imm-note"><span data-lang-it>{t_it}</span><span data-lang-en>{t_en}</span></p></li>'
                   for i, (d_it, d_en, r_it, r_en, t_it, t_en) in enumerate(FATIMA_DAYS))
    inc = li([("Volo Catania – Porto e ritorno.", "Return flight Catania – Porto."),
              ("Hotel 4 stelle in camera doppia.", "4-star hotel in a double room."),
              ("Pensione completa come da programma, con ½ di acqua e ¼ di vino ai pasti, dalla cena del primo giorno al pranzo dell'ultimo.", "Full board as per programme, with ½ litre of water and ¼ litre of wine with meals, from dinner on day 1 to lunch on the last day."),
              ("Pullman e guida/accompagnatore in lingua italiana per tutto l'itinerario.", "Coach and Italian-speaking guide/escort for the whole itinerary."),
              ("Spese di gestione pratica e assicurazione medico-bagaglio.", "Booking fees and medical and luggage insurance.")])
    exc = li([("Assicurazione annullamento viaggio (facoltativa, consigliata).", "Trip cancellation insurance (optional, recommended)."),
              ("Mance, facchinaggi, <strong>tutti gli ingressi</strong>, escursioni facoltative ed extra personali.", "Tips, porterage, <strong>all entrance fees</strong>, optional excursions and personal extras."),
              ("Quanto non indicato alla voce «la quota comprende».", "Anything not listed under “the price includes”.")])
    return f'''<details class="imm-program">
              <summary><span data-lang-it>Il programma giorno per giorno</span><span data-lang-en>The programme day by day</span></summary>
              <ol class="imm-days">{days}</ol>
            </details>
            <details class="imm-program">
              <summary><span data-lang-it>Cosa comprende la quota · voli · documenti</span><span data-lang-en>What the price includes · flights · documents</span></summary>
              <div class="trip-terms">
                <p class="trip-terms-h"><span data-lang-it>La quota comprende</span><span data-lang-en>The price includes</span></p>
                <ul class="fv-facts">{inc}</ul>
                <p class="trip-terms-h"><span data-lang-it>La quota non comprende</span><span data-lang-en>The price does not include</span></p>
                <ul class="fv-facts">{exc}</ul>
                <p class="trip-terms-h"><span data-lang-it>Voli previsti (soggetti a variazioni)</span><span data-lang-en>Scheduled flights (subject to change)</span></p>
                <ul class="fv-facts">{li([("Andata 13 luglio · Catania 16:50 → Porto 19:15", "Outbound 13 July · Catania 4:50 pm → Porto 7:15 pm"), ("Ritorno 20 luglio · Porto 19:50 → Catania 00:05", "Return 20 July · Porto 7:50 pm → Catania 00:05")])}</ul>
                <p class="trip-terms-h"><span data-lang-it>Da sapere</span><span data-lang-en>Good to know</span></p>
                <ul class="fv-facts">{li([("Serve la <strong>carta d'identità valida per l'espatrio</strong>.", "You need an <strong>identity card valid for travel abroad</strong>."), ("Orari dei voli e ordine delle visite potrebbero subire variazioni.", "Flight times and the order of visits may change.")])}</ul>
              </div>
            </details>'''

trips.append(item('fatima-santiago-2027', 'viaggi', '2027-07-13', '2027-07-20', '13', 'luglio', 'July', '2027',
  'fatima-santiago-2027', "Programma del pellegrinaggio «Fatima e Santiago de Compostela dal 13 al 20 luglio 2027»: la statua della Madonna di Fatima tra la folla dei pellegrini, i bordoni con le conchiglie davanti alla Cattedrale di Santiago e il programma degli otto giorni con la quota",
  'Pellegrinaggio a Fatima e Santiago de Compostela', 'Pilgrimage to Fatima and Santiago de Compostela',
  [('cal', 'Dal 13 al 20 luglio 2027 · 8 giorni in aereo da Catania', 'From 13 to 20 July 2027 · 8 days by air from Catania'),
   ('pin', 'Porto, Fatima, Lisbona, Nazaré, Coimbra, Santiago de Compostela, Braga', 'Porto, Fatima, Lisbon, Nazaré, Coimbra, Santiago de Compostela, Braga')],
  "Otto giorni sulle strade della fede tra <strong>Portogallo e Spagna</strong>: il Santuario di <strong>Fatima</strong>, la Via Crucis a Los Valinhos e Aljustrel, Lisbona e Coimbra, fino alla Tomba dell'Apostolo Giacomo a <strong>Santiago de Compostela</strong>, con la Messa del Pellegrino.",
  "Eight days on the roads of faith between <strong>Portugal and Spain</strong>: the Sanctuary of <strong>Fatima</strong>, the Way of the Cross at Los Valinhos and Aljustrel, Lisbon and Coimbra, all the way to the Tomb of the Apostle James in <strong>Santiago de Compostela</strong>, with the Pilgrim's Mass.",
  [("Volo da <strong>Catania</strong> per Porto, <strong>hotel 4 stelle</strong> e pensione completa, pullman e guida in italiano.", "Flight from <strong>Catania</strong> to Porto, <strong>4-star hotels</strong> and full board, coach and Italian-speaking guide."),
   ("Serve la <strong>carta d'identità valida per l'espatrio</strong>.", "You need an <strong>identity card valid for travel abroad</strong>."),
   INFO_MARCO],
  extra=fatima_program() + f'<blockquote class="fv-quote">{I["quote"]}<p><span data-lang-it>«Alla fine, il mio Cuore Immacolato trionferà»</span><span data-lang-en>“In the end, my Immaculate Heart will triumph”</span> <cite><span data-lang-it>Madonna di Fatima, 1917</span><span data-lang-en>Our Lady of Fatima, 1917</span></cite></p></blockquote>',
  credit=f'<p class="fv-credit">{I["info"]}<span><span data-lang-it>Organizzazione tecnica:</span><span data-lang-en>Tour operator:</span> Ecumenia di Oby Whan T.O.</span></p>',
  flag_it='8 giorni', flag_en='8 days'))

viaggi = f'''<!-- ===== VIAGGI E PELLEGRINAGGI «…manchi solo tu» ===== -->
<section class="pad bg-paper" id="viaggi-e-pellegrinaggi">
  <div class="container">
    <div class="section-head center trip-head" data-reveal>
      <span class="eyebrow center"><span data-lang-it>Viaggi e Pellegrinaggi</span><span data-lang-en>Trips and Pilgrimages</span></span>
      <h2 data-lang-it>…manchi solo tu!</h2><h2 data-lang-en>…all we need is you!</h2>
      <p class="lead" data-lang-it>In cammino insieme, come comunità: giornate e viaggi per pregare, scoprire luoghi di fede e stare in compagnia.</p>
      <p class="lead" data-lang-en>On the road together, as a community: days out and journeys to pray, discover places of faith and enjoy each other's company.</p>
    </div>
    <div class="fv-timeline">{''.join(trips)}
    </div>
  </div>
</section>

'''

main = f'''<section class="page-hero">
  <div class="hero-glow"></div>
  <div class="container">
    <div class="breadcrumb"><a href="index.html">Home</a> / <span data-lang-it>Fede e vita</span><span data-lang-en>Faith &amp; life</span></div>
    <span class="eyebrow hero-eyebrow"><span data-lang-it>Fede e vita concreta</span><span data-lang-en>Faith in everyday life</span></span>
    <h1 data-lang-it>Fede e vita</h1><h1 data-lang-en>Faith &amp; life</h1>
    <p class="lead" data-lang-it>Gli appuntamenti della comunità, la voce della Chiesa e le informazioni che aiutano nella vita di ogni giorno: perché il Vangelo si fa vicinanza concreta.</p>
    <p class="lead" data-lang-en>Community events, the voice of the Church and information that helps in everyday life: because the Gospel becomes real closeness.</p>
  </div>
</section>

<!-- ===== BACHECA IN ORDINE CRONOLOGICO ===== -->
<section class="pad bg-ivory" id="avvisi">
  <div class="container">
    <div class="fv-filters" role="group" aria-label="Filtra gli avvisi" data-reveal>
      <button type="button" class="active" data-filter="all" aria-pressed="true"><span data-lang-it>Tutti</span><span data-lang-en>All</span><b data-count="all"></b></button>
      <button type="button" data-filter="parrocchia" aria-pressed="false"><span data-lang-it>La nostra comunità</span><span data-lang-en>Our community</span><b data-count="parrocchia"></b></button>
      <button type="button" data-filter="chiesa" aria-pressed="false"><span data-lang-it>Chiesa universale</span><span data-lang-en>Universal Church</span><b data-count="chiesa"></b></button>
      <button type="button" data-filter="vita" aria-pressed="false"><span data-lang-it>Vita concreta</span><span data-lang-en>Everyday life</span><b data-count="vita"></b></button>
    </div>
    <div class="fv-timeline">{''.join(items)}
    </div>
    <p class="fv-foot" data-reveal><span data-lang-it>Hai un avviso utile per la comunità? <a href="contatti.html">Scrivici</a>: lo valuteremo con i sacerdoti.</span><span data-lang-en>Do you have a useful notice for the community? <a href="contatti.html">Write to us</a> and we will consider it with the priests.</span></p>
  </div>
</section>

'''

lightbox = '''<!-- ===== LOCANDINA A SCHERMO INTERO ===== -->
<div class="poster-lb" id="poster-lb" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Locandina">
  <button class="lb-close" type="button" aria-label="Chiudi"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
  <figure><img alt=""><figcaption></figcaption></figure>
</div>

<script src="assets/js/main.js" defer></script>
<script>
/* Fede e vita — stato automatico degli avvisi (in arrivo / oggi / in corso / concluso),
   evidenza del prossimo appuntamento, filtri per categoria e locandina a schermo intero. */
(function () {
  var en = function () { return document.documentElement.lang === 'en'; };
  var DAY = 864e5, now = new Date(); now.setHours(0, 0, 0, 0);
  var items = [].slice.call(document.querySelectorAll('.fv-item'));
  function d(s) { var p = s.split('-'); return new Date(+p[0], p[1] - 1, +p[2]); }
  function paint() {
    var nextDone = {};
    items.forEach(function (it) {
      var box = it.closest('section').id;
      var st = it.querySelector('.fv-status');
      it.classList.remove('is-past', 'is-next');
      if (it.dataset.weekly) {
        var w = Math.min.apply(null, it.dataset.weekly.split(',').map(function (g) { return (+g - now.getDay() + 7) % 7; }));
        st.textContent = w === 0 ? (en() ? 'Today' : 'Oggi') : w === 1 ? (en() ? 'Tomorrow' : 'Domani') : (en() ? 'In ' + w + ' days' : 'Tra ' + w + ' giorni');
        st.className = 'fv-status ' + (w === 0 ? 'now' : 'soon'); st.hidden = false; return;
      }
      if (!it.dataset.start) return;
      var s = d(it.dataset.start), e = d(it.dataset.end || it.dataset.start), txt, cls;
      if (now > e) { txt = en() ? 'Ended' : 'Concluso'; cls = 'past'; it.classList.add('is-past'); }
      else if (now >= s) { txt = (+s === +e) ? (en() ? 'Today' : 'Oggi') : (en() ? 'Ongoing' : 'In corso'); cls = 'now'; }
      else {
        var n = Math.round((s - now) / DAY);
        txt = n === 1 ? (en() ? 'Tomorrow' : 'Domani') : (en() ? 'In ' + n + ' days' : 'Tra ' + n + ' giorni'); cls = 'soon';
      }
      if (cls !== 'past' && !nextDone[box]) { it.classList.add('is-next'); nextDone[box] = true; }
      st.textContent = txt; st.className = 'fv-status ' + cls; st.hidden = false;
    });
  }
  paint();
  document.querySelectorAll('.lang-toggle button').forEach(function (b) { b.addEventListener('click', function () { setTimeout(paint, 0); }); });

  // filtri (solo la bacheca #avvisi: i viaggi hanno la loro sezione)
  var fitems = [].slice.call(document.querySelectorAll('#avvisi .fv-item'));
  var counts = { all: fitems.length };
  fitems.forEach(function (it) { counts[it.dataset.cat] = (counts[it.dataset.cat] || 0) + 1; });
  document.querySelectorAll('[data-count]').forEach(function (b) { b.textContent = counts[b.dataset.count] || 0; });
  document.querySelectorAll('[data-filter]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = btn.dataset.filter;
      document.querySelectorAll('[data-filter]').forEach(function (b) { var on = b === btn; b.classList.toggle('active', on); b.setAttribute('aria-pressed', on); });
      fitems.forEach(function (it) { it.hidden = !(f === 'all' || it.dataset.cat === f); });
    });
  });

  // locandina a schermo intero
  var lb = document.getElementById('poster-lb'), img = lb.querySelector('img'), cap = lb.querySelector('figcaption'), last;
  function close() { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); document.body.classList.remove('lb-lock'); img.removeAttribute('src'); if (last) last.focus(); }
  document.querySelectorAll('[data-poster]').forEach(function (b) {
    b.addEventListener('click', function () {
      last = b; img.src = b.dataset.poster;
      cap.textContent = en() ? b.dataset.captionEn : b.dataset.captionIt; img.alt = cap.textContent;
      lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); document.body.classList.add('lb-lock');
      lb.querySelector('.lb-close').focus();
    });
  });
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target.closest('.lb-close')) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('open')) close(); });
})();
</script>
</body>
</html>
'''

# ---------- JSON-LD ----------
org = {"@type": "Organization", "name": "Unità Pastorale Sacra Famiglia", "url": "https://www.unitapastoralesacrafamiglia.it/"}
def place(name, street):
    return {"@type": "Church", "name": name, "address": {"@type": "PostalAddress", "streetAddress": street, "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}}
ld = [
  {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.unitapastoralesacrafamiglia.it/"},
    {"@type": "ListItem", "position": 2, "name": "Fede e vita", "item": "https://www.unitapastoralesacrafamiglia.it/fede-e-vita.html"}]},
  {"@context": "https://schema.org", "@type": "Event", "name": "Inizio del nuovo anno pastorale 2026/2027 e consegna del mandato agli operatori pastorali",
   "startDate": "2026-10-04T18:00:00+02:00", "endDate": "2026-10-04T19:45:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/anno-pastorale-2026.jpg",
   "description": "Raduno alle 18:00 davanti alla Chiesa Gesù e Maria, breve processione verso la Chiesa di San Giuseppe e alle 18:30 Santa Messa solenne con il conferimento del Mandato Pastorale.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Inaugurazione del nuovo anno catechistico 2026/2027",
   "startDate": "2026-10-11T11:00:00+02:00", "endDate": "2026-10-11T12:15:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/catechismo-2026.jpg",
   "description": "Santa Messa solenne con la partecipazione delle famiglie. Iscrizioni aperte ai bambini di 7 anni (seconda elementare): modulo di iscrizione e informativa privacy scaricabili dal sito o disponibili in parrocchia nei giorni di Messa.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Coro dei bambini «Matite Colorate» — prove settimanali",
   "startDate": "2026-10-02T18:15:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Friday", "startTime": "18:15", "scheduleTimezone": "Europe/Rome"},
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/coro-matite-colorate.jpg",
   "description": "Iscrizioni aperte al coro dei bambini dell'Unità Pastorale Sacra Famiglia: ogni venerdì alle 18:15 nella Chiesa di San Giuseppe, per vivere insieme la gioia del canto e lodare il Signore.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Bambini"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Coro del Sabato con chitarra — prove settimanali",
   "startDate": "2026-10-08T19:00:00+02:00", "endDate": "2026-10-08T20:00:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Thursday", "startTime": "19:00", "endTime": "20:00", "scheduleTimezone": "Europe/Rome"},
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di Gesù e Maria", "Via Napoli"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/coro-del-sabato.jpg",
   "description": "Prove del Coro del Sabato con chitarra dell'Unità Pastorale Sacra Famiglia: ogni giovedì dalle 19:00 alle 20:00 nella Chiesa di Gesù e Maria. Cantiamo insieme per lodare il Signore e rendere più bella la nostra preghiera.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Servizio doposcuola gratuito",
   "startDate": "2026-10-01T15:30:00+02:00", "endDate": "2026-10-01T17:30:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Thursday", "startTime": "15:30", "endTime": "17:30", "scheduleTimezone": "Europe/Rome"},
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Oratorio Cittadino «Giovanni Paolo II»", "address": {"@type": "PostalAddress", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/doposcuola-2026.jpg",
   "description": "Servizio doposcuola gratuito della Comunità ecclesiale di Campobello di Licata: tutti i giovedì dalle 15:30 alle 17:30 all'Oratorio, a partire dal 1° ottobre 2026. Aiuto nei compiti, accompagnamento, condivisione e crescita insieme: tutti i bambini sono i benvenuti.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Bambini"},
   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "url": "https://www.unitapastoralesacrafamiglia.it/fede-e-vita.html#doposcuola"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Corso di Cresima per gli adulti — primo incontro",
   "startDate": "2026-10-16T19:00:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/cresima-adulti-2026.jpg",
   "description": "Aperte le iscrizioni al corso di Cresima per gli adulti: primo incontro venerdì 16 ottobre 2026 alle 19:00 nella Chiesa di San Giuseppe. Un'occasione per riscoprire la fede, prepararsi a ricevere il Sacramento della Cresima e vivere insieme un nuovo cammino.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Adulti"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Festeggiamo i Santi — festa dei bambini per la Solennità di Tutti i Santi",
   "startDate": "2026-10-31T16:00:00+01:00", "endDate": "2026-10-31T17:00:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Sagrato della Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/festa-dei-santi-2026.jpg",
   "description": "Bambini, vi aspettiamo sabato 31 ottobre 2026 dalle 16:00 alle 17:00 sul sagrato della Chiesa di San Giuseppe per festeggiare la Solennità di Tutti i Santi. I genitori sono invitati a portare qualcosa per la merenda.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Bambini"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Santa Messa di sabato 31 ottobre",
   "startDate": "2026-10-31T17:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di Gesù e Maria", "Via Napoli"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/celebrazioni-santi-defunti-2026.jpg",
   "description": "Sabato 31 ottobre 2026 alle 17:30 Santa Messa nella Parrocchia Gesù e Maria; alle 16:00 festa al catechismo, festa di Tutti i Santi, nella Parrocchia San Giuseppe.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Festa di Tutti i Santi — Sante Messe",
   "startDate": "2026-11-01T09:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": [place("Chiesa di Gesù e Maria", "Via Napoli"), place("Chiesa di San Giuseppe", "Piazza San Giuseppe")],
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/celebrazioni-santi-defunti-2026.jpg",
   "description": "Domenica 1° novembre 2026, festa di Tutti i Santi: Sante Messe alle 9:30 e alle 18:00 nella Chiesa di Gesù e Maria, alle 11:00 e alle 18:30 nella Chiesa di San Giuseppe.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Commemorazione dei fedeli defunti — Santa Messa al cimitero",
   "startDate": "2026-11-02T11:00:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Cimitero di Campobello di Licata", "address": {"@type": "PostalAddress", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/celebrazioni-santi-defunti-2026.jpg",
   "description": "Lunedì 2 novembre 2026, Commemorazione dei fedeli defunti: alle 11:00 Santa Messa al cimitero; alle 17:30 Santa Messa per tutti gli iscritti al Suffragio perpetuo.",
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Oratorio Terza Età… per tutte le età — Oratorio S. Giuseppe",
   "startDate": "2026-10-16T15:45:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Friday", "startTime": "15:45", "scheduleTimezone": "Europe/Rome"},
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Oratorio della Parrocchia San Giuseppe", "address": {"@type": "PostalAddress", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/oratorio-terza-eta.jpg",
   "description": "Ogni venerdì alle 15:45 nell'Oratorio S. Giuseppe: momenti di stare insieme, ognuno con il proprio talento e arte (ricamo, uncinetto, lavoro a maglia e ai ferri, tombolo, merletto ad ago). Per la terza età e per tutte le età.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Terza età e persone di tutte le età"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Oratorio Terza Età… per tutte le età — Oratorio Gesù e Maria",
   "startDate": "2026-10-20T15:45:00+02:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Tuesday", "startTime": "15:45", "scheduleTimezone": "Europe/Rome"},
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Oratorio della Parrocchia Gesù e Maria", "address": {"@type": "PostalAddress", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/oratorio-terza-eta.jpg",
   "description": "Ogni martedì alle 15:45 nell'Oratorio Gesù e Maria: momenti di stare insieme, ognuno con il proprio talento e arte (ricamo, uncinetto, lavoro a maglia e ai ferri, tombolo, merletto ad ago). Per la terza età e per tutte le età.",
   "audience": {"@type": "PeopleAudience", "audienceType": "Terza età e persone di tutte le età"},
   "organizer": org, "isAccessibleForFree": True},
  {"@context": "https://schema.org", "@type": "Event", "name": "Presentazione dei testi dedicati al Beato Rosario Livatino: «Il profumo dell'onestà» e «Rosario Livatino tra magistratura e fede operosa»",
   "startDate": "2026-11-16T17:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/presentazione-libri-2026.jpg",
   "description": "Lunedì 16 novembre 2026 nella Chiesa di San Giuseppe: alle 17:30 Santa Messa, alle 18:30 conferenza di presentazione dei testi dedicati al Beato Rosario Livatino: «Il profumo dell'onestà. Il beato Rosario Angelo Livatino: un uomo cristianamente realizzato» (Atti del Convegno di Agrigento del 27 novembre 2025, a cura di don Angelo Chillura) e «Rosario Livatino tra magistratura e fede operosa» di Luigi D'Angelo. Relatori: don Angelo Chillura e don Giuseppe Livatino. La cittadinanza è invitata a partecipare.",
   "performer": [{"@type": "Person", "name": "don Angelo Chillura"}, {"@type": "Person", "name": "don Giuseppe Livatino"}],
   "organizer": org, "isAccessibleForFree": True},
]
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Natale 2026 — Novena e celebrazioni dell'Unità Pastorale Sacra Famiglia",
   "startDate": "2026-12-16T17:00:00+01:00", "endDate": "2027-01-10T19:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": [place("Chiesa di Gesù e Maria", "Via Napoli"), place("Chiesa di San Giuseppe", "Piazza San Giuseppe")],
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/natale-2026.jpg",
   "description": "Novena di Natale dal 16 al 24 dicembre 2026 (ore 17:00 Rosario, ore 17:30 Santa Messa con la Novena, secondo l'alternanza delle parrocchie; Novena nei quartieri presso le famiglie su prenotazione). Giovedì 24 dicembre alle 20:00 Messa della Vigilia a Gesù e Maria; 25 dicembre Messe alle 9:30 e 18:00 a Gesù e Maria, alle 11:00 e 18:30 a San Giuseppe; 26 dicembre apertura del Presepe Vivente; 27 dicembre Festa della Sacra Famiglia; 28 dicembre tombolata nel salone di San Giuseppe; 31 dicembre Te Deum; 6 gennaio Epifania con i Re Magi; 10 gennaio Battesimo di Gesù. Lotteria di beneficenza.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Santa Messa della Vigilia di Natale 2026",
   "startDate": "2026-12-24T20:00:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di Gesù e Maria", "Via Napoli"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/natale-2026.jpg",
   "description": "Giovedì 24 dicembre 2026 nella Parrocchia Gesù e Maria: alle 10:00 scambio degli auguri con i sacerdoti, confessioni dalle 16:45 alle 19:00 e alle 20:00 Santa Messa della Vigilia di Natale.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Tombolata dell'Unità Pastorale Sacra Famiglia",
   "startDate": "2026-12-28T19:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Salone della Parrocchia San Giuseppe", "address": {"@type": "PostalAddress", "streetAddress": "Piazza San Giuseppe", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/natale-2026.jpg",
   "description": "Lunedì 28 dicembre 2026 alle 19:30 tombolata dell'Unità Pastorale nel salone di San Giuseppe: ognuno porta un dolce o un panettone da condividere e una bibita.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Festa dell'Immacolata 2026 — novena e solennità dell'Immacolata Concezione",
   "startDate": "2026-11-29T09:30:00+01:00", "endDate": "2026-12-08T21:00:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di Gesù e Maria", "Via Napoli"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/festa-immacolata-2026.jpg",
   "description": "Dal 29 novembre all'8 dicembre 2026: ogni giorno Rosario e Novena e Santa Messa, con giornate dedicate a famiglie, anziani e nonni, ammalati, vita e carità, emigranti e disoccupati, vocazioni, imprenditori e lavoratori. Lunedì 7 dicembre alle 19:45 falò dell'Immacolata e tradizionale muffulittata; martedì 8 dicembre Messe alle 9:30, 11:00 (solenne, presieduta dal Vescovo emerito di Nicosia don Salvatore Muratore) e 18:00, poi la processione e l'Atto di affidamento della città alla Vergine Immacolata.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Processione dell'Immacolata 2026 per le vie di Campobello di Licata",
   "startDate": "2026-12-08", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di Gesù e Maria", "Via Napoli"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/processione-immacolata-2026.jpg",
   "description": "Martedì 8 dicembre 2026, dopo la Santa Messa delle 18:00, processione con il Simulacro dell'Immacolata dalla Chiesa di Gesù e Maria per " + ", ".join(PROC_VIE) + " e rientro nella Chiesa di Gesù e Maria, con l'Atto di affidamento della città alla Vergine Immacolata. Secondo tradizione, al passaggio si espongono coperte o lenzuola bianche, luci e altarini.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Giornata contro la violenza sulle donne — Adorazione, Santa Messa di preghiera per le vittime e marcia silenziosa",
   "startDate": "2026-11-25T16:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": {"@type": "Place", "name": "Unità Pastorale Sacra Famiglia", "address": {"@type": "PostalAddress", "addressLocality": "Campobello di Licata", "addressRegion": "AG", "postalCode": "92023", "addressCountry": "IT"}},
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/violenza-donne-2026.jpg",
   "description": "Mercoledì 25 novembre 2026, Giornata internazionale per l'eliminazione della violenza contro le donne: alle 16:30 Adorazione, alle 17:30 Santa Messa di preghiera per le vittime e dopo marcia silenziosa verso Piazza Marconi, portando un fiore o un cero.",
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Famiglia e Intelligenza Artificiale — incontro per famiglie",
   "startDate": "2026-12-18T18:30:00+01:00", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place("Chiesa di San Giuseppe", "Piazza San Giuseppe"),
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/famiglia-intelligenza-artificiale-2026.jpg",
   "description": "Incontro per famiglie «Famiglia e Intelligenza Artificiale. Educare, proteggere, crescere insieme in un mondo che cambia»: venerdì 18 dicembre 2026 alle 18:30 nella Chiesa di San Giuseppe. Relatore il Prof. Francesco Pira, Associato di Sociologia all'Università di Messina. Ingresso libero.",
   "performer": {"@type": "Person", "name": "Francesco Pira"},
   "organizer": org, "isAccessibleForFree": True})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Pellegrinaggio al Ss. Crocifisso di San Giovanni Gemini e visita del Presepe Vivente di Cammarata",
   "startDate": "2027-01-03", "endDate": "2027-01-03", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": [{"@type": "Place", "name": "Santuario del Santissimo Crocifisso", "address": {"@type": "PostalAddress", "addressLocality": "San Giovanni Gemini", "addressRegion": "AG", "addressCountry": "IT"}},
                {"@type": "Place", "name": "Presepe Vivente di Cammarata", "address": {"@type": "PostalAddress", "addressLocality": "Cammarata", "addressRegion": "AG", "addressCountry": "IT"}}],
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/pellegrinaggio-crocifisso-cammarata-2027.jpg",
   "description": "Domenica 3 gennaio 2027: pellegrinaggio in pullman da Campobello di Licata al Santissimo Crocifisso di San Giovanni Gemini e Santa Messa, pranzo in ristorante e visita del Presepe Vivente di Cammarata. 50 euro a persona, comprensivi di pullman, ristorante e ingresso al presepe. Informazioni e prenotazioni da P. Marco.",
   "offers": {"@type": "Offer", "price": "50.00", "priceCurrency": "EUR", "url": "https://www.unitapastoralesacrafamiglia.it/fede-e-vita.html#pellegrinaggio-crocifisso-cammarata-2027"},
   "organizer": org, "isAccessibleForFree": False})
ld.append({"@context": "https://schema.org", "@type": "Event", "name": "Pellegrinaggio a Fatima e Santiago de Compostela",
   "startDate": "2027-07-13", "endDate": "2027-07-20", "eventStatus": "https://schema.org/EventScheduled",
   "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
   "location": [{"@type": "Place", "name": "Santuario di Fatima", "address": {"@type": "PostalAddress", "addressLocality": "Fátima", "addressCountry": "PT"}},
                {"@type": "Place", "name": "Cattedrale di Santiago de Compostela", "address": {"@type": "PostalAddress", "addressLocality": "Santiago de Compostela", "addressCountry": "ES"}}],
   "image": "https://www.unitapastoralesacrafamiglia.it/assets/img/avvisi/fatima-santiago-2027.jpg",
   "description": "Dal 13 al 20 luglio 2027, in aereo da Catania: Porto, Fatima (Via Crucis a Los Valinhos e Aljustrel), Lisbona, Nazaré, Coimbra, Santiago de Compostela con la Messa del Pellegrino e Braga. Hotel 4 stelle, pensione completa, pullman e guida in italiano. Informazioni e prenotazioni da P. Marco.",
   "organizer": org})
ld_html =''.join('<script type="application/ld+json">\n' + json.dumps(x, ensure_ascii=False) + '\n</script>\n' for x in ld)

S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
IC = {
 'dress': f'<svg {S}><path d="M9 3h6l-1 4 4 13H6l4-13-1-4Z"/><path d="M9 3 7 5M15 3l2 2"/></svg>',
 'shh': f'<svg {S}><circle cx="10" cy="8" r="4"/><path d="M4 21c0-3.5 2.7-6 6-6"/><path d="M17 9v7M15 12.5h4"/></svg>',
 'phone': f'<svg {S}><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2M3 3l18 18"/></svg>',
 'pray': f'<svg {S}><circle cx="12" cy="5" r="2.5"/><path d="M12 9v5l-4 7M12 14l4 7M9 11l3 2 3-2"/></svg>',
 'family': f'<svg {S}><circle cx="7" cy="5" r="2"/><circle cx="17" cy="5" r="2"/><circle cx="12" cy="11" r="1.6"/><path d="M4 21v-7a3 3 0 0 1 6 0v7M14 21v-7a3 3 0 0 1 6 0v7M10.5 21v-4.5a1.5 1.5 0 0 1 3 0V21"/></svg>',
 'heart': f'<svg {S}><path d="M12 21s-7-4.3-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 12c0 4.7-7 9-7 9Z"/></svg>',
 'book': f'<svg {S}><path d="M5 4a2 2 0 0 1 2-2h12v18H7a2 2 0 0 0-2 2V4Z"/><path d="M12 6v7M9.5 8.5h5"/></svg>',
 'hands': f'<svg {S}><path d="M12 8.5 10.6 7a2 2 0 0 0-3 2.6L12 14l4.4-4.4a2 2 0 0 0-3-2.6L12 8.5Z"/><path d="M3 14l4 4h6M21 14l-4 4h-4"/></svg>',
 'cross': f'<svg {S}><path d="M12 2v20M6 8h12"/></svg>',
 'candle': f'<svg {S}><path d="M12 2c1.5 2 1.5 3.5 0 4.5-1.5-1-1.5-2.5 0-4.5Z"/><rect x="8" y="9" width="8" height="13" rx="1.5"/></svg>',
 'sun': f'<svg {S}><path d="M12 17s-4-2.4-4-5a2.2 2.2 0 0 1 4-1.3A2.2 2.2 0 0 1 16 12c0 2.6-4 5-4 5Z"/><path d="M12 2v2M4.2 5.2l1.4 1.4M19.8 5.2l-1.4 1.4M2 12h2M20 12h2"/></svg>',
}
rules = [
 ('dress', 'Abbigliamento consono', 'Appropriate clothing',
  'Vesti in modo decoroso e rispettoso del luogo sacro. Evita abiti scollati, corti, trasparenti o troppo appariscenti.',
  'Dress decently and respectfully for the sacred place. Avoid low-cut, short, see-through or showy clothes.',
  'Il tuo abbigliamento parli di te e del rispetto verso Dio.', 'Let your clothing speak of you and of your respect for God.'),
 ('shh', 'Silenzio e raccoglimento', 'Silence and recollection',
  'In chiesa si parla con Dio, non con gli altri. Manteniamo un tono basso, evitiamo chiacchiere e custodiamo il silenzio prima, durante e dopo le celebrazioni.',
  'In church we speak with God, not with each other. Let us keep our voices low, avoid chatting and keep silence before, during and after the celebrations.',
  'Il silenzio è preghiera che sale al cielo.', 'Silence is prayer rising to heaven.'),
 ('phone', 'Cellulari spenti', 'Phones off',
  'Spegni o metti in modalità silenziosa il cellulare. Evitiamo ogni distrazione e rispettiamo chi è in preghiera.',
  'Switch off your phone or put it on silent. Let us avoid distractions and respect those who are praying.',
  'Dio merita la tua attenzione, non le notifiche.', 'God deserves your attention, not your notifications.'),
 ('pray', 'Partecipazione attiva', 'Active participation',
  'Partecipa con fede: ascolta la Parola, rispondi, canta e prega con il cuore. La Messa non è uno spettacolo, ma un incontro con Dio.',
  'Take part with faith: listen to the Word, respond, sing and pray from the heart. Mass is not a show but an encounter with God.',
  'Essere presenti non è sufficiente, conta essere coinvolti.', 'Being present is not enough: what matters is being involved.'),
 ('family', 'Rispetto per tutti', 'Respect for everyone',
  'Accogliamo tutti con carità. Evitiamo di occupare posti riservati, di passare davanti durante le preghiere e di uscire in momenti importanti.',
  'Let us welcome everyone with charity. Avoid taking reserved seats, walking in front of others during prayers and leaving at important moments.',
  'La carità inizia dai piccoli gesti.', 'Charity begins with small gestures.'),
]
virtues = [
 ('heart', 'Ama Dio', 'Love God', 'Poni Dio al primo posto nella tua vita. Preghiera, fede e fiducia in Lui ogni giorno.', 'Put God first in your life. Prayer, faith and trust in Him every day.'),
 ('book', 'Conosci la sua Parola', 'Know His Word', 'Leggi il Vangelo, ascolta e medita: la Parola illumina il cammino.', 'Read the Gospel, listen and meditate: the Word lights the way.'),
 ('hands', 'Ama il prossimo', 'Love your neighbour', 'Rispetta, aiuta, perdona e sii gentile con tutti, soprattutto con chi è nel bisogno.', 'Respect, help, forgive and be kind to all, especially those in need.'),
 ('cross', 'Vivi i Sacramenti', 'Live the Sacraments', "Partecipa alla Messa, confessati, ricevi l'Eucaristia: sono doni di grazia.", 'Go to Mass, go to Confession, receive the Eucharist: they are gifts of grace.'),
 ('candle', 'Testimonia con la vita', 'Witness with your life', 'Sii luce nel mondo con le tue scelte, le tue parole e i tuoi gesti.', 'Be a light in the world through your choices, words and deeds.'),
 ('sun', 'Coltiva le virtù', 'Grow in virtue', 'Sii umile, paziente, generoso, sincero e riconoscente: il bene costruisce.', 'Be humble, patient, generous, sincere and grateful: goodness builds up.'),
]
rules_html = ''.join(f'''
      <article class="ic-rule{' d1' if i % 3 == 1 else ' d2' if i % 3 == 2 else ''}" data-reveal>
        <span class="ic-ico">{IC[k]}</span>
        <h3><span data-lang-it>{t_it}</span><span data-lang-en>{t_en}</span></h3>
        <p data-lang-it>{p_it}</p><p data-lang-en>{p_en}</p>
        <p class="ic-key" data-lang-it>{k_it}</p><p class="ic-key" data-lang-en>{k_en}</p>
      </article>''' for i, (k, t_it, t_en, p_it, p_en, k_it, k_en) in enumerate(rules))
virt_html = ''.join(f'''
      <div class="ic-virtue" data-reveal>
        <span class="ic-ico">{IC[k]}</span>
        <h4><span data-lang-it>{t_it}</span><span data-lang-en>{t_en}</span></h4>
        <p data-lang-it>{p_it}</p><p data-lang-en>{p_en}</p>
      </div>''' for k, t_it, t_en, p_it, p_en in virtues)

ic = f'''<!-- ===== IN CHIESA: UN LUOGO SACRO DA VIVERE CON RISPETTO ===== -->
<section class="pad bg-paper" id="in-chiesa">
  <div class="container">
    <div class="ic-intro">
      <div data-reveal>
        <span class="eyebrow"><span data-lang-it>Come stare in chiesa</span><span data-lang-en>How to be in church</span></span>
        <h2 data-lang-it>In chiesa, un luogo sacro da vivere con rispetto</h2><h2 data-lang-en>In church, a sacred place to live with respect</h2>
        <p class="lead" data-lang-it>La chiesa è la casa di Dio e la nostra casa: entriamo con rispetto, viviamo con fede, usciamo per essere testimoni nel mondo.</p>
        <p class="lead" data-lang-en>The church is God's house and our home: let us enter with respect, live with faith and go out to be witnesses in the world.</p>
        <p class="ic-motto" data-lang-it>Un invito semplice, per tutti: grandi e piccoli, fedeli di ogni giorno e ospiti di passaggio.</p>
        <p class="ic-motto" data-lang-en>A simple invitation for everyone: young and old, daily faithful and passing guests.</p>
      </div>
      <button class="fv-poster ic-poster" type="button" data-poster="assets/img/avvisi/in-chiesa-rispetto.jpg" data-caption-it="In chiesa, un luogo sacro da vivere con rispetto" data-caption-en="In church, a sacred place to live with respect" aria-label="Apri la locandina: In chiesa, un luogo sacro da vivere con rispetto" data-reveal>
        <img src="assets/img/avvisi/in-chiesa-rispetto-t.jpg" alt="Locandina: In chiesa, un luogo sacro da vivere con rispetto" loading="lazy" width="560" height="840">
        <span class="fv-zoom">{I["zoom"]}<span data-lang-it>Locandina</span><span data-lang-en>Poster</span></span>
      </button>
    </div>
    <div class="ic-rules">{rules_html}
    </div>
    <div class="ic-sep" data-reveal><h3><span data-lang-it>Le regole principali di un cristiano</span><span data-lang-en>A Christian's main rules</span></h3></div>
    <div class="ic-virtues">{virt_html}
    </div>
    <div class="ic-thanks" data-reveal>
      <p data-lang-it>Grazie per il tuo rispetto e la tua testimonianza.</p><p data-lang-en>Thank you for your respect and your witness.</p>
      <small><span data-lang-it>Insieme rendiamo la chiesa un luogo di pace e incontro con Dio</span><span data-lang-en>Together let us make the church a place of peace and encounter with God</span></small>
    </div>
  </div>
</section>

'''

# pulsanti nell'hero verso le due sezioni
main = main.replace('''    <p class="lead" data-lang-en>Community events, the voice of the Church and information that helps in everyday life: because the Gospel becomes real closeness.</p>
''', '''    <p class="lead" data-lang-en>Community events, the voice of the Church and information that helps in everyday life: because the Gospel becomes real closeness.</p>
    <div class="hero-cta" style="display:flex;flex-wrap:wrap;gap:.8rem;margin-top:1.8rem">
      <a class="btn btn-gold" href="#avvisi"><span data-lang-it>Gli avvisi</span><span data-lang-en>Notices</span></a>
      <a class="btn btn-ghost-light" href="#viaggi-e-pellegrinaggi"><span data-lang-it>Viaggi e pellegrinaggi</span><span data-lang-en>Trips and pilgrimages</span></a>
      <a class="btn btn-ghost-light" href="#in-chiesa"><span data-lang-it>Come stare in chiesa</span><span data-lang-en>How to be in church</span></a>
    </div>
''', 1)
assert 'hero-cta' in main

page = (head + '<link rel="stylesheet" href="assets/css/style.css">\n' + ld_html + '</head>\n' + header + main.replace('<!-- ===== BACHECA IN ORDINE CRONOLOGICO ===== -->', viaggi + '<!-- ===== BACHECA IN ORDINE CRONOLOGICO ===== -->', 1) + ic + footer + lightbox)
open('fede-e-vita.html', 'w', encoding='utf-8').write(page)
for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    json.loads(b)
print('ok', len(page))
print('-> ora rilancia: node build-share-avvisi.js  (anteprime social + pagine avviso/)')
