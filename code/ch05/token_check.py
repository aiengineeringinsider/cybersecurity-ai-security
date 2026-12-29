"""Check a token from the identity provider: signature, issuer, audience, time, and role."""

import jwt  # PyJWT


class TokenChecker:
    def __init__(self, issuer, audience, keys):
        """keys: a jwt.PyJWKClient, or any object with get_signing_key_from_jwt()."""
        self.issuer, self.audience, self.keys = issuer, audience, keys

    def claims(self, token):
        key = self.keys.get_signing_key_from_jwt(token).key
        return jwt.decode(
            token,
            key,
            algorithms=["RS256"],  # a fixed list, never the value from the token
            issuer=self.issuer,
            audience=self.audience,
            leeway=30,
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
        )

    def has_role(self, token, role):
        try:
            claims = self.claims(token)
        except jwt.PyJWTError:
            return False  # any problem means no access
        return role in claims.get("realm_access", {}).get("roles", [])
