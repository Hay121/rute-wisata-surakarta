"""Mengambil matriks jarak jalan (meter) dan durasi (detik) dari OSRM.
Data koordinat berasal dari OpenStreetMap (Nominatim/Overpass)."""
import json, urllib.request, datetime

LOKASI = [
    ("Stasiun Solo Balapan",        -7.5570655, 110.8213016),
    ("Keraton Kasunanan Surakarta", -7.5780002, 110.8272800),
    ("Pura Mangkunegaran",          -7.5661670, 110.8230453),
    ("Pasar Gede Hardjonagoro",     -7.5690998, 110.8318495),
    ("Benteng Vastenburg",          -7.5721220, 110.8312357),
    ("Pasar Klewer",                -7.5755124, 110.8265339),
    ("Kampung Batik Laweyan",       -7.5699639, 110.7968624),
    ("Kampung Batik Kauman",        -7.5727276, 110.8274338),
    ("Museum Radya Pustaka",        -7.5686610, 110.8144172),
    ("Taman Balekambang",           -7.5530315, 110.8085022),
    ("Solo Safari",                 -7.5639563, 110.8586044),
    ("Masjid Raya Sheikh Zayed",    -7.5548734, 110.8267627),
    ("Lokananta",                   -7.5577192, 110.7959002),
    ("Museum Batik Danar Hadi",     -7.5687599, 110.8163702),
    ("Monumen Pers Nasional",       -7.5650383, 110.8180207),
]

def main():
    coords = ";".join(f"{lon},{lat}" for _, lat, lon in LOKASI)
    url = (f"https://router.project-osrm.org/table/v1/driving/{coords}"
           "?annotations=distance,duration")
    data = json.load(urllib.request.urlopen(url, timeout=60))
    assert data["code"] == "Ok"
    hasil = {
        "diambil_pada_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "sumber": "OSRM demo server (profil driving), data jalan OpenStreetMap",
        "lokasi": [{"nama": n, "lat": la, "lon": lo} for n, la, lo in LOKASI],
        "jarak_m": [[round(x) for x in row] for row in data["distances"]],
        "durasi_s": [[round(x) for x in row] for row in data["durations"]],
        "snap_m": [round(w["distance"], 1) for w in data["sources"]],
        "snap_jalan": [w["name"] for w in data["sources"]],
    }
    json.dump(hasil, open("data_surakarta.json", "w"), indent=1, ensure_ascii=False)
    print("OK", hasil["diambil_pada_utc"])

if __name__ == "__main__":
    main()
