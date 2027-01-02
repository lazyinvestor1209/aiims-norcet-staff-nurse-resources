"""Bounded public source GET with typed, non-secret failure diagnostics."""
from urllib import request,error
import socket,ssl,time
class SourceUnavailable(RuntimeError):pass
class NoRedirect(request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):raise SourceUnavailable("REDIRECT_HELD")
def bounded_get(url,allowed,content_type,limit,*,opener=None,sleep=time.sleep):
 if url not in allowed:raise SourceUnavailable("URL_REJECTED")
 get=opener or request.build_opener(NoRedirect()).open
 for attempt in range(2):
  retry=False
  try:
   with get(request.Request(url,headers={"User-Agent":"JustMockAI-source-review/1.0","Accept":content_type}),timeout=12) as response:
    if response.geturl()!=url:raise SourceUnavailable("REDIRECT_HELD")
    if response.status!=200 or response.headers.get("Content-Type","").split(";")[0].strip().lower()!=content_type:raise SourceUnavailable("INVALID")
    raw=response.read(limit+1)
    if not raw or len(raw)>limit:raise SourceUnavailable("INVALID")
    return raw
  except SourceUnavailable:raise
  except error.HTTPError as e:
   code=e.code
   # Never retry access restrictions, redirects or unexpected client errors.
   kind="HTTP_403" if code==403 else "HTTP_429" if code==429 else "HTTP_5XX" if 500<=code<600 else "HTTP_OTHER"
   retry=kind in ("HTTP_429","HTTP_5XX")
  except (OSError,error.URLError) as e:
   reason=e.reason if isinstance(e,error.URLError) else e
   if isinstance(reason,ssl.SSLError):kind="TLS"
   elif isinstance(reason,(TimeoutError,socket.timeout)):kind="TIMEOUT";retry=True
   elif isinstance(reason,socket.gaierror):kind="DNS";retry=True
   else:kind="NETWORK";retry=True
  except Exception:raise SourceUnavailable("UNEXPECTED_HELD") from None
  if not retry or attempt==1:raise SourceUnavailable(kind) from None
  sleep(1.0)
 raise SourceUnavailable("UNEXPECTED_HELD")
