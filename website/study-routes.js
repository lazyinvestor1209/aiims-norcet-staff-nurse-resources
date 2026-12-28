/* URL-only adapter. Stored document paths, question identities and history are unchanged. */
(function (global) {
  'use strict';
  const PREFIX = 'Chapters/';
  const DOC = 'doc';
  const STUDY = 'study';

  function validSource(path) {
    if (typeof path !== 'string' || !path.startsWith(PREFIX) ||
        /[?#%\\\u0000-\u001f\u007f]/.test(path)) return false;
    const parts = path.split('/');
    if (parts.some((part,i)=>part==='.' || part==='..' || (!part && i!==parts.length-1))) return false;
    if (path.endsWith('/')) return true;
    if (!path.endsWith('.md')) return false;
    const stem=parts[parts.length-1].slice(0,-3);
    return Boolean(stem)&&stem!=='.'&&stem!=='..';
  }

  function aliasFor(path) {
    if (!validSource(path)) return null;
    if (path===PREFIX) return '/';
    const relative=path.slice(PREFIX.length);
    return relative.endsWith('/') ? relative : relative.slice(0,-3);
  }

  function sourceFor(alias) {
    if (typeof alias!=='string' || !alias) return null;
    if (alias==='/') return PREFIX;
    if (alias.startsWith('/') || /[?#%\\\u0000-\u001f\u007f]/.test(alias)) return null;
    if (alias.split('/').some(part=>part==='.'||part==='..')) return null;
    const path=PREFIX+alias+(alias.endsWith('/')?'':'.md');
    // Roundtrip exact case and trailing folder slash; never normalize traversal.
    return validSource(path)&&aliasFor(path)===alias ? path : null;
  }

  function sourceFromParams(params) {
    if (params.has(DOC)) {
      const path=params.get(DOC);
      return validSource(path) ? path : null; // A conflicting alias cannot rescue an invalid legacy path.
    }
    if (params.getAll(STUDY).length!==1) return null;
    return sourceFor(params.get(STUDY));
  }

  function isReaderRoute(params) {
    // Preserve the previous empty ?doc= homepage behavior, while malformed
    // aliases still enter the reader's controlled error path, not another exam.
    return Boolean(params.get(DOC)) || params.has(STUDY);
  }

  function href(path, tail='') {
    const alias=aliasFor(path);
    if (alias===null) throw new TypeError('Invalid study source path.');
    return '?study='+encodeURIComponent(alias)+tail;
  }

  function normalizedLegacyURL(input) {
    const url=new URL(input);
    if (url.searchParams.getAll(DOC).length!==1) return null;
    const alias=aliasFor(url.searchParams.get(DOC));
    if (alias===null) return null;
    // Preserve every non-route query value, including precise question text,
    // exam session, build markers and fragments. No storage changes occur.
    url.searchParams.delete(DOC);
    url.searchParams.delete(STUDY);
    url.searchParams.set(STUDY,alias);
    return url;
  }

  const api=Object.freeze({validSource,aliasFor,sourceFor,sourceFromParams,isReaderRoute,href,normalizedLegacyURL});
  if (typeof module!=='undefined'&&module.exports) module.exports=api;
  else global.SarkariPeStudyRoutes=api;
})(typeof window==='undefined'?globalThis:window);
