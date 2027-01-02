"""Bounded credential-free public source GET. Typed, sanitized failures."""
from urllib import request,error
import errno,socket,ssl,time
class SourceUnavailable(RuntimeError):pass
class NoRedirect(request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):raise SourceUnavailable("REDIRECT_HELD")
def bounded_get(url,allowed,content_type,limit,*,opener=None,sleep=time.sleep):
 if url not in allowed:raise SourceUnavailable("URL_REJECTED")
 get=opener or request.build_opener(NoRedirect()).open
 for attempt in range(2):
  retry=False;delay=1.
  try:
   with get(request.Request(url,headers={"User-Agent":"JustMockAI-source-review/1.0","Accept":content_type}),timeout=12) as response:
    if response.geturl()!=url:raise SourceUnavailable("REDIRECT_HELD")
    if response.status!=200 or response.headers.get("Content-Type","").split(";")[0].strip().lower()!=content_type:raise SourceUnavailable("INVALID")
    raw=response.read(limit+1)
    if not raw or len(raw)>limit:raise SourceUnavailable("INVALID")
    return raw
  except SourceUnavailable:raise
  except error.HTTPError as e:
   code=e.code;kind="HTTP_"+str(code)
   retry=code in (429,500,502,503,504)
   after=e.headers.get("Retry-After") if e.headers else None
   if retry and after is not None:
    if not after.isdecimal() or int(after)>10:raise SourceUnavailable("RETRY_AFTER_HELD") from None
    delay=max(delay,int(after))
   elif code==429:
    # No guess about the provider's throttling deadline.
    raise SourceUnavailable("RETRY_AFTER_HELD") from None
  except (OSError,error.URLError) as e:
   reason=e.reason if isinstance(e,error.URLError) else e
   if isinstance(reason,ssl.SSLCertVerificationError):kind="TLS_UNVERIFIED"
   elif isinstance(reason,ssl.SSLError):kind="TLS_OR_PROTOCOL_INVALID"
   elif isinstance(reason,(TimeoutError,socket.timeout)):kind="TIMEOUT";retry=True
   elif isinstance(reason,socket.gaierror) and reason.errno==socket.EAI_AGAIN:kind="DNS_TEMPORARY";retry=True
   elif isinstance(reason,OSError) and reason.errno in (errno.ECONNRESET,errno.ECONNABORTED,errno.ETIMEDOUT):kind="NETWORK_UNAVAILABLE";retry=True
   else:kind="NETWORK_UNAVAILABLE"
  except Exception:raise SourceUnavailable("UNEXPECTED_HELD") from None
  if not retry or attempt==1:raise SourceUnavailable(kind) from None
  sleep(delay)
 raise SourceUnavailable("UNEXPECTED_HELD")
