"""Parse 'user=ana;device={os=mac;id=7}' into nested dictionaries."""


def parse(text, max_depth=10):
    def block(i, depth):
        if depth > max_depth:
            raise ValueError("too deep")
        result = {}
        while i < len(text) and text[i] != "}":
            equals = text.find("=", i)
            if equals < 0:
                raise ValueError(f"no value at position {i}")
            key, i = text[i:equals].strip(), equals + 1
            if not key or key in result:
                raise ValueError(f"empty or repeated key: {key!r}")
            if text[i:i + 1] == "{":
                result[key], i = block(i + 1, depth + 1)
                if text[i:i + 1] != "}":
                    raise ValueError("a block is not closed")
                i += 1
            else:
                end = min(p for p in (text.find(";", i), text.find("}", i), len(text)) if p >= 0)
                result[key], i = text[i:end].strip(), end
            if text[i:i + 1] == ";":
                i += 1
        return result, i

    result, end = block(0, 0)
    if end != len(text):
        raise ValueError("a block closes twice")
    return result
