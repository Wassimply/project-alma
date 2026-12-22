"""Fetch public Tunisian seismograms separately from the discharge benchmark."""

from catalog import download
from concurrent.futures import ThreadPoolExecutor

STATIONS = ["TAMR", "TATN", "THTN"]
BASE = "https://geofon.gfz.de/fdsnws/"

DATES = ["2014-05-02", "2014-01-02", "2014-08-02"]


def fetch(station):
    for date in DATES:
        try:
            params = dict(
                net="TT",
                sta=station,
                loc="00",
                cha="HH?",
                starttime=date + "T00:00:00",
                endtime=date + "T06:00:00",
            )
            file = download(
                station + date + ".mseed", BASE + "dataselect/1/query", params=params
            )
            print(station, date, file.stat().st_size, flush=True)
        except ValueError:
            print(station, date, "no coverage")


if __name__ == "__main__":
    download(
        "tt_gfz.txt",
        BASE + "availability/1/extent",
        params={"net": "TT", "format": "text"},
    )
    with ThreadPoolExecutor(3) as p:
        list(p.map(fetch, STATIONS))
