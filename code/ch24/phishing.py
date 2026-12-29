"""Read a saved email (.eml) and list the signs of phishing. It opens no link and no file."""
import re
import sys
from difflib import SequenceMatcher
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from urllib.parse import urlsplit

OURS = "tidewell.example"
RISKY = (".exe", ".js", ".vbs", ".scr", ".iso", ".lnk", ".html", ".htm", ".docm", ".xlsm")
PRESSURE = re.compile(r"\b(urgent|immediately|within 24 hours|suspended|final notice)\b", re.I)


class Links(HTMLParser):
    """Collect pairs of (visible text, real address)."""
    def __init__(self):
        super().__init__()
        self.found, self.href, self.text = [], None, ""

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href, self.text = dict(attrs).get("href") or "", ""

    def handle_data(self, data):
        self.text += data

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.found.append((self.text.strip(), self.href))
            self.href = None


def host(url):
    return (urlsplit(url if "//" in url else "//" + url).hostname or "").lower()


def domain(header):
    return parseaddr(str(header or ""))[1].rpartition("@")[2].lower()


def similar(name):
    """True for a name that is almost ours, such as tidewe11.example."""
    ours = name == OURS or name.endswith("." + OURS)
    return bool(name) and not ours and SequenceMatcher(None, name, OURS).ratio() > 0.85


def signs(raw):
    mail = BytesParser(policy=policy.default).parsebytes(raw)
    found, sender, reply = [], domain(mail["From"]), domain(mail["Reply-To"])
    # Trust only the result that your own mail server wrote. It is the first one.
    results = str(mail["Authentication-Results"] or "").lower()
    for check in ("spf", "dkim", "dmarc"):
        if not re.search(rf"\b{check}=pass\b", results):
            found.append((2, f"{check.upper()} did not pass"))
    if reply and reply != sender:
        found.append((2, f"answers go to {reply}, not to {sender}"))
    if similar(sender):
        found.append((3, f"the sender {sender} looks like {OURS}"))
    body = mail.get_body(preferencelist=("html", "plain"))
    text = body.get_content() if body else ""
    links = Links()
    links.feed(text)
    for shown, real in links.found:
        if re.match(r"(https?://)?[\w.-]+\.\w+(/|$)", shown) and host(shown) != host(real):
            found.append((3, f"a link shows {host(shown)} and opens {host(real)}"))
        if similar(host(real)) or "xn--" in host(real):
            found.append((3, f"a link opens the similar name {host(real)}"))
    for part in mail.iter_attachments():
        name = (part.get_filename() or "").lower()
        if name.endswith(RISKY):
            found.append((3, f"risky attachment {name}"))
    if PRESSURE.search(re.sub(r"<[^>]+>", " ", text) + " " + str(mail["Subject"] or "")):
        found.append((1, "words that create pressure"))
    return found


def verdict(found):
    total = sum(points for points, _ in found)
    return "phishing likely" if total >= 5 else "a person must look" if total >= 2 else "no strong sign"


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, "rb") as handle:
            result = signs(handle.read())
        print(f"{path}: {verdict(result)}")
        for points, reason in result:
            print(f"  +{points} {reason}")
