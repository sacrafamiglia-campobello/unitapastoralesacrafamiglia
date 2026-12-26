# Unità Pastorale Sacra Famiglia — Campobello di Licata

Sito ufficiale (www.unitapastoralesacrafamiglia.it), bilingue IT/EN. Costruito con **Hugo**; i contenuti si
modificano dal pannello **/admin/** (Sveltia CMS). Ospitato su GitHub Pages.
Realizzato da **EMC Digital Solutions** · https://www.emcdigitalsolutions.it/

## Dove sta cosa

| Cartella | Contenuto | Dal pannello |
|---|---|---|
| `content/avvisi` | avvisi ed eventi: Fede e vita, home, Vita parrocchiale, pagina di condivisione | sì |
| `content/viaggi` | viaggi e pellegrinaggi | sì |
| `content/momenti` | racconti e gallerie di foto | sì |
| `data/` | orari, messaggio, gruppi, sacerdoti, domande, contatti | sì |
| `layouts/`, `assets/css`, `assets/js` | grafica e pagine fisse (donazioni, privacy, sacramenti, chiese) | no |
| `static/admin/config.yml` | sezioni e campi del pannello | no |
| `strumenti/` | controlli prima della pubblicazione e prova del pannello | no |

**Regola**: ogni campo dei file di `content/` e `data/` va dichiarato in `config.yml` (anche nascosto),
altrimenti il pannello lo cancella al primo salvataggio.

## Pubblicazione

`.github/workflows/pubblica.yml`: a ogni modifica su `main` e ogni notte costruisce, controlla e pubblica.
Se un controllo fallisce resta online la versione precedente. In GitHub → Settings → Pages la sorgente
dev'essere **GitHub Actions**. GitHub sospende la pubblicazione notturna dopo 60 giorni senza modifiche:
si riattiva dalla scheda Actions (gli avvisi scaduti si nascondono comunque nel browser).

Sul PC: `npm install`, poi `npm run sito` (anteprima) o `npm run prova` (costruzione e controlli).

## Accesso al pannello

**Subito: con un codice personale di GitHub.** Dall'account GitHub di chi pubblica (con permesso di scrittura):
Settings → Developer settings → Fine-grained tokens → Generate. Resource owner `sacrafamiglia-campobello`,
solo il repository `unitapastoralesacrafamiglia`, permesso **Contents: Read and write**, scadenza un anno.
Nel pannello: «Accedi con Token di Accesso». Il codice resta nel browser di quel dispositivo: non va mai
scritto nei file del sito, in email o in chat.

**Più comodo: pulsante «Accedi con GitHub».** Servono un account Cloudflare gratuito della parrocchia e il
servizio [sveltia-cms-auth](https://github.com/sveltia/sveltia-cms-auth):
1. pubblicare il servizio su Cloudflare e annotarne l'indirizzo;
2. in GitHub creare una OAuth App con callback `https://INDIRIZZO/callback`;
3. nel servizio impostare i segreti `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` e
   `ALLOWED_DOMAINS=www.unitapastoralesacrafamiglia.it`;
4. in `static/admin/config.yml`: `auth_methods: [oauth, token]` e `base_url: https://INDIRIZZO`.

## Aggiornare Sveltia CMS

In `static/admin/index.html` cambiare versione e impronta:
`curl -sL https://unpkg.com/@sveltia/cms@X.Y.Z/dist/sveltia-cms.js | openssl dgst -sha384 -binary | openssl base64 -A`,
poi provare il pannello prima di pubblicare.

## Attenzione

Il repository è **pubblico**: niente documenti riservati, e una foto resta nella cronologia anche dopo essere
stata tolta. Per le foto di minori serve prima il consenso dei genitori.
