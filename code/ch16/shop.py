"""Five safe patterns for a web application. Each one stops a full class of faults."""

import html
import ipaddress
import re
import socket
from urllib.parse import urlsplit


class NotFound(Exception):
    pass


def order_for(db, user_id, order_id):
    """Access: the owner is a part of the query, so nobody can forget the check."""
    row = db.execute(
        "SELECT id, item FROM orders WHERE id = ? AND owner = ?", (order_id, user_id)
    ).fetchone()
    if row is None:
        raise NotFound  # the same answer for "not yours" and "does not exist"
    return {"id": row[0], "item": row[1]}


SORT = {"date": "created", "price": "price"}


def search(db, text, sort="date"):
    """Injection: values are parameters, and a column name comes from a fixed list."""
    return db.execute(
        f"SELECT item FROM products WHERE item LIKE ? ORDER BY {SORT[sort]}",
        (f"%{text}%",),
    ).fetchall()


def review_page(name, text):
    """XSS: encode at the exit. A template engine does this for each value."""
    return f"<h2>{html.escape(name)}</h2><p>{html.escape(text)}</p>"


PROFILE = {
    "name": lambda v: isinstance(v, str) and 0 < len(v) <= 80,
    "postcode": lambda v: isinstance(v, str) and re.fullmatch(r"[A-Z0-9 -]{3,10}", v),
}


def profile_change(body):
    """Input: accept only known fields, so that nobody can send is_admin."""
    unknown = set(body) - set(PROFILE)
    wrong = [k for k, v in body.items() if k in PROFILE and not PROFILE[k](v)]
    if unknown or wrong:
        raise ValueError(f"not accepted: {sorted(unknown) + sorted(wrong)}")
    return body


def public_address(url, resolve=socket.getaddrinfo):
    """SSRF: return the address to connect to, or refuse. Connect to this address only."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.port not in (None, 443):
        raise ValueError("only https on port 443")
    found = {ipaddress.ip_address(r[4][0]) for r in resolve(parts.hostname, 443)}
    if not found or not all(a.is_global and not a.is_multicast for a in found):
        raise ValueError("this name leads to an internal address")
    return str(sorted(found, key=str)[0])
