'use strict';
// Exact legacy hostname only. No redirect, storage access, tracking, or automatic transfer.
(function(){
  const LEGACY='sarkaripe.pages.dev', DESTINATION='https://www.justmockai.com/';
  const flags=new Set(['library','progress','metrics','saved','resume','mocks']);
  const staticPages=['index','exams','master-series','weekly-competition','study-backup','study-directory','about','contact','editorial','privacy','terms','disclaimer'];
  // Deliberate allowlist of actual public routes and current published chapter IDs.
  // Unknown or future unlisted URLs safely open the new homepage; never forward arbitrary paths.
  const nursingChapters=["Anatomy-and-Physiology","Biochemistry-and-Pathology","Cardiovascular-System","Child-Health-Nursing","Communicable-and-Tropical-Diseases","Community-Health-Nursing","Emergency-and-Critical-Care-Nursing","Endocrine-System","Eye-and-ENT-Nursing","Fluids-Electrolytes-and-Acid-Base","Gastrointestinal-System","General-Knowledge-and-Aptitude","Geriatric-Nursing","Gynecological-and-Reproductive-Nursing","Hematology-and-Blood-Disorders","Hepatobiliary-and-Pancreatic-System","Immunology-Allergy-and-Rheumatology","Infection-Control-and-Microbiology","Integumentary-System-and-Burns","Mental-Health-Nursing","Musculoskeletal-System","Neonatal-Nursing","Nervous-System","Neurological-System","Nursing-Foundations","Nursing-Management-and-Education","Nursing-Research-and-Statistics","Nutrition-and-Dietetics","Obstetric-and-Midwifery-Nursing","Oncology-and-Palliative-Care","Perioperative-Nursing","Pharmacology","Professional-Ethics-Law-and-Informatics","Psychology-and-Sociology","Renal-and-Urinary-System","Respiratory-System"];
  const sscTopics={
  "quant-arithmetic": [
    "ratio-proportion",
    "percentages",
    "profit-loss",
    "partnership",
    "mixture-alligation",
    "simple-interest",
    "compound-interest",
    "averages",
    "time-distance",
    "time-work",
    "pipes-cisterns"
  ],
  "reasoning-logical": [
    "semantic-analogy",
    "date-city-matching",
    "classification",
    "spatial-orientation",
    "word-building",
    "number-series",
    "calendar",
    "statement-inference",
    "figural-completion",
    "number-classification",
    "blood-relations",
    "symbolic-operations",
    "address-matching",
    "problem-solving",
    "coding",
    "arrangement",
    "decision-making",
    "number-analogy",
    "paper-folding",
    "space-visualization",
    "analogy",
    "inference",
    "letter-series",
    "critical-thinking",
    "venn",
    "data-sufficiency",
    "indexing",
    "social-intelligence",
    "syllogism",
    "clock-reasoning",
    "arithmetical-reasoning",
    "symbolic-classification",
    "figural-classification",
    "visual-discrimination"
  ],
  "ga-history": [
    "prehistoric-india",
    "medieval-india",
    "colonial-economy",
    "colonial-press",
    "delhi-sultanate",
    "harappan-civilisation",
    "company-expansion",
    "national-movement",
    "colonial-constitutional-reforms",
    "ancient-travellers",
    "mughal-administration",
    "colonial-legal-reforms",
    "mauryan-monuments",
    "ancient-religions",
    "ancient-inscriptions",
    "intellectual-institutions",
    "colonial-education",
    "modern-india",
    "ancient-education",
    "mauryan-administration"
  ],
  "ga-polity": [
    "fundamental-rights",
    "local-government",
    "federalism",
    "constitutional-amendment",
    "public-funds",
    "legislative-procedure",
    "emergency-provisions",
    "parliamentary-composition",
    "public-service-commissions",
    "parliamentary-procedure",
    "supreme-court-jurisdiction",
    "presidential-impeachment",
    "fundamental-duties",
    "finance-commission",
    "presidential-ordinance",
    "statutory-bodies",
    "presidential-powers",
    "high-court-jurisdiction",
    "directive-principles",
    "vice-presidential-election",
    "union-executive",
    "government-budget-procedure",
    "state-executive",
    "state-legislatures",
    "official-language",
    "constitutional-offices",
    "rights",
    "legislature"
  ],
  "ga-economy": [
    "money-banking",
    "monetary-policy",
    "public-finance",
    "indirect-taxation",
    "national-income",
    "monetary-operations",
    "employment",
    "government-budget",
    "taxation",
    "foreign-exchange",
    "balance-of-payments",
    "economic-institutions",
    "price-indices",
    "consumption-saving",
    "international-trade",
    "market-structure",
    "banking",
    "demand",
    "macroeconomics",
    "production-costs",
    "economic-sectors",
    "public-private-sectors",
    "stock-flow",
    "gdp-welfare",
    "demand-supply",
    "capital-formation",
    "agricultural-development",
    "human-capital",
    "consumer-budget"
  ],
  "ga-science": [
    "physics-measurement",
    "astronomy",
    "space-research",
    "plant-biology",
    "chemistry-corrosion",
    "physics-optics",
    "physics-electricity",
    "renewable-energy",
    "physics-thermal",
    "physics-oscillations",
    "chemistry-carbon",
    "plant-reproduction",
    "physics-thermal-expansion",
    "chemistry-common-salts",
    "physics-momentum",
    "chemistry-state-changes",
    "physics-sound",
    "chemistry-ph",
    "biomolecules",
    "chemical-reactions",
    "ecological-relationships",
    "physics-buoyancy",
    "chemical-elements",
    "human-respiration",
    "work-energy",
    "human-digestion",
    "mixture-separation",
    "thermal-physics",
    "electricity-transformers",
    "atomic-structure",
    "plant-physiology",
    "human-physiology",
    "genetics",
    "electricity",
    "ecology",
    "chemistry-metal-properties",
    "physics-pressure",
    "cell-physiology",
    "cell-biology",
    "chemistry-solutions",
    "physics-gravitation",
    "physics-motion",
    "chemistry-stoichiometry"
  ],
  "ga-neighbours": [
    "currencies",
    "national-languages",
    "island-geography",
    "national-symbols",
    "shared-natural-heritage",
    "indian-land-boundaries",
    "neighbouring-heritage",
    "regional-cultural-relations",
    "historical-bilateral-treaties",
    "regional-organisations",
    "national-capitals"
  ],
  "ga-static": [
    "sports",
    "national-symbols",
    "national-observances",
    "sports-awards",
    "international-organisations",
    "national-institutions",
    "international-observances"
  ],
  "ga-geography": [
    "northern-plains",
    "indian-climate",
    "coastal-wetlands",
    "atmospheric-processes",
    "drainage-basins",
    "indian-soils",
    "indian-wetlands",
    "india-islands",
    "mineral-regions",
    "himalayan-landforms",
    "fluvial-landforms",
    "coral-reefs",
    "coastal-landforms",
    "indian-rivers",
    "desert-landforms",
    "river-systems",
    "physiography",
    "natural-heritage",
    "india-location",
    "peninsular-plateau",
    "longitude-time",
    "physical-divisions",
    "glacial-landforms",
    "agricultural-seasons",
    "population",
    "map-scale"
  ],
  "ga-culture": [
    "traditional-dance",
    "festivals",
    "temple-architecture",
    "ancient-literature",
    "folk-dance",
    "tribal-art",
    "traditional-theatre",
    "epic-performance",
    "classical-dance",
    "traditional-crafts",
    "buddhist-architecture",
    "traditional-textiles",
    "traditional-martial-arts",
    "puppetry",
    "devotional-music",
    "traditional-painting",
    "classical-music",
    "architecture",
    "intangible-heritage"
  ],
  "quant-number-system": [
    "terminating-decimals",
    "square-roots",
    "whole-number-computation",
    "parity",
    "fractions",
    "divisibility",
    "decimal-computation",
    "decimal-place-value",
    "repeating-decimals",
    "digit-relations",
    "signed-numbers",
    "factors",
    "rational-numbers",
    "division-algorithm",
    "remainders",
    "constrained-divisors"
  ],
  "quant-algebra": [
    "linear-graphs",
    "elementary-surds",
    "algebraic-identities",
    "monomials",
    "factorisation",
    "integer-exponents",
    "coordinates",
    "sign-of-products",
    "polynomial-terms",
    "linear-equations"
  ],
  "quant-geometry": [
    "triangle-centres",
    "circle-tangents",
    "triangle-congruence",
    "triangle-inequality",
    "triangle-angle-bisectors",
    "triangle-properties",
    "triangle-midsegments",
    "parallelogram-diagonals",
    "circle-position",
    "trapezium-midsegment",
    "triangle-medians",
    "line-angles",
    "perpendicular-bisectors",
    "parallel-lines",
    "circle-chords",
    "triangle-proportionality",
    "rectangle-properties",
    "similar-triangles",
    "circle-tangency"
  ],
  "quant-mensuration": [
    "area-units",
    "square-pyramid",
    "cones",
    "quadrilaterals",
    "cuboids",
    "circle-lengths",
    "spheres",
    "triangular-pyramids",
    "triangle-areas",
    "regular-polygons",
    "volume-units",
    "prisms",
    "arc-lengths",
    "cuboid-edges",
    "rectangular-surfaces",
    "composite-surfaces",
    "circle-segments",
    "circle-areas"
  ],
  "quant-trigonometry": [
    "complementary-angles",
    "heights-distances",
    "standard-ratios",
    "standard-identities",
    "right-triangle-ratios",
    "heights-and-distances",
    "angle-measurement",
    "trigonometric-expressions"
  ],
  "quant-data-interpretation": [
    "pie-charts",
    "bar-diagrams",
    "frequency-polygons",
    "histograms"
  ],
  "english-grammar": [
    "possessives",
    "relative-pronouns",
    "determiners",
    "verb-patterns",
    "verb-forms",
    "quantifiers",
    "voice",
    "relative-clauses",
    "modal-verbs",
    "subject-verb-agreement",
    "sentence-improvement",
    "subjunctive",
    "articles",
    "noun-plurals",
    "prepositions",
    "adjective-order",
    "pronouns",
    "tenses",
    "conjunctions",
    "participial-adjectives",
    "reported-speech",
    "demonstratives",
    "comparatives",
    "question-tags",
    "sentence-types",
    "punctuation",
    "parts-of-speech",
    "adjectives-and-adverbs",
    "possessives-and-contractions",
    "negation",
    "adverbs",
    "compound-modifiers",
    "relative-adverbs",
    "conditionals"
  ],
  "english-vocabulary": [
    "synonyms",
    "antonyms",
    "idioms",
    "spelling",
    "one-word-substitution",
    "confusable-words",
    "homophones",
    "phrasal-verbs"
  ],
  "english-comprehension": [
    "sentence-order",
    "reading-comprehension",
    "cloze-test",
    "word-reference",
    "interpretation"
  ]
};
  const sscChapters=Object.keys(sscTopics);
  const mockIds=new Set(["cgl-2026-tier1-mock-01","cgl-2026-tier1-mock-02","cgl-2026-tier1-mock-03","cgl-2026-tier1-mock-04","cgl-2026-tier1-mock-05","cgl-2026-tier1-mock-06","chsl-2026-tier1-mock-01","cgl-2026-tier1-mock-07","chsl-2026-tier1-mock-02","mts-2025-cbe-mock-01","chsl-2026-tier1-mock-03","mts-2025-cbe-mock-02","cpo-2026-paper1-mock-01","cgl-2026-tier1-mock-08","chsl-2026-tier1-mock-04"]);
  const seriesIds=new Set(["cgl-2026-tier1","chsl-2026-tier1","mts-2025-cbe","cpo-2026-paper1"]);
  const staticRoutes=new Set(['/',...staticPages.flatMap(n=>['/'+n,'/'+n+'.html'])]);
  const nativeRoots=['/ssc/','/ssc/mock-tests/','/norcet/mock-tests/',...nursingChapters.map(n=>'/nursing/'+n.toLowerCase()+'/'),...sscChapters.map(n=>'/ssc/chapters/'+n+'/')];
  const routes=new Set([...staticRoutes,...nativeRoots.flatMap(n=>[n,n.slice(0,-1),n+'index.html'])]);
  const workspaceRoutes=new Set(['/','/index','/index.html','/exams','/exams.html']);
  const nursingDocs=new Set(nursingChapters.map(n=>'Chapters/'+n+'/README.md'));
  const anchors=new Set(['#main','#exam-main','#library','#bookmarks','#progress-page','#metrics','#saved-page','#resume-page']);
  function destination(locationLike){
    const source=new URL(locationLike.href),target=new URL(DESTINATION);
    if(!routes.has(source.pathname))return target.href;
    target.pathname=source.pathname;
    if(workspaceRoutes.has(source.pathname)){
      const requestedChapter=source.searchParams.get('chapter'),requestedSeries=source.searchParams.get('series');
      for(const [key,value] of source.searchParams){
        if((flags.has(key)&&value==='1')
          ||(key==='exam'&&['all','nursing','ssc'].includes(value))
          ||(key==='chapter'&&sscChapters.includes(value))
          ||(key==='topic'&&sscChapters.includes(requestedChapter)&&sscTopics[requestedChapter].includes(value))
          ||(key==='series'&&seriesIds.has(value))
          ||(key==='mock'&&seriesIds.has(requestedSeries)&&mockIds.has(value)&&value.startsWith(requestedSeries+'-mock-'))
          ||(key==='doc'&&nursingDocs.has(value))){
          if(!target.searchParams.has(key))target.searchParams.set(key,value);
        }
      }
    }
    // Attempts, question keys, view/session selectors, credentials and unlisted values never leave this origin.
    if(anchors.has(source.hash))target.hash=source.hash;
    return target.href;
  }
  function mount(win){
    const doc=win.document;
    if(win.location.hostname!==LEGACY||!doc.body||doc.getElementById('domain-migration-notice'))return;
    const main=doc.querySelector('main');
    if(!main||main.parentElement!==doc.body)return;
    const region=doc.createElement('aside');
    region.id='domain-migration-notice';
    region.setAttribute('aria-label','Website address update');
    const copy=doc.createElement('p');
    copy.textContent='We’ve moved to JustMockAI. Use the new site for future updates; this address remains available.';
    const actions=doc.createElement('div');
    actions.className='domain-migration-actions';
    const link=doc.createElement('a');
    link.textContent='Open www.justmockai.com';
    link.referrerPolicy='no-referrer';
    const refresh=()=>{link.href=destination(win.location)};
    refresh();
    for(const event of ['pointerenter','focus','click','contextmenu','auxclick'])link.addEventListener(event,refresh);
    for(const event of ['popstate','hashchange','pageshow'])win.addEventListener(event,refresh);
    const backup=doc.createElement('a');
    // Explicit compatible records only, including both exam families; no promise of universal transfer.
    backup.href='/study-backup.html';
    backup.textContent='Back up supported study progress';
    backup.setAttribute('aria-label','Back up supported Nursing and SSC study records before switching');
    actions.append(link,backup);
    region.append(copy,actions);
    main.before(region);
  }
  if(typeof module!=='undefined')module.exports={destination};
  if(typeof window!=='undefined')mount(window);
})();
