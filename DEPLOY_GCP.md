# Asennus Google Cloud Always Free -palvelimelle (e2-micro)

Tämä ohje vie OpenTicketin Google Cloudin **Always Free** -e2-micro-VM:lle
(1 vCPU, 1 Gt RAM, 30 Gt levy, alueet us-central1/us-east1/us-west1).
Always Free -VM **ei vanhene** ja pysyy pystyssä 24/7. Siirtyminen
PythonAnywhere:ltä on pelkkä datakopio (osio 6).

Alustana toimii mikä tahansa vastaava VM (esim. Hetzner/OVH) — ohje on
sama. Ainoa GCP-kohtainen osa on VM:n luonti (osio 1).

## 1. VM:n luonti

```bash
gcloud compute instances create openticket \
  --zone=us-central1-a \
  --machine-type=e2-micro \
  --image-family=debian-12 \
  --image-project=debian-cloud \
  --boot-disk-size=30GB \
  --tags=openticket
```

Avaa palomuurissa portit 80/443:

```bash
gcloud compute firewall-rules create allow-http --allow=tcp:80 --target-tags=openticket
gcloud compute firewall-rules create allow-https --allow=tcp:443 --target-tags=openticket
```

Kirjaudu: `gcloud compute ssh openticket --zone=us-central1-a`

## 2. Dockerin asennus

```bash
sudo apt-get update && sudo apt-get install -y docker.io docker-compose-v2 git rclone
sudo usermod -aG docker $USER
newgrp docker
```

## 3. Sovelluksen asennus

```bash
sudo mkdir -p /opt/openticket
sudo chown $USER /opt/openticket
git clone https://github.com/hlkeuda/openticket.git /opt/openticket
cd /opt/openticket
cp .env.example .env
nano .env    # täytä: SECRET_KEY, BASE_URL, ADMIN_EMAILS, DATA_DIR, SMTP-tiedot
sudo mkdir -p /opt/openticket/data
sudo chown -R 1000:1000 /opt/openticket/data   # Dockerin konttikäyttäjä
docker compose up -d --build
```

Sovellus on nyt pystyssä portissa 5000.

## 4. HTTPS Caddylla (suositeltu, jos sinulla on domain)

Osoita domainin A-tietue palvelimen IP:hen, luo `/opt/openticket/Caddyfile`:

```
tiketti.esimerkki.fi {
    reverse_proxy localhost:5000
}
```

Ja aja Caddy erillisenä containerina:

```bash
docker run -d --name caddy --restart unless-stopped \
  --network host \
  -v /opt/openticket/Caddyfile:/etc/caddy/Caddyfile \
  -v caddy_data:/data caddy:2
```

Caddy hakee ja uusii Let's Encrypt -sertifikaatin automaattisesti.
(Ilman domainia: palvelu vastaa `http://IP:5000` — opetuskäytössä riittävä,
yrityskäytössä suosittelen domainia.)

## 5. Yöllinen varmuuskopio Cloudflare R2:een

R2:n ilmaisraja on 10 Gt, eikä siitä makseta egress-maksuja.

1. Luo Cloudflare-tili ja R2-bucket `openticket-backups`
   (R2 API -token: Accounts → R2 → Manage API tokens).
2. Konfiguroi rclone palvelimella: `rclone config` → uusi remote,
   tyyppi **Cloudflare R2 (S3-compatible)**, nimi `r2`.
3. Testaa: `rclone lsd r2:`
4. Lisää cron-tehtävä:

```bash
crontab -e
# lisää tämä rivi (yhtenä rivinä):
0 3 * * * DB_PATH=/opt/openticket/data/openticket.db UPLOAD_DIR=/opt/openticket/data/uploads /opt/openticket/backup.sh >> /var/log/openticket-backup.log 2>&1
```

Aja ensimmäinen backup käsin ja varmista: `bash backup.sh` →
`rclone ls r2:openticket-backups/`

**Palautus** (testaa tämä kerran kuussa!): katso `restore.sh` — skripti
pysäyttää kontin, palauttaa tietokannan ja liitteet ja tekee
eheytystarkistuksen.

## 6. Siirtyminen PythonAnywhere:ltä (tai mistä tahansa)

```bash
# PythonAnywheren Bash-konsolissa:
cd ~
tar czf openticket-data.tgz data/

# GCP-palvelimella (kopioi tiedosto joko scp:llä tai selaimeen):
scp OMATUNNUS@OMATUNNUS.pythonanywhere.com:openticket-data.tgz /tmp/
cd /opt/openticket
docker compose stop openticket
tar xzf /tmp/openticket-data.tgz -C /opt/openticket/data --strip-components=1
mv /opt/openticket/data/openticket.db /opt/openticket/data/ 2>/dev/null || true
docker compose start openticket
```

Tarkista, että tiketit näkyvät — siirto on valmis. Sammuta
PythonAnywhere-sovellus vasta, kun olet varmistunut.

## 7. Valvonta

Ilmainen UptimeRobot (https://uptimerobot.com) pingaa
`https://tiketti.esimerkki.fi/` 5 min välein → s-postihälytys, jos palvelu
pysähtyy.

## Muistilista yrityskäyttöön

- [ ] Oma domain + HTTPS (Caddy, osio 4)
- [ ] `SECRET_KEY` on pitkä satunnainen merkkijono (ei oletusarvo)
- [ ] Backup ajossa (cron, osio 5) ja **palautus harjoiteltu**
- [ ] UptimeRobot-valvonta päällä
- [ ] `ADMIN_EMAILS` sisältää oikeat ylläpitäjät
- [ ] VM:n automaattipäivitykset: `sudo apt install unattended-upgrades`
