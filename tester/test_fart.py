import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "vakt"))
from fart import rakna

MIN = 60000
NU = 1_800_000_000_000
v = lambda u, b="Butik": {"url": u, "butik": b, "namn": u, "nyckel": "N|en|box"}
larm = lambda t, *u: [{"id": "x", "tid": t, "butik": "Butik", "varor": [v(x) for x in u]}]


def test_slut_efter_tva_rundor():
    m = rakna({}, larm(NU, "a"), [v("a")], [], {"Butik"}, NU)
    assert list(m["oppna"]) == ["a"]
    m = rakna(m, larm(NU, "a"), [], [v("a")], {"Butik"}, NU + 30 * MIN)
    assert m["slut"] == []
    m = rakna(m, larm(NU, "a"), [], [], {"Butik"}, NU + 40 * MIN)
    assert m["slut"][0][4] == 30 and not m["oppna"]
    # Samma larm får inte starta klockan igen.
    assert not rakna(m, larm(NU, "a"), [v("a")], [], {"Butik"}, NU + 50 * MIN)["oppna"]


def test_butiken_svarade_inte():
    m = rakna({}, larm(NU, "a"), [v("a")], [], {"Butik"}, NU)
    for i in range(1, 5):
        m = rakna(m, [], [], [], set(), NU + i * 10 * MIN)
    assert m["oppna"] and not m["slut"]


def test_halva_butiken_borta_ar_ett_fel():
    alla = [v(str(i)) for i in range(20)]
    m = rakna({}, larm(NU, "1"), alla, alla, {"Butik"}, NU)
    m = rakna(m, [], [], alla, {"Butik"}, NU + 10 * MIN)
    assert m["oppna"]["1"][4] == 0


def test_tillbaka_nollar():
    m = rakna({}, larm(NU, "a"), [v("a")], [], {"Butik"}, NU)
    m = rakna(m, [], [], [v("a")], {"Butik"}, NU + 10 * MIN)
    m = rakna(m, [], [v("a")], [], {"Butik"}, NU + 20 * MIN)
    assert m["oppna"]["a"][4] == 0
