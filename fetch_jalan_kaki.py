"""Mengambil matriks jarak dan waktu jalan kaki dari server FOSSGIS (routing.openstreetmap.de, profil foot)."""
import json, urllib.request
d = json.load(open("data_surakarta.json"))
coords = ";".join(f"{l['lon']},{l['lat']}" for l in d["lokasi"])
url = f"https://routing.openstreetmap.de/routed-foot/table/v1/driving/{coords}?annotations=distance,duration"
req = urllib.request.Request(url, headers={"User-Agent": "student-research-tsp/1.0"})
json.dump(json.load(urllib.request.urlopen(req, timeout=60)), open("fossgis_foot_raw.json", "w"))
print("tersimpan: fossgis_foot_raw.json")
