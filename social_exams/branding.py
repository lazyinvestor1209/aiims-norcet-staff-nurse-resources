"""JustMockAI Exams artwork and verified in-flight profile identity.

The legacy and renamed profile are the same authorized asset, not a second
account. Offline previews use the legacy handle until the actual profile has
been renamed and verified by Meta. No environment override can invent a handle.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path
from PIL import Image
import subprocess,tempfile
import approved_template as t

NAME="JustMockAI"
DOMAIN="www.justmockai.com"
LEGACY_ACCOUNT="sarkaripe.exams"
RENAMED_ACCOUNT="justmockai.exams"
EXACT_EXAMS_ID="17841476010893269"
WORDMARK_NAVY="#163B66"
AI_VIOLET="#6D28D9"
AI_DARK="#C4B5FD"
_PROFILE=ContextVar("exams_verified_profile",default=LEGACY_ACCOUNT)

def permitted_username(user,username):
    if not isinstance(username,str):return False
    return user==EXACT_EXAMS_ID and username.lower() in (LEGACY_ACCOUNT,RENAMED_ACCOUNT)

@contextmanager
def verified_profile(user,username):
    if not permitted_username(user,username):
        raise RuntimeError("Exams profile identity not verified.")
    token=_PROFILE.set(username.lower())
    try:yield
    finally:_PROFILE.reset(token)

def current_handle():return "@"+_PROFILE.get()

@lru_cache(maxsize=1)
def _site_logo():
    # Same repository-native favicon as the actual site; no external fetch or
    # change to the shared Nursing template or the historic assets.
    svg=Path(__file__).resolve().parents[1]/"website"/"favicon.svg"
    with tempfile.TemporaryDirectory() as tmp:
        png=Path(tmp)/"logo.png"
        subprocess.run(["inkscape",str(svg),"--export-filename="+str(png),"--export-width=512","--export-height=512"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
        with Image.open(png) as img:return img.convert("RGBA").copy()

def paste_logo(im,x,y,size):
    img=_site_logo().resize((size,size),Image.Resampling.LANCZOS)
    im.paste(img,(x,y),img)

def wordmark_width(d,size):return t.tw(d,"JustMock",size,True)+t.tw(d,"AI",size,True)

def wordmark(d,x,y,size,plaque=False):
    # White plaque in dark header preserves exact navy + violet contrast,
    # without repainting the established Exams template.
    if plaque:t.rr(d,(x-10,y-9,x+wordmark_width(d,size)+11,y+size+9),9,"#FFFFFF")
    t.tx(d,(x,y),"JustMock",size,WORDMARK_NAVY,True)
    t.tx(d,(x+t.tw(d,"JustMock",size,True),y),"AI",size,AI_VIOLET,True)
