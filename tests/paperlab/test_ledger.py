from paperlab import ledger, sources


def test_many_monthly_files_become_one_line_and_any_change_shows(monkeypatch):
    def used(changed=None):
        files = {f"https://x.y/data/futures/um/monthly/klines/A/5m/A-5m-{k}.zip": "a" * 63 + str(k % 10) for k in range(80)}
        files |= {"https://x.y/data/futures/um/monthly/fundingRate/A/A-1.zip": "b", "https://x.y/other/file.csv": "c"}
        files |= {} if changed is None else {changed: "d"}
        monkeypatch.setattr(sources, "_used", {url: {"url": url, "sha256": sha, "bytes": 10, "retrieved": "2026-01-01"} for url, sha in files.items()})
        ledger.shorten()
        ledger.shorten()  # a second time changes nothing
        return dict(sources._used)

    found = used()
    together = "https://x.y/data/futures/um/monthly/klines/"
    assert len(found) == 3 and found[together]["files"] == 80 and found[together]["bytes"] == 800
    assert used("https://x.y/data/futures/um/monthly/klines/A/5m/A-5m-7.zip")[together]["sha256"] != found[together]["sha256"]
