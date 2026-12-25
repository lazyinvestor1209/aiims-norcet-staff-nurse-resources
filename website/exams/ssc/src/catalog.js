import {challenge} from './challenge.js';
import {independentQuestions02} from './cgl-independent-content-02.js';
import {independentQuestions} from './cgl-independent-content.js';
import {batch6Practice,batch7Practice,batch8Practice} from './cgl-batch6.js';
import {batch9Practice} from './cgl-batch9.js';
import {batch5Practice} from './cgl-batch5.js';
import {batch4Practice,batch4Mock} from './cgl-batch4.js';
import {fullMockAdditions} from './cgl-full-content.js';
import {sectionOrder} from './sections.js';
import {additionalCglPractice,additionalCglMocks} from './cgl-2026.js';
import {cglPractice,cglMocks} from './cgl-content.js';
import {questions} from './questions.js';
const quant='Quantitative Aptitude',reason='Reasoning',eng='English',ga='General Awareness',hindi='Hindi';
export const syllabus={
[quant]:{'Arithmetic':['Number system','Ratio','Average','Percentages','Profit and loss','Simple interest','Compound interest','Partnership','Mixture and alligation','Time and work','Time and distance'],'Advanced mathematics':['Algebra','Geometry','Mensuration','Trigonometry','Data interpretation']},
[reason]:{'Verbal reasoning':['Series','Analogy','Classification','Direction','Coding-decoding','Blood relations','Syllogism','Venn diagrams','Order and ranking','Numerical operations','Word building','Drawing inferences','Indexing','Problem solving','Critical reasoning','Emotional and social intelligence'],'Non-verbal reasoning':['Figure series','Mirror images','Paper folding','Spatial orientation','Embedded figures','Figural classification']},
[eng]:{'Grammar':['Subject–verb agreement','Prepositions','Articles','Conjunctions','Error detection','Tenses','Sentence completion','Sentence improvement','Voice','Narration'],'Vocabulary':['Vocabulary','Synonyms','Homonyms','Idioms','One-word substitution','Antonyms','Spelling'],'Comprehension':['Reading comprehension','Cloze test','Sentence order']},
[ga]:{'General science':['Science','Physics','Chemistry','Biology'],'Social studies':['Geography','Polity','History','Economics','Neighbouring countries'],'Current and static GK':['Current affairs','Static GK','Art and culture','Environment']},
[hindi]:{'Hindi language':['Grammar','Vocabulary','Comprehension']}
};
const common=[quant,reason,eng,ga];
export const exams=[
{id:'cgl',name:'SSC CGL',stage:'Tier I preparation',subjects:common},
{id:'chsl',name:'SSC CHSL',stage:'Tier I preparation',subjects:common},
{id:'mts',name:'SSC MTS',stage:'Computer-based preparation',subjects:common},
{id:'gd',name:'SSC GD',stage:'Computer-based preparation',subjects:[quant,reason,ga,eng,hindi]},
{id:'cpo',name:'SSC CPO',stage:'Paper I preparation',subjects:common},
{id:'steno',name:'SSC Stenographer',stage:'Computer-based preparation',subjects:[reason,ga,eng]},
{id:'selection',name:'SSC Selection Post',stage:'Computer-based preparation',subjects:common}
];
export const sources={syllabus:'https://ssc.gov.in/for-candidates/syllabus',scheme:'https://ssc.gov.in/for-candidates/scheme-of-examination',notices:'https://ssc.gov.in/home/notice-board',papers:'https://ssc.gov.in/'};
export const chapterOf=q=>Object.keys(syllabus[q.subject]||{}).find(c=>syllabus[q.subject][c].includes(q.topic))||'Unclassified';
const classify=q=>({...q,chapter:chapterOf(q),kind:'original'});
export const bank=[...questions.map(q=>classify({...q,difficulty:'foundation'})),...[...cglPractice,...additionalCglPractice,...batch4Practice,...batch5Practice,...batch6Practice,...batch7Practice,...batch8Practice,...challenge,...batch9Practice].map(classify)];
export const cglMiniMocks=[...cglMocks,...additionalCglMocks,batch4Mock].map(mock=>({...mock,questions:mock.questions.map(classify)}));
// Reuses held-out mini-mock questions for an explicitly unranked simulation.
const fullMockMiniIds=['cgl-tier1-mini-01','cgl-tier1-mini-02','cgl-26-mini-3','cgl-26-mini-4'];
export function buildFullMockQuestions(miniMocks=cglMiniMocks){
  const base=fullMockMiniIds.flatMap(id=>miniMocks.find(m=>m.id===id)?.questions||[]);
  const pool=[...base,...fullMockAdditions.map(classify)];
  const grouped=sectionOrder.map(subject=>pool.filter(q=>q.subject===subject));
  if(grouped.some(qs=>qs.length!==25)||new Set(pool.map(q=>q.id)).size!==100)throw Error('Full mock requires four balanced sections of 25 unique questions');
  return grouped.flat();
}
export const cglFullMock={id:'cgl-2026-full-01',title:'SSC CGL Tier I full-length simulation',questions:buildFullMockQuestions()};
export const cglIndependentMock={id:'cgl-2026-independent-01',title:'SSC CGL Tier I independent full-length mock',questions:sectionOrder.flatMap(subject=>independentQuestions.filter(q=>q.subject===subject).map(classify))};
if(cglIndependentMock.questions.length!==100||sectionOrder.some(subject=>cglIndependentMock.questions.filter(q=>q.subject===subject).length!==25)||new Set(cglIndependentMock.questions.map(q=>q.id)).size!==100)throw Error('Independent mock requires four balanced sections of 25 unique questions');
export const cglIndependentMock02={id:'cgl-2026-independent-02',title:'SSC CGL Tier I independent full-length mock 2',questions:sectionOrder.flatMap(subject=>independentQuestions02.filter(q=>q.subject===subject).map(classify))};
if(cglIndependentMock02.questions.length!==100||sectionOrder.some(subject=>cglIndependentMock02.questions.filter(q=>q.subject===subject).length!==25)||new Set(cglIndependentMock02.questions.map(q=>q.id)).size!==100)throw Error('Independent mock 2 requires four balanced sections of 25 unique questions');
export const pyqs=[]; // Only verified and licensed/transcribed items with provenance may enter this bank.
export function selectQuestions(examId,{subject='',chapter='',topic=''}={},pool=bank){
 const e=exams.find(x=>x.id===examId);if(!e)return [];
 return pool.filter(q=>(!q.examId||q.examId===examId)&&e.subjects.includes(q.subject)&&(!subject||q.subject===subject)&&(!chapter||q.chapter===chapter)&&(!topic||q.topic===topic));
}
export function verifiedPyqs(pool=pyqs){return pool.filter(q=>q.kind==='pyq'&&q.verified===true&&q.permissionReviewed===true&&Number.isInteger(q.year)&&typeof q.examId==='string'&&typeof q.source==='string'&&/^https:\/\/ssc\.gov\.in\//.test(q.source)&&typeof q.shift==='string'&&q.shift.trim());}
export function mockPool(examId,limit,language='English'){const e=exams.find(x=>x.id===examId);if(!e)return [];const groups=e.subjects.filter(s=>examId!=='gd'||(s!==eng&&s!==hindi)||s===language).map(subject=>selectQuestions(examId,{subject}));const out=[];for(let i=0;groups.some(g=>g.length>i)&&out.length<limit;i++){for(const g of groups){if(g[i]&&out.length<limit)out.push(g[i]);}}return out;}
