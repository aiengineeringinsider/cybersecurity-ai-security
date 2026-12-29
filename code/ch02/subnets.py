"""Show whether two hosts talk directly or through the gateway."""
from ipaddress import ip_address, ip_interface


def path(source: str, destination: str) -> str:
    """source has a prefix (10.10.20.21/24); destination is an address."""
    network = ip_interface(source).network
    if ip_address(destination) in network:
        return f"direct: {network} is shared, so the firewall sees nothing"
    return f"through the gateway: {destination} is outside {network}"


if __name__ == "__main__":
    for source, destination in [
        ("10.10.20.21/24", "10.10.20.10"),
        ("10.10.20.21/24", "10.10.30.10"),
        ("10.10.20.21/16", "10.10.30.10"),   # a wrong prefix hides the DMZ
    ]:
        print(f"{source:16} -> {destination:12} {path(source, destination)}")
