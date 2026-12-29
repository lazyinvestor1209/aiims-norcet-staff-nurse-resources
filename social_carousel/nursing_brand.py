"""Nursing-only display identity; never grants authorization by username alone.

The existing owner-supplied Graph account ID remains immutable during rename.
Preview runs have no account/network access: display the last confirmed legacy
handle. Live publishers bind only a direct, exact ID + permitted handle response.
"""
ACCOUNT_ID = "17841425951616122"
LEGACY_USERNAME = "sarkaripe.nursing"
NEW_USERNAME = "justmockai.nursing"
ALLOWED_USERNAMES = frozenset((LEGACY_USERNAME, NEW_USERNAME))
DOMAIN = "www.justmockai.com"
URL = "https://" + DOMAIN + "/"
TELEGRAM = "https://t.me/sarkaripenursing"
NAVY = "#163B66"
VIOLET = "#6D28D9"
VIOLET_DARK = "#C4B5FD"
HASHTAG = "#JustMockAINursing"
_verified_username = None


def confirmed_username(account_id, username):
    if (str(account_id) != ACCOUNT_ID or not isinstance(username, str)
            or username.lower() not in ALLOWED_USERNAMES):
        raise RuntimeError("Token is not for the immutable Nursing Instagram account.")
    return username.lower()


def bind_verified_username(account_id, username):
    global _verified_username
    _verified_username = confirmed_username(account_id, username)
    return _verified_username


def current_username():
    return _verified_username or LEGACY_USERNAME


def handle():
    return "@" + current_username()
