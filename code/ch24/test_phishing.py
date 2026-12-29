from pathlib import Path
from phishing import signs, similar, verdict
HERE = Path(__file__).parent / "samples"
HEAD = (b"From: a@partner.example\nTo: b@tidewell.example\nSubject: Report\n"
        b"Authentication-Results: mx; spf=pass; dkim=pass; dmarc=pass\nMIME-Version: 1.0\n")
def read(name): return signs((HERE / name).read_bytes())
def test_phishing():
    found = read("invoice.eml")
    assert verdict(found) == "phishing likely"
    text = " ".join(r for _, r in found)
    assert "looks like" in text and "opens login.mail-check.example" in text and "answers go to" in text
def test_normal(): assert read("newsletter.eml") == [] and verdict([]) == "no strong sign"
def test_similar():
    assert similar("tidewe11.example") and similar("tidewel1.example")
    assert not similar("tidewell.example") and not similar("mail.tidewell.example") and not similar("bank.example")
def test_plain_text_link_is_ok():
    assert signs(HEAD + b"Content-Type: text/html\n\n<a href='https://partner.example/x'>Read more</a>") == []
def test_attachment():
    body = (b"Content-Type: multipart/mixed; boundary=X\n\n--X\nContent-Type: text/plain\n\nHi\n--X\n"
            b"Content-Type: application/octet-stream\nContent-Disposition: attachment; filename=Bill.html\n\nx\n--X--\n")
    assert signs(HEAD + body) == [(3, "risky attachment bill.html")]
def test_missing_results(): assert len(signs(b"From: a@b.example\n\nHi")) == 3
