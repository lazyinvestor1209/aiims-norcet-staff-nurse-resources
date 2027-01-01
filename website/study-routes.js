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

  // Native paths are aliases only. The persisted source path and question IDs
  // remain byte-for-byte unchanged. FNV-1a is a deterministic route label,
  // not an authorization or integrity boundary; the build rejects collisions.
  const PROJECT_PREFIX='/aiims-norcet-staff-nurse-resources';
  const nativePattern=/^\/nursing\/[a-z0-9-]+\/study\/[a-z0-9-]+\/[a-z0-9-]+-[0-9a-f]{16}\/$/;
  const sourceByRoute=new Map();
  // Exact active Anatomy pilot; never infer a public ID from a filename.
  const shortMockPaths=new Map([["Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md","/nursing/anatomy-and-physiology/mock-tests/mock-01/"],["Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-02-120-v2.md","/nursing/anatomy-and-physiology/mock-tests/mock-02/"],["Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-03-120-v2.md","/nursing/anatomy-and-physiology/mock-tests/mock-03/"],["Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-04-120-v2.md","/nursing/anatomy-and-physiology/mock-tests/mock-04/"],["Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-05-120-v2.md","/nursing/anatomy-and-physiology/mock-tests/mock-05/"]]);
  const shortMockSources=new Map([...shortMockPaths].map(([source,route])=>[route,source]));
  const preferredPath=source=>shortMockPaths.get(source)||nativePath(source);
  const OVERVIEW_IDS=Object.freeze(["Anatomy-and-Physiology","Biochemistry-and-Pathology","Cardiovascular-System","Child-Health-Nursing","Communicable-and-Tropical-Diseases","Community-Health-Nursing","Emergency-and-Critical-Care-Nursing","Endocrine-System","Eye-and-ENT-Nursing","Fluids-Electrolytes-and-Acid-Base","Gastrointestinal-System","General-Knowledge-and-Aptitude","Geriatric-Nursing","Gynecological-and-Reproductive-Nursing","Hematology-and-Blood-Disorders","Hepatobiliary-and-Pancreatic-System","Immunology-Allergy-and-Rheumatology","Infection-Control-and-Microbiology","Integumentary-System-and-Burns","Mental-Health-Nursing","Musculoskeletal-System","Neonatal-Nursing","Nervous-System","Neurological-System","Nursing-Foundations","Nursing-Management-and-Education","Nursing-Research-and-Statistics","Nutrition-and-Dietetics","Obstetric-and-Midwifery-Nursing","Oncology-and-Palliative-Care","Perioperative-Nursing","Pharmacology","Professional-Ethics-Law-and-Informatics","Psychology-and-Sociology","Renal-and-Urinary-System","Respiratory-System"]);
  const overviewSources=new Map(OVERVIEW_IDS.map(id=>['Chapters/'+id+'/README.md','/nursing/'+id.toLowerCase()+'/']));
  const overviewRoutes=new Map([...overviewSources].map(([source,route])=>[route,source]));
  const overviewPath=source=>overviewSources.get(source)||null;
  function slug(value){
    return value.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'')
      .replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,72).replace(/-+$/g,'')||'study';
  }
  function routeHash(path){
    let hash=14695981039346656037n;
    for(const byte of new TextEncoder().encode(path))hash=BigInt.asUintN(64,(hash^BigInt(byte))*1099511628211n);
    return hash.toString(16).padStart(16,'0');
  }
  function nativePath(path){
    if(!validSource(path))return null;
    const folder=path.endsWith('/'),relative=path.slice(PREFIX.length).replace(/\/$/,'');
    const parts=relative?relative.split('/'):[];
    const chapter=parts.shift()||'all-chapters';
    const category=parts.length>1?parts[0]:(folder?'folders':'overview');
    const leaf=(parts.at(-1)||chapter).replace(/\.md$/,'');
    return '/nursing/'+slug(chapter)+'/study/'+slug(category)+'/'+slug(leaf)+'-'+routeHash(path)+'/';
  }
  function withoutProjectPrefix(pathname){
    return typeof pathname==='string'&&pathname.startsWith(PROJECT_PREFIX+'/')?pathname.slice(PROJECT_PREFIX.length):pathname;
  }
  function nativeRoute(pathname){
    const path=withoutProjectPrefix(pathname);
    const canonical=typeof path==='string'&&path.endsWith('/index.html')?path.slice(0,-10):path;
    return typeof canonical==='string'&&(overviewRoutes.has(canonical)||shortMockSources.has(canonical)||nativePattern.test(canonical))?canonical:null;
  }
  function nativeNamespace(pathname){
    return overviewRoutes.has(nativeRoute(pathname))||/^\/nursing\/[^/]+\/(?:study|mock-tests)(?:\/|$)/.test(withoutProjectPrefix(pathname)||'');
  }
  function nativeHref(path,tail=''){
    const route=overviewPath(path)||preferredPath(path);
    if(!route)throw new TypeError('Invalid study source path.');
    if(typeof tail!=='string'||tail&&!/^[?&#]/.test(tail))throw new TypeError('Invalid study route suffix.');
    if(tail.startsWith('&'))tail='?'+tail.slice(1);
    if(tail.startsWith('?')){
      const params=new URLSearchParams(tail.slice(1).split('#',1)[0]);
      if(params.has(DOC)||params.has(STUDY))throw new TypeError('Conflicting study source parameter.');
    }
    // Internal base-relative link preserves the old GitHub Pages project prefix.
    registerSourcePaths([path]);
    return '.'+route+tail;
  }
  // Single resource-routing contract for Library and Progress. A public
  // path is derived only from an exact chapter ID and published catalog entry.
  const categoryFolders=Object.freeze({mcq:'MCQs/',mock:'Mock-Tests/',pyq:'Previous-Year-Questions/',theory:'Concepts/',external:'External-Practice-MCQs/',revision:'Revision/'});
  function chapterCategorySource(chapter,kind,catalog){
    if(!OVERVIEW_IDS.includes(chapter))return null;
    const parent=PREFIX+chapter,folder=Object.hasOwn(categoryFolders,kind)?categoryFolders[kind]:null;
    if(kind==='overview'||kind==='videos'||kind==='other'){const source=parent+'/README.md';return overviewPath(source)?source:null}
    if(!catalog?.directories||typeof catalog.directories!=='object')return null;
    if(folder){const source=parent+'/'+folder;return Object.hasOwn(catalog.directories,source.slice(0,-1))&&Array.isArray(catalog.directories[source.slice(0,-1)])?source:null;}
    return null;
  }
  function chapterCategoryHref(chapter,kind,catalog,tail=''){
    const source=chapterCategorySource(chapter,kind,catalog);if(!source)return null;
    return nativeHref(source,tail||(kind==='videos'?'#chapter-videos':''));
  }
  // Resolve only a generated, published route. Syntax alone does not prove
  // that a native document exists (held/removed paths remain legacy errors).
  function publishedLegacyDestination(input, manifest, baseUrl){
    const url=new URL(input);
    if(nativeNamespace(url.pathname)||!isReaderRoute(url.searchParams))return null;
    if(url.searchParams.has(DOC)&&url.searchParams.getAll(DOC).length!==1)return null;
    const source=sourceFromParams(url.searchParams), route=nativePath(source);
    if(!route||manifest?.schema!==1||!manifest.routes||typeof manifest.routes!=='object'||
       !Object.hasOwn(manifest.routes,route)||manifest.routes[route]!==source)return null;
    const preferred=preferredPath(source);
    const destination=overviewPath(source)||(Object.hasOwn(manifest.routes,preferred)&&manifest.routes[preferred]===source?preferred:route),target=new URL('.'+destination,baseUrl);
    if(target.origin!==url.origin||nativeRoute(target.pathname)!==destination)return null;
    for(const [key,value] of url.searchParams)if(key!==DOC&&key!==STUDY)target.searchParams.append(key,value);
    target.hash=url.hash;
    return target;
  }

  // Normalize the exact retained hash only if both generated aliases still
  // point to this same published source in the current release manifest.
  function publishedNativeMockDestination(input,source,manifest,baseUrl){
    const url=new URL(input),old=nativePath(source),preferred=shortMockPaths.get(source);
    if(!old||!preferred||nativeRoute(url.pathname)!==old||url.searchParams.has(DOC)||url.searchParams.has(STUDY))return null;
    if(manifest?.schema!==1||!manifest.routes||typeof manifest.routes!=='object'||
       !Object.hasOwn(manifest.routes,old)||manifest.routes[old]!==source||
       !Object.hasOwn(manifest.routes,preferred)||manifest.routes[preferred]!==source)return null;
    const target=new URL('.'+preferred,baseUrl);
    if(target.origin!==url.origin||nativeRoute(target.pathname)!==preferred)return null;
    target.search=url.search;target.hash=url.hash;return target;
  }

  function registerSourcePaths(paths){
    const next=new Map();
    for(const path of paths){
      const route=nativePath(path);
      if(!route)continue;
      if(next.has(route)&&next.get(route)!==path)throw new Error('Study route collision.');
      next.set(route,path);
      const preferred=preferredPath(path);
      if(next.has(preferred)&&next.get(preferred)!==path)throw new Error('Study route collision.');
      next.set(preferred,path);
    }
    for(const [route,path] of next){
      if(sourceByRoute.has(route)&&sourceByRoute.get(route)!==path)throw new Error('Study route collision.');
    }
    for(const [route,path] of next)sourceByRoute.set(route,path);
    return new Set(next.values()).size;
  }
  function nativeSourceFromDocument(url,doc){
    const route=nativeRoute(url.pathname);
    if(!route||url.searchParams.has(DOC)||url.searchParams.has(STUDY))return null;
    if(!doc?.querySelectorAll)return null;
    const matches=doc.querySelectorAll('meta[name="nursing-native-source"]');
    if(matches.length!==1)return null;
    const source=matches[0].getAttribute('content');
    return (nativePath(source)===route||preferredPath(source)===route||overviewPath(source)===route)?source:null;
  }
  function sourceFromURL(url,doc){
    const route=nativeRoute(url.pathname);
    if(!route)return nativeNamespace(url.pathname)?null:sourceFromParams(url.searchParams);
    if(url.searchParams.has(DOC)||url.searchParams.has(STUDY))return null;
    // Only the generated shell's exact source binding or a registered
    // published path can resolve a native URL. No guessing from slugs.
    return doc?nativeSourceFromDocument(url,doc):sourceByRoute.get(overviewRoutes.has(route)?nativePath(overviewRoutes.get(route)):route)||null;
  }

  const api=Object.freeze({validSource,aliasFor,sourceFor,sourceFromParams,isReaderRoute,href,normalizedLegacyURL,publishedLegacyDestination,publishedNativeMockDestination,nativePath,preferredPath,nativeHref,chapterCategorySource,chapterCategoryHref,nativeRoute,nativeNamespace,overviewPath,isOverviewRoute:path=>overviewRoutes.has(nativeRoute(path)),registerSourcePaths,nativeSourceFromDocument,sourceFromURL});
  if (typeof module!=='undefined'&&module.exports) module.exports=api;
  else global.SarkariPeStudyRoutes=api;
})(typeof window==='undefined'?globalThis:window);
