"""Check a new password: length, known passwords, personal words, and simple patterns."""
import getpass
import re

KNOWN = {"password", "letmein", "welcome", "qwerty", "iloveyou", "summer", "admin"}
ROWS = ("abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiop", "asdfghjkl", "zxcvbnm")
SWAPS = str.maketrans("@430$1!5", "aaeosiis")  # P@$$w0rd is still "password"


def has_run(text, size=5):
    """True if the text has five neighbors in a row, such as 12345 or qwert."""
    pieces = [text[i:i + size] for i in range(len(text) - size + 1)]
    return any(p in row or p[::-1] in row for p in pieces for row in ROWS)


def problems(password, personal=(), second_factor=False):
    """Return a list of reasons to refuse the password. An empty list means accept."""
    found, low = [], password.lower()
    minimum = 8 if second_factor else 15
    if len(password) < minimum:
        found.append(f"shorter than {minimum} characters")
    plain = re.sub(r"[^a-z]", "", low.translate(SWAPS))
    core = re.sub(r"[^a-z]", "", low)
    if plain in KNOWN or core in KNOWN:
        found.append("a well-known password with small changes")
    if any(len(word) > 2 and word.lower() in low for word in personal):
        found.append("contains a name or a word about you")
    if has_run(low):
        found.append("contains a keyboard or number row")
    if len(set(low)) < 5:
        found.append("uses fewer than five different characters")
    return found


if __name__ == "__main__":
    result = problems(getpass.getpass("Password to test: "), personal=("tidewell",))
    print("\n".join("- " + r for r in result) or "No problem found.")
