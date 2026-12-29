from dashboard import panels
P = panels()
def test_failed_total(): assert sum(P["failed logins per day"].values()) == 41
def test_new_devices(): assert len(P["logins from a new device"]) == 3
def test_backup(): assert len(P["sources of svc-backup"]) == 2
