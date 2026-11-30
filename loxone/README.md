# Loxone

**Hinweis / Note:** Diese Anleitung wurde noch nicht an einem echten Miniserver geprüft. / This guide has not yet been verified on a real Miniserver. Please test and report back.

## Deutsch

Mit einem **Virtuellen HTTP-Eingang** liest der Miniserver die Zahl der offenen Fahrten (Fahrten, die noch zugeordnet werden müssen). AutoLogg akzeptiert Basic-Auth, wobei der Benutzername beliebig ist und das Passwort der Schlüssel; ist das Passwort leer, gilt der Benutzername als Schlüssel.

1. Schlüssel in AutoLogg erzeugen (App/Web → Einstellungen → API-Zugang), Berechtigung `trips:read`.
2. In Loxone Config einen **Virtuellen Eingang** anlegen, Eigenschaft **Adresse (URL)**:
   `https://key:<SCHLÜSSEL>@api.autologg.com/v2/public/v1/trips?open=true&page_size=1`
   (`<SCHLÜSSEL>` = `al_live_…`). Den Schlüssel nicht in Dateien ablegen, die weitergegeben werden.
3. **Abfragezyklus** auf mindestens 300 Sekunden setzen (Limit: 100 Aufrufe pro Stunde für alle Schlüssel zusammen).
4. Darunter einen **Virtuellen HTTP-Eingang-Befehl** anlegen, **Befehlserkennung**: `"total":\v`
   (`\v` steht für den gelesenen Zahlenwert. Die Antwort ist JSON; je nach Formatierung muss die Zeichenfolge vor `\v` ggf. um ein Leerzeichen ergänzt werden: `"total": \v`.)
5. Den Befehl mit Anzeige oder Logik verbinden, z. B. „Offene Fahrten > 0“ als Hinweis.

Wenn der Miniserver HTTPS mit der Zertifikatskette nicht akzeptiert, bitte zunächst die Firmware aktualisieren.

## English

A **Virtual HTTP Input** lets the Miniserver read the number of open trips (trips that still need to be assigned). AutoLogg accepts Basic auth: the user name is arbitrary and the password is the key; if the password is empty, the user name is taken as the key.

1. Create a key in AutoLogg (app/web → Settings → API access) with `trips:read`.
2. In Loxone Config add a **Virtual Input** and set the **address (URL)**:
   `https://key:<KEY>@api.autologg.com/v2/public/v1/trips?open=true&page_size=1`
   (`<KEY>` = `al_live_…`). Do not store the key in files you share.
3. Set the **polling cycle** to at least 300 seconds (limit: 100 calls per hour for all keys together).
4. Below it add one **Virtual HTTP Input command** with the **command recognition** string `"total":\v`
   (`\v` is the numeric value to read. The answer is JSON; depending on its formatting you may need a space before `\v`: `"total": \v`.)
5. Connect the command to a display or logic, for example "open trips > 0" as a reminder.

If the Miniserver rejects the HTTPS certificate chain, update its firmware first.
