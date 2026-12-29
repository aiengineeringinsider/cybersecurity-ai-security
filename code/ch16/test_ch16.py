import sqlite3
import pytest
from shop import NotFound, order_for, profile_change, public_address, review_page, search
@pytest.fixture
def db():
    d = sqlite3.connect(":memory:")
    d.executescript("""CREATE TABLE orders(id, owner, item); INSERT INTO orders VALUES(1,'ana','lamp'),(2,'ben','desk');
      CREATE TABLE products(item, price, created); INSERT INTO products VALUES('lamp',9,2),('desk',5,1),('O''Brien chair',7,3);""")
    return d
def test_owner(db):
    assert order_for(db, "ana", 1)["item"] == "lamp"
    for other in (2, 99):
        with pytest.raises(NotFound): order_for(db, "ana", other)
def test_special_characters_are_only_text(db):
    assert search(db, "O'Brien") == [("O'Brien chair",)] and search(db, "' OR 1=1 --") == []
def test_sort_list(db):
    assert [r[0] for r in search(db, "", "price")][0] == "desk"
    with pytest.raises(KeyError): search(db, "", "price; DROP TABLE orders")
def test_page_encodes():
    page = review_page("<b>Ana</b>", '<img src=x onerror="x()">'); assert "<img" not in page and "<b>" not in page
def test_profile():
    assert profile_change({"name": "O'Brien"})
    for bad in ({"is_admin": True}, {"name": ""}, {"postcode": "<x>"}, {"name": 5}):
        with pytest.raises(ValueError): profile_change(bad)
def to(*ips): return lambda host, port: [(0, 0, 0, "", (ip, port)) for ip in ips]
def test_public_is_permitted(): assert public_address("https://img.example/a.png", to("93.184.216.34")) == "93.184.216.34"
@pytest.mark.parametrize("ips", [["127.0.0.1"], ["169.254.169.254"], ["10.0.0.5"], ["::1"], ["fd00::1"], ["93.184.216.34", "10.0.0.5"], ["::ffff:10.0.0.5"], ["0.0.0.0"], ["100.64.0.1"], []])
def test_internal_is_refused(ips):
    with pytest.raises(ValueError): public_address("https://x.example/", to(*ips))
@pytest.mark.parametrize("url", ["http://x.example/", "file:///etc/hosts", "https://x.example:8443/", "https:///a"])
def test_other_schemes(url):
    with pytest.raises(ValueError): public_address(url, to("93.184.216.34"))
