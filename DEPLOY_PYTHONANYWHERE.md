# Asennus PythonAnywherelle (ilmainen taso)

Tämä ohje vie OpenTicketin [PythonAnywhere](https://www.pythonanywhere.com):n
ilmaiselle tilille. Sovellus on **aina päällä**, ei nukahda, ei vaadi korttia.
Kokeilu on tehty ~30–60 minuutissa, ja myöhempi siirto GCP:hen on pelkkä
datakopio (ks. `DEPLOY_GCP.md`).

## Ilmaisentasorajat lyhyesti

- Web-sovellus osoitteessa `OMATUNNUS.pythonanywhere.com` (ei omaa domainia)
- 512 Mt levyä (liitteet kuluttavat tilaa — sopii pilottiin/opetukseen)
- Lähtevät yhteydet whitelistattu (Gmailin SMTP toimii)
- Web-sovellus ladataan manuaalisesti uudelleen päivitysten jälkeen

## 1. Tilin luonti

Luo ilmainen tili osoitteessa https://www.pythonanywhere.com (Beginner-tila).

## 2. Koodin kloonaus

Avaa **Consoles → Bash** ja aja:

```bash
cd ~
git clone https://github.com/hlkeuda/openticket.git
```

## 3. Virtuaaliympäristö ja riippuvuudet

```bash
mkvirtualenv --python=python3.10 openticket
pip install -r ~/openticket/requirements.txt
```

(Huom: `waitress`-riippuvuus on turha täällä, mutta asentuu ongelmitta.)

## 4. Datahakemisto

Pidä tietokanta ja liitteet koodihakemiston **ulkopuolella**, jotta
`git pull` ei häiritse dataa:

```bash
mkdir -p ~/data
```

## 5. Web-sovelluksen luonti

1. **Web → Add a new web app → Manual configuration → Python 3.10**
2. **Virtualenv**: kirjoita poluksi `/home/OMATUNNUS/.virtualenvs/openticket`
3. **Source code / Working directory**: `/home/OMATUNNUS/openticket`

## 6. WSGI-tiedosto

Avaa **Web → WSGI configuration file** (polku on
`/var/www/OMATUNNUS_pythonanywhere_com_wsgi.py`), tyhjennä se ja kirjoita:

```python
import os
import sys

os.environ.setdefault("DATA_DIR", "/home/OMATUNNUS/data")
os.environ.setdefault("SECRET_KEY", "vaihda-tama-pitkaksi-satunnaiseksi-merkkijonoksi")
os.environ.setdefault("ADMIN_EMAILS", "sinun.sahkoposti@example.com")
os.environ.setdefault("BASE_URL", "https://OMATUNNUS.pythonanywhere.com")

sys.path.insert(0, "/home/OMATUNNUS/openticket")

from wsgi import app as application
```

→ **Web → Reload**

## 7. Ensimmäinen kirjautuminen

Avaa `https://OMATUNNUS.pythonanywhere.com`, rekisteröidy
`ADMIN_EMAILS`-osoitteella → saat automaattisesti ylläpitäjän roolin
(rollo vaihtuu myös Ylläpito-paneelista muiltakin käyttäjiltä).

## 8. Sähköposti-ilmoitukset (valinnainen)

Lisää WSGI-tiedostoon ennen `from wsgi import app` -riviä:

```python
os.environ.setdefault("MAIL_ENABLED", "1")
os.environ.setdefault("MAIL_HOST", "smtp.gmail.com")
os.environ.setdefault("MAIL_PORT", "587")
os.environ.setdefault("MAIL_USER", "sinun.tili@gmail.com")
os.environ.setdefault("MAIL_PASSWORD", "sovellussalasana-ei-tavallinen-salasana")
os.environ.setdefault("MAIL_FROM", "sinun.tili@gmail.com")
```

Gmail vaatii [sovellussalasanan](https://myaccount.google.com/apppasswords)
(2-vaiheinen todennus päälle).

## 9. Päivitykset

```bash
cd ~/openticket
git pull
pip install -r requirements.txt
touch /var/www/OMATUNNUS_pythonanywhere_com_wsgi.py   # laukaisee reloadin
```

## 10. Varmuuskopio

PythonAnywhere hoitaa alustan varmuuskopiot, mutta omat kopiot ovat aina
hyvä tapa. Immaisella tililla voit ajaa Cron-tehtävänä (Tasks → Cron):

```bash
tar czf ~/openticket-backup-$(date +\%F).tgz -C ~ data/
```

ja ladata tiedoston säännöllisesti itsellesi (tai siirtää rclonella
Cloudflare R2:een kuten `DEPLOY_GCP.md`:ssä kuvataan).
