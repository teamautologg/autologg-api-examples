# Loxone

**Hinweis / Note:** Diese Anleitung wurde noch nicht an einem echten Miniserver geprüft. / This guide has not yet been verified on a real Miniserver. Please test and report back.

## Deutsch

Mit einem **Virtuellen HTTP-Eingang** liest der Miniserver Werte aus dem Fahrzeugstatus. AutoLogg akzeptiert Basic-Auth, wobei der Benutzername beliebig ist und das Passwort der Schlüssel; ist das Passwort leer, gilt der Benutzername als Schlüssel.

1. Schlüssel in AutoLogg erzeugen (App/Web → Einstellungen → API-Zugang), Berechtigung `vehicles:read`.
2. In Loxone Config einen **Virtuellen Eingang** anlegen, Eigenschaft **Adresse (URL)**:
   `https://key:<SCHLÜSSEL>@api.autologg.com/v2/public/v1/vehicles/<ID>/status`
   (`<ID>` = Fahrzeug-ID, `<SCHLÜSSEL>` = `al_live_…`). Den Schlüssel nicht in Dateien ablegen, die weitergegeben werden.
3. **Abfragezyklus** auf mindestens 300 Sekunden setzen (Limit: 2 Aufrufe/s, 10.000/Tag).
4. Darunter zwei **Virtuelle HTTP-Eingang-Befehle** anlegen, **Befehlserkennung**:
   - Kilometerstand: `"odometer_km":\v`
   - Offene Fahrten: `"open_trips":\v`
   (`\v` steht für den gelesenen Zahlenwert. Die Antwort ist JSON; je nach Formatierung der Antwort muss die Zeichenfolge vor `\v` ggf. um ein Leerzeichen ergänzt werden: `"odometer_km": \v`.)
5. Die Befehle mit Anzeige oder Logik verbinden, z. B. „Fahrten offen > 0“ als Hinweis.

Wenn der Miniserver HTTPS mit der Zertifikatskette nicht akzeptiert, bitte zunächst die Firmware aktualisieren.

## English

A **Virtual HTTP Input** lets the Miniserver read values from the vehicle status. AutoLogg accepts Basic auth: the user name is arbitrary and the password is the key; if the password is empty, the user name is taken as the key.

1. Create a key in AutoLogg (app/web → Settings → API access) with `vehicles:read`.
2. In Loxone Config add a **Virtual Input** and set the **address (URL)**:
   `https://key:<KEY>@api.autologg.com/v2/public/v1/vehicles/<ID>/status`
   (`<ID>` = vehicle id, `<KEY>` = `al_live_…`). Do not store the key in files you share.
3. Set the **polling cycle** to at least 300 seconds (limit: 2 calls/s, 10,000/day).
4. Below it add two **Virtual HTTP Input commands** with these **command recognition** strings:
   - Odometer: `"odometer_km":\v`
   - Open trips: `"open_trips":\v`
   (`\v` is the numeric value to read. The answer is JSON; depending on its formatting you may need a space before `\v`: `"odometer_km": \v`.)
5. Connect the commands to a display or logic, for example "open trips > 0" as a reminder.

If the Miniserver rejects the HTTPS certificate chain, update its firmware first.
