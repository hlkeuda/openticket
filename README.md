# 🎫 OpenTicket

Yksinkertainen mutta täysin toimiva tiketöintijärjestelmä. Sopii
ammattiopetuksen demokohteeksi ja pk-yritysten vapaaseen käyttöön.

*A simple, fully working ticketing system — built for vocational-school
teaching and free use by small businesses. UI: Finnish + English.*

**Lisenssi / License:** GPL-3.0

---

## Ominaisuudet (v1.0)

- 📝 Tiketien luonti, haku, suodatus tilan mukaan, sivutus
- 💬 Kommenttiketjut liitteineen
- 📎 Tiedostoliitteet (oletus max 10 Mt)
- 🏷️ Kategoriat, prioriteetit ja tilat: avoin → työn alla → odottaa asiakasta → ratkaistu → suljettu
- 👥 Roolit: käyttäjä / käsittelijä / ylläpitäjä
- 📬 Sähköposti-ilmoitukset SMTP:llä (uusi tiketti, uusi kommentti, tilanmuutos)
- 🇫🇮🇬🇧 Käyttöliittymä suomeksi ja englanniksi
- 🐳 Docker-paketti, toimii esim. Renderissä, Railwayssä tai Oracle Free -virtuaalikoneella

## Tekniikka

Python 3 + Flask + SQLAlchemy (SQLite oletuksena, PostgreSQL toimii
`DATABASE_URL`-ympäristömuuttujalla). Riippuvuudet minimaaliset — koodi on
tarkoituksella helppolukuista opetuskäyttöön.

## Asennus paikallisesti

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # muokkaa asetukset
python wsgi.py                   # tai: flask --app wsgi run
```

Avaa selaimessa http://localhost:5000. Rekisteröidy ja lisää sähköpostisi
`ADMIN_EMAILS`-muuttujaan (tai vaihda rooli suoraan tietokannassa) saadaksesi
ylläpitäjän oikeudet.

## Asennus Dockerilla

```bash
docker compose up -d --build
```

## Asennus ilmaiseen pilveen

Valitse käyttötarkoituksen mukaan:

- **[PythonAnywhere](DEPLOY_PYTHONANYWHERE.md)** — helpoin aloitus: aina päällä
  oleva ilmainen web-sovellus, ei korttia. Sopii pilotin ja opetuskäyttöön.
- **[Google Cloud Always Free](DEPLOY_GCP.md)** — vakituinen palvelin (e2-micro,
  ei vanhene) + yöllinen varmuuskopio Cloudflare R2:een + siirto-ohje
  PythonAnywherelta. Suositus yrityskäyttöön.
- **Render** (kokeilutason): New Web Service → build `pip install -r requirements.txt`,
  start `waitress-serve --host=0.0.0.0 --port=10000 wsgi:app`. Huom: ilmaisella
  tasolla nukahtaa 15 min epäaktiivisuuteen ja levy on epävakaa.

## Sähköposti-ilmoitukset

Aseta `.env`-tiedostoon:

```
MAIL_ENABLED=1
MAIL_HOST=smtp.example.com
MAIL_PORT=587
MAIL_USE_TLS=1
MAIL_USER=...
MAIL_PASSWORD=...
MAIL_FROM=tickets@example.com
```

Ilmaisilla palveluilla toimii esim. Brevo tai Zoho. Gmail toimii
sovellussalasanalla (`MAIL_HOST=smtp.gmail.com`).

## Tiketin tilat ja työnkulku

```
Avoin ──(käsittelijä ottaa)──▶ Työn alla ──▶ Ratkaistu ──▶ Suljettu
  │                                │
  └──▶ Odotetaan asiakasta ◀───────┘  (käsittelijän kommentti palauttaa työn alle)
```

## Suunnitellut julkaisut

| Versio | Sisältö |
|--------|---------|
| v1.0   | Web-tiketit, roolit, liitteet, s-postiilmoitukset ✅ |
| v1.1   | Tiketin tilan päivitys sähköpostilla (vastaus s-postiin päivittää tiketin) |
| v1.2   | Tiketin luonti sähköpostilla (saapuvan postin lukija) |
| myöh.  | SLA-aikaleimat, raportit, REST-API, useampi kieli |

## Rakenne

```
openticket/
├── app.py            # sovellus ja reitit
├── models.py         # tietokantamallit
├── mail.py           # SMTP-ilmoitukset
├── i18n.py           # käännökset (fi/en)
├── config.py         # asetukset ympäristömuuttujista
├── templates/        # Jinja2-sivupohjat + s-postipohjat
├── static/           # tyylit
└── wsgi.py           # tuotantokäynnistys
```

---

## English summary

OpenTicket is a simple, fully working helpdesk/ticketing system written in
Python (Flask + SQLAlchemy). It supports roles (user/agent/admin), tickets
with categories, priorities and statuses, threaded comments, file
attachments, SMTP email notifications and a Finnish/English interface. Run
locally with `pip install -r requirements.txt && python wsgi.py` or with
`docker compose up -d --build`. Licensed under GPL-3.0. Roadmap: reply-by-email
status updates (v1.1), ticket creation by email (v1.2).
