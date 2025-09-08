# myauthenticator.py
from jupyterhub.auth import Authenticator

class StaticAuthenticator(Authenticator):
    valid_user = "foobar"
    valid_pwd = "barfoo"

    async def authenticate(self, handler, data):
        u = (data.get("username") or "").strip()
        p = data.get("password") or ""
        if u == self.valid_user and p == self.valid_pwd:
            return {"name": u}  # or simply: u
        return None