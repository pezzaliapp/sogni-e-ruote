"""Aggiorna estrazioni.csv dall'archivio pubblico lotto-data. Si ferma se i dati non tornano."""
import io, os, urllib.request, zipfile
URL = "https://raw.githubusercontent.com/robyzarra72/lotto-data/HEAD/storico.zip"
RUOTE = "BA CA FI GE MI NA PA RM TO VE RN".split()
FILE = "estrazioni.csv"

raw = urllib.request.urlopen(URL, timeout=60).read()
testo = zipfile.ZipFile(io.BytesIO(raw)).read("storico.txt").decode("ascii")
date = {}
for riga in testo.splitlines():
    if not riga.strip():
        continue
    giorno, ruota, *n = riga.split()
    n = [int(x) for x in n]
    if ruota not in RUOTE or len(n) != 5 or len(set(n)) != 5 or min(n) < 1 or max(n) > 90:
        raise SystemExit(f"Riga non valida: {riga}")
    date.setdefault(giorno.replace("/", "-"), {})[ruota] = " ".join(map(str, n))
nuovo = ["data," + ",".join(RUOTE)]
nuovo += [d + "," + ",".join(date[d].get(r, "") for r in RUOTE) for d in sorted(date)]
vecchio = open(FILE).read().splitlines() if os.path.exists(FILE) else nuovo[:1]
if nuovo[:len(vecchio)] != vecchio:
    raise SystemExit("L'archivio cambia estrazioni già presenti: controllare a mano.")
for riga in nuovo[len(vecchio):]:
    if len(vecchio) > 1 and "" in riga.split(","):
        raise SystemExit(f"Estrazione incompleta: {riga}")
with open(FILE, "w") as f:
    f.write("\n".join(nuovo) + "\n")
print(f"Nuove estrazioni: {len(nuovo) - len(vecchio)}. Ultima: {max(date)}")
