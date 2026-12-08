"""Simple dictionary based translations (fi / en).

Kept intentionally dependency-free so students can read and extend it.
Usage in templates: {{ t('New ticket') }}
"""
from flask import session

TRANSLATIONS = {
    "fi": {
        "OpenTicket": "OpenTicket",
        "Log in": "Kirjaudu",
        "Log out": "Kirjaudu ulos",
        "Register": "Rekisteröidy",
        "Email": "Sähköposti",
        "Password": "Salasana",
        "Name": "Nimi",
        "Dashboard": "Etusivu",
        "Tickets": "Tiketit",
        "New ticket": "Uusi tiketti",
        "Subject": "Otsikko",
        "Description": "Kuvaus",
        "Category": "Kategoria",
        "Priority": "Prioriteetti",
        "Status": "Tila",
        "Created": "Luotu",
        "Updated": "Päivitetty",
        "Created by": "Luonut",
        "Assignee": "Käsittelijä",
        "Unassigned": "Käsittelemättä",
        "Comments": "Kommentit",
        "Add comment": "Lisää kommentti",
        "Send": "Lähetä",
        "Save": "Tallenna",
        "Cancel": "Peruuta",
        "Search": "Haku",
        "Search…": "Hae tikettejä…",
        "All": "Kaikki",
        "Open": "Avoin",
        "In progress": "Työn alla",
        "Waiting for customer": "Odotetaan asiakasta",
        "Resolved": "Ratkaistu",
        "Closed": "Suljettu",
        "General": "Yleinen",
        "Hardware": "Laitteisto",
        "Software": "Ohjelmisto",
        "Network": "Verkko",
        "Account": "Tunnukset",
        "Other": "Muu",
        "Low": "Matala",
        "Normal": "Normaali",
        "High": "Korkea",
        "Urgent": "Kiireellinen",
        "Attachments": "Liitteet",
        "Attach files": "Liitä tiedostoja",
        "Download": "Lataa",
        "Users": "Käyttäjät",
        "Role": "Rooli",
        "User": "Käyttäjä",
        "Agent": "Käsittelijä",
        "Admin": "Ylläpitäjä",
        "Admin panel": "Ylläpito",
        "My tickets": "Omat tikettini",
        "No tickets found": "Tikettejä ei löytynyt",
        "Invalid email or password": "Väärä sähköposti tai salasana",
        "Email already registered": "Sähköposti on jo rekisteröity",
        "This field is required": "Tämä kenttä on pakollinen",
        "Ticket created": "Tiketti luotu",
        "Ticket updated": "Tiketti päivitetty",
        "Comment added": "Kommentti lisätty",
        "Change status": "Muuta tilaa",
        "Assign to": "Osoita käsittelijälle",
        "Assign": "Osoita",
        "Yourself": "Sinä",
        "back to tickets": "takaisin tiketteihin",
        "Language": "Kieli",
        "Settings": "Asetukset",
        "changed the status to": "vaihtoi tilaksi",
        "assigned the ticket to": "osoitti tiketin käsittelijälle",
        "unassigned the ticket": "poisti käsittelijän",
        "Staff": "Henkilökunta",
        "Customers": "Asiakkaat",
        "Total": "Yhteensä",
        "Welcome": "Tervetuloa",
        "open tickets": "avoimaa tikettiä",
        "waiting tickets": "asiakasta odottavaa",
        "resolved today": "ratkaistu tänään",
        "Latest activity": "Viimeisin toiminta",
        "You have no tickets yet": "Sinulla ei vielä ole tikettejä",
        "Create your first ticket": "Luo ensimmäinen tikettisi",
        "mark as resolved": "merkitse ratkaistuksi",
        "Confirm": "Vahvista",
    },
    "en": {},
}


def translate(text, lang):
    if lang == "fi":
        return TRANSLATIONS["fi"].get(text, text)
    return text


def t(text):
    from flask import current_app

    lang = session.get("lang", current_app.config["DEFAULT_LANG"])
    return translate(text, lang)
