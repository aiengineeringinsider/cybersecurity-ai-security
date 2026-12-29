"""Follow 'cd' commands, and never leave the permitted folder."""


def cd(current, target, root="/srv/files"):
    parts = [] if target.startswith("/") else current.strip("/").split("/")
    for part in target.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
        else:
            parts.append(part)
    result = "/" + "/".join(p for p in parts if p)
    if result != root and not result.startswith(root + "/"):
        raise PermissionError(result)
    return result
