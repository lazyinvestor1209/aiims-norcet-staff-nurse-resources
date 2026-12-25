// Original SSC CGL Tier-I practice and simulation questions.
const quant = 'Quantitative Aptitude';
const reasoning = 'Reasoning';
const english = 'English';
const awareness = 'General Awareness';

function questions(prefix, subject, rows) {
  return rows.map(([topic, difficulty, text, options, correct, explanation], index) => ({
    id: `cgl-2026-01-${prefix}-${String(index + 1).padStart(2, '0')}`,
    examId: 'cgl', subject, topic, difficulty, text, options,
    answer: options.indexOf(correct), explanation
  }));
}

export const cglPractice = [
  ...questions('p-quant', quant, [
    ['Number system','medium','What is the least positive integer that leaves remainder 2 when divided by 5 and remainder 4 when divided by 7?',['27','29','32','39'],'32','Candidates ending in 2 or 7 are 2, 7, 12, 17, 22, 27 and 32. Their remainders modulo 7 are 2, 0, 5, 3, 1, 6 and 4.'],
    ['Number system','easy','Which of these integers is divisible by 11?',['7315','7325','7324','7316'],'7315','The alternating digit sum is 7 − 3 + 1 − 5 = 0. The other alternating sums are 1, 2 and −1.'],
    ['Geometry','easy','Two interior angles of a triangle are 46° and 71°. What is the exterior angle at the third vertex?',['63°','109°','117°','134°'],'117°','An exterior angle equals the sum of the two remote interior angles, 46° + 71° = 117°.'],
    ['Geometry','medium','Triangles ABC and DEF are similar in that order. AB = 6, DE = 9 and EF = 15. What is BC?',['8','10','12','22.5'],'10','BC corresponds to EF. The scale from DEF to ABC is 6/9, giving BC = 15 × 2/3 = 10.'],
    ['Mensuration','medium','A solid cuboid has dimensions 4 cm × 5 cm × 12 cm. What is its total surface area?',['128 cm²','236 cm²','256 cm²','296 cm²'],'256 cm²','Add the areas of one face of each size and double: 2 × (20 + 60 + 48) = 256 cm².'],
    ['Mensuration','medium','A cone has base radius 3 cm and perpendicular height 8 cm. What is its volume?',['24π cm³','36π cm³','72π cm³','96π cm³'],'24π cm³','The cone volume is one third of base area times height, π × 9 × 8 / 3 = 24π cm³.'],
    ['Trigonometry','medium','For acute θ, cos θ = 5/13. Find tan θ.',['5/12','12/13','13/5','12/5'],'12/5','A right triangle has adjacent side 5 and hypotenuse 13. The opposite side is √(169 − 25) = 12, so tan θ = 12/5.'],
    ['Trigonometry','easy','What is sin² 38° + cos² 38°?',['0','1/2','1','2'],'1','The Pythagorean identity sin² θ + cos² θ = 1 holds for every θ.'],
    ['Data interpretation','easy','A pie chart shows that 72° represents books. If the full chart represents 450 purchases, how many were books?',['72','90','108','125'],'90','The sector is 72/360 = 1/5 of the total, and 450/5 = 90.'],
    ['Data interpretation','medium','A histogram has class widths 5, 10 and 15 units, with frequency densities 4, 3 and 2 respectively. What is the total frequency?',['60','75','80','90'],'80','Frequency equals class width times frequency density. The total is 20 + 30 + 30 = 80.']
  ]),
  ...questions('p-reason', reasoning, [
    ['Mirror images','easy','The symbols 2, 7, 4 and 9 appear from left to right on a card. A vertical mirror is placed along its right edge. In what order do the reflected symbols appear from left to right?',['2, 7, 4, 9','7, 2, 9, 4','9, 4, 7, 2','4, 9, 2, 7'],'9, 4, 7, 2','The rightmost symbol appears nearest the mirror and becomes leftmost in the reflected row. The question asks for positions, regardless of the reversed shapes.'],
    ['Paper folding','medium','A sheet is folded along the vertical centre line, placing the left half over the right. A single hole is punched away from the crease in the folded sheet. Where are the holes after unfolding?',['Both in the right half','One in each half at equal distances from the crease','Both on the crease','One in each half at different heights'],'One in each half at equal distances from the crease','The crease is the reflection axis. The two holes have the same height and opposite horizontal offsets.'],
    ['Paper folding','medium','A square sheet is folded along a vertical centre line and then along a horizontal centre line. One hole is punched through all layers at the folded corner formed by the intersection of the creases. How many distinct puncture locations are marked on the unfolded sheet, counting the centre as one?',['Four','Three','Two','One'],'One','The centre lies on both fold axes and is fixed by both reflections.'],
    ['Figure series','easy','A dark dot moves around the corners of a square in this order: top left, top right, bottom right. It moves one corner clockwise each step. Where is it next?',['Bottom left','Top left','Top right','Centre'],'Bottom left','Clockwise movement from the bottom-right corner goes to the bottom-left corner.'],
    ['Figure series','medium','In a repeating visual sequence, a circle gains one dot each frame until it has three. It then loses one dot per frame until it has one, then starts gaining again. The first frame has one dot. How many dots appear in frame 8?',['Zero','One','Two','Three'],'Two','The repeating block is 1, 2, 3, 2. Frame 8 is the fourth position of the second block.'],
    ['Venn diagrams','medium','Among 40 candidates, 22 selected Hindi, 17 selected English and 8 selected both. How many selected neither?',['1','8','9','11'],'9','The union contains 22 + 17 − 8 = 31 candidates. Subtract from 40 to get 9.'],
    ['Venn diagrams','medium','Every sparrow is a bird and every bird is an animal. Some animals are reptiles, and no reptile is a bird. Which groups are necessarily disjoint?',['Animals and sparrows','Birds and animals','Reptiles and sparrows','Animals and reptiles'],'Reptiles and sparrows','Sparrows lie inside birds, and reptiles are disjoint from the entire bird set.'],
    ['Order and ranking','medium','In a queue of 28 people, Meera is ninth from the front. Dev stands five positions behind Meera. What is Dev’s position from the back?',['14th','15th','16th','19th'],'15th','Dev is 14th from the front. The ranks from both ends sum to 29, giving 15th from the back.'],
    ['Order and ranking','medium','A, B, C and D have different scores. A scores above C. B scores below D but above A. Who has the second-lowest score?',['A','B','C','D'],'A','The complete descending order is D, B, A, C.'],
    ['Numerical operations','medium','If a ★ b means 2a − b for all integers a and b, what is 6 ★ (4 ★ 3)?',['5','7','11','13'],'7','Evaluate the inner operation first: 4 ★ 3 = 8 − 3 = 5. Then 6 ★ 5 = 12 − 5 = 7.']
  ]),
  ...questions('p-eng', english, [
    ['Error detection','easy','Which segment contains an error? “The equipment / in the laboratory / were tested / yesterday.”',['The equipment','in the laboratory','were tested','yesterday'],'were tested','Equipment is uncountable and takes singular agreement here, so use was tested.'],
    ['Error detection','medium','Which segment contains an error? “She explained / me the procedure / before the demonstration / began.”',['She explained','me the procedure','before the demonstration','began'],'me the procedure','Explain takes a direct object for the thing explained and to for the recipient: explained the procedure to me.'],
    ['Reading comprehension','medium','Read: “The library shortened loan periods for books with long waiting lists. It hoped that more readers could use the same copies.” What was the stated purpose of the change?',['To replace unpopular books','To reduce the price of books','To let more readers use the available copies','To lengthen the waiting lists'],'To let more readers use the available copies','The second sentence explicitly identifies wider access to the same copies as the goal.'],
    ['Reading comprehension','medium','Read: “Although the morning was clear, Ravi took an umbrella because dark clouds were forecast for the afternoon.” What does this suggest about Ravi’s decision?',['It was based on the afternoon forecast','It was based on rain that morning','He expected skies to clear later','He had missed the forecast'],'It was based on the afternoon forecast','Because introduces the reason he took the umbrella: the forecast of dark clouds later in the day.'],
    ['Cloze test','medium','Complete the passage: “The survey was anonymous. Participants could therefore share their views without ___ of being identified.”',['reward','fear','proof','interest'],'fear','Without fear of being identified explains the benefit of anonymity.'],
    ['Cloze test','medium','Complete the passage: “The pump stopped unexpectedly. The technician traced the fault to a loose connection and ___ it before restarting the pump.”',['estimated','tightened','postponed','measured'],'tightened','Tightening the connection directly addresses the stated fault before restarting the pump.'],
    ['Antonyms','easy','Choose the antonym of scarce.',['Rare','Limited','Abundant','Costly'],'Abundant','Scarce means in short supply. Abundant means plentiful.'],
    ['Antonyms','medium','Choose the antonym of impartial.',['Biased','Cautious','Punctual','Reserved'],'Biased','An impartial person treats sides fairly. A biased person favours one side.'],
    ['Sentence completion','medium','Complete the sentence: “No sooner had the bell rung ___ the students left.”',['when','then','than','while'],'than','The standard correlative construction is no sooner ... than.'],
    ['Sentence completion','medium','Complete the sentence: “The roads were flooded, ___ the event was postponed.”',['although','because','unless','so'],'so','So introduces the result of the flooding.']
  ]),
  ...questions('p-ga', awareness, [
    ['Biology','easy','Which blood component is primarily responsible for transporting oxygen from the lungs to tissues?',['Platelets','Red blood cells','Lymphocytes','Plasma proteins'],'Red blood cells','Haemoglobin within red blood cells binds and carries oxygen.'],
    ['Biology','easy','Which plant tissue transports most water upward from the roots?',['Phloem','Epidermis','Xylem','Cork'],'Xylem','Xylem vessels and tracheids conduct water and dissolved minerals from the roots.'],
    ['Static GK','easy','Who wrote the Bengali novel Pather Panchali?',['Bankim Chandra Chattopadhyay','Bibhutibhushan Bandopadhyay','Sarat Chandra Chattopadhyay','Munshi Premchand'],'Bibhutibhushan Bandopadhyay','Bibhutibhushan Bandopadhyay wrote the novel. Satyajit Ray directed the film adaptation.'],
    ['Static GK','easy','The santoor is classified as which type of Indian musical instrument?',['Bowed string','Double-reed wind','Struck string','Membrane percussion'],'Struck string','A performer strikes the santoor’s strings with light mallets.'],
    ['Physics','medium','Which mirror type always forms an upright, diminished image of a real object in front of it?',['Plane','Concave','Convex','Either spherical type'],'Convex','A convex mirror diverges reflected rays and forms an upright, virtual and diminished image.'],
    ['Chemistry','easy','What gas is produced when dilute hydrochloric acid reacts with sodium carbonate?',['Oxygen','Chlorine','Carbon dioxide','Hydrogen'],'Carbon dioxide','The reaction produces sodium chloride, water and carbon dioxide.'],
    ['Geography','easy','Which river flows through a rift valley between the Vindhya and Satpura ranges?',['Godavari','Narmada','Kaveri','Mahanadi'],'Narmada','The Narmada flows west between the Vindhyas to its north and the Satpuras to its south.'],
    ['Polity','medium','Which Schedule of the Constitution of India contains provisions concerning disqualification on grounds of defection?',['Fifth','Seventh','Ninth','Tenth'],'Tenth','The Tenth Schedule provides for disqualification on grounds of defection.'],
    ['History','medium','Which Mughal emperor commissioned the Buland Darwaza at Fatehpur Sikri?',['Babur','Akbar','Jahangir','Shah Jahan'],'Akbar','Akbar commissioned the monumental gateway at Fatehpur Sikri.'],
    ['Economics','medium','What is the opportunity cost of using a vacant shop for your own business if renting it out was your best alternative?',['The rent you give up','The historical purchase price','Total sales from your business','All past maintenance payments'],'The rent you give up','Opportunity cost is the value of the best alternative forgone.']
  ])
];

const mockOne = [
  ...questions('m1-reason', reasoning, [
    ['Series','medium','Find the missing number if successive differences increase by 3: 4, 7, 13, 22, __, 49.',['31','33','34','37'],'34','Successive differences are 3, 6, 9, 12 and 15, so 22 + 12 = 34.'],
    ['Direction','easy','A walker facing west turns 90° clockwise, then 180° anticlockwise. Which way is the walker facing?',['North','East','South','West'],'South','West turns clockwise to north. A half-turn from north leads to south.'],
    ['Classification','easy','Which of these numbers is the only prime number?',['21','29','39','51'],'29','21 = 3 × 7, 39 = 3 × 13 and 51 = 3 × 17. No prime up to √29 divides 29.'],
    ['Blood relations','easy','N is the daughter of P. Q is P’s brother. What is Q’s relationship to N?',['Grandfather','Brother','Uncle','Father'],'Uncle','The brother of a person’s parent is that person’s uncle.'],
    ['Coding-decoding','medium','A code reverses the letters of a word and then replaces each letter by its predecessor in the alphabet. What is the code for MINT?',['SMHL','LHMS','TNIM','SOHL'],'SMHL','MINT reverses to TNIM. The predecessors of T, N, I and M are S, M, H and L.']
  ]),
  ...questions('m1-ga', awareness, [
    ['Biology','easy','What structure in an adult human eye changes shape to focus on near objects?',['Retina','Lens','Optic nerve','Pupil'],'Lens','Changes in the curvature of the lens alter its focusing power.'],
    ['Physics','easy','Which process transfers heat through the vacuum between the Sun and Earth?',['Conduction','Convection','Radiation','Evaporation'],'Radiation','Electromagnetic radiation can propagate through a vacuum.'],
    ['Chemistry','easy','Which method separates dissolved salt from water and collects the water as liquid?',['Filtration','Sieving','Magnetic separation','Simple distillation'],'Simple distillation','Water boils into vapour and is condensed into a separate vessel. The salt stays behind.'],
    ['History','medium','Who founded the Mauryan Empire?',['Bindusara','Ashoka','Chandragupta Maurya','Kanishka'],'Chandragupta Maurya','Chandragupta founded the Mauryan Empire. Bindusara and Ashoka ruled after him.'],
    ['Geography','easy','The Tropic of Capricorn lies in which hemisphere relative to the Equator?',['Northern','Southern','Both','Neither'],'Southern','The Tropic of Capricorn lies at about 23.5° south latitude.']
  ]),
  ...questions('m1-quant', quant, [
    ['Percentages','medium','A salary is increased by 20% and the new salary is then reduced by 20%. What is the net change?',['No change','2% decrease','4% decrease','4% increase'],'4% decrease','The final multiplier is 1.20 × 0.80 = 0.96.'],
    ['Time and work','medium','A completes a job in 10 days and B in 15 days. How many days do they take working together at constant rates?',['5','6','8','12.5'],'6','Their combined rate is 1/10 + 1/15 = 1/6 job per day.'],
    ['Average','medium','The average of five scores is 18. After a sixth score is added the average is 20. What is the sixth score?',['20','24','28','30'],'30','Subtract the old total of 90 from the new total of 120.'],
    ['Time and distance','medium','A train 180 m long passes a stationary post in 12 seconds. What is its speed?',['45 km/h','48 km/h','54 km/h','60 km/h'],'54 km/h','Speed is 180/12 = 15 m/s. Multiply by 3.6 to get 54 km/h.'],
    ['Algebra','medium','If x + 1/x = 5 and x is nonzero, find x² + 1/x².',['21','23','25','27'],'23','Squaring gives x² + 2 + 1/x² = 25. Subtract 2.']
  ]),
  ...questions('m1-eng', english, [
    ['Articles','easy','Choose the article: “This is ___ unique opportunity.”',['a','an','any','no article'],'a','Unique starts with the consonant sound /j/, as in you, so use a.'],
    ['Prepositions','easy','Complete the sentence: “We arrived ___ the station just before noon.”',['on','at','onto','with'],'at','Arrive at is used for a particular point or facility such as a station.'],
    ['Tenses','medium','Choose the form that explicitly marks the departure as completed before the speaker arrived: “When I reached the station, the train ___.”',['will leave','leaves','had left','is leaving'],'had left','The past perfect places the departure before the past event reached.'],
    ['Idioms','medium','What does “spill the beans” mean?',['Reveal a secret','Waste money','Lose an opportunity','Start an argument'],'Reveal a secret','The idiom means to disclose information that was supposed to remain secret.'],
    ['One-word substitution','easy','What is a person who studies fossils called?',['Meteorologist','Palaeontologist','Seismologist','Botanist'],'Palaeontologist','Palaeontology studies ancient life through fossils.']
  ])
];

const mockTwo = [
  ...questions('m2-reason', reasoning, [
    ['Analogy','medium','Barometer is to atmospheric pressure as hygrometer is to what?',['Sound intensity','Wind speed','Humidity','Light intensity'],'Humidity','A hygrometer measures the humidity of air.'],
    ['Syllogism','medium','No painters are divers. Some teachers are painters. Which conclusion follows?',['All teachers are divers','Some divers are painters','No teachers are painters','Some teachers are not divers'],'Some teachers are not divers','At least one teacher is a painter and therefore cannot be a diver.'],
    ['Direction','medium','Starting at the origin, a courier walks 9 m east and then 12 m north. What is the straight-line distance back to the origin?',['12 m','15 m','18 m','21 m'],'15 m','The two displacement components form the legs of a right triangle. Its hypotenuse is √(81 + 144) = 15 m.'],
    ['Classification','easy','Which is the only two-dimensional figure in this list?',['Cube','Sphere','Cylinder','Triangle'],'Triangle','A triangle is a plane figure. The other choices are solids.'],
    ['Coding-decoding','medium','A code assigns each letter its reverse alphabet position, so A = 26 and Z = 1. What is the sum of the codes for B and Y?',['25','26','27','28'],'27','B maps to 25 and Y maps to 2. Their sum is 27.']
  ]),
  ...questions('m2-ga', awareness, [
    ['Biology','easy','Which part of the human digestive tract absorbs most digested nutrients?',['Stomach','Oesophagus','Small intestine','Large intestine'],'Small intestine','Most digested nutrients are absorbed across the lining of the small intestine, whose villi increase the surface area.'],
    ['Physics','medium','A boat floats steadily in still water. What is true about the buoyant force on it?',['It is zero','It equals the boat’s weight','It is twice the boat’s weight','It depends only on the material of the hull'],'It equals the boat’s weight','With no vertical acceleration, upward buoyancy balances downward weight.'],
    ['Chemistry','easy','Which allotrope of carbon has layers that can slide past one another, giving it lubricating properties?',['Diamond','Graphite','Quartz','Calcite'],'Graphite','Strong bonds hold each graphite layer together, while weaker interactions between layers allow sliding.'],
    ['Geography','easy','The ozone layer that absorbs much of the Sun’s ultraviolet radiation is concentrated in which atmospheric layer?',['Troposphere','Stratosphere','Mesosphere','Exosphere'],'Stratosphere','Most atmospheric ozone is concentrated in the stratosphere.'],
    ['Economics','easy','Which of these occupations belongs to the tertiary sector?',['Growing wheat','Mining iron ore','Manufacturing steel','Providing bus transport'],'Providing bus transport','The tertiary sector provides services, including passenger transport.']
  ]),
  ...questions('m2-quant', quant, [
    ['Simple interest','medium','At simple interest of 8% per annum, how long does an investment take to earn interest equal to 24% of its principal?',['2 years','2.5 years','3 years','4 years'],'3 years','Simple interest accrues at 8% of the original principal each year. Divide 24% by 8%.'],
    ['Profit and loss','medium','A shirt has a marked price of ₹750. After a discount of 12%, it still earns a profit of ₹60. What was the cost price?',['₹570','₹600','₹630','₹660'],'₹600','The selling price is 750 × 0.88 = 660. Subtract the profit of 60.'],
    ['Ratio','medium','A mixture contains juice and water in the ratio 5:2. If it contains 15 litres of juice, how much water must be added to make the ratio 3:2?',['2 L','3 L','4 L','6 L'],'4 L','It starts with 6 L of water. Keeping juice at 15 L requires 10 L of water for 3:2, so add 4 L.'],
    ['Time and distance','medium','A rider covers the same distance at 30 km/h outward and 60 km/h on the return. What is the average speed for the whole trip?',['35 km/h','40 km/h','45 km/h','50 km/h'],'40 km/h','For leg length d, total time is d/30 + d/60 = d/20 and total distance is 2d.'],
    ['Mensuration','easy','A cylinder has radius 4 cm and height 7 cm. What is its curved surface area?',['28π cm²','44π cm²','56π cm²','112π cm²'],'56π cm²','Curved area equals circumference times height, 2π × 4 × 7 = 56π cm².']
  ]),
  ...questions('m2-eng', english, [
    ['Subject–verb agreement','medium','Choose the verb: “Each of the folders ___ a separate label.”',['have','has','having','were having'],'has','Each is the singular subject. The intervening plural noun folders does not determine agreement.'],
    ['Vocabulary','easy','Choose the closest meaning of meticulous.',['Careless','Hasty','Very attentive to detail','Easily persuaded'],'Very attentive to detail','Meticulous describes unusually careful attention to details.'],
    ['Prepositions','medium','Complete the sentence: “The committee consists ___ five elected members.”',['from','with','by','of'],'of','Consist of introduces the components of a whole.'],
    ['Idioms','easy','If someone is “on the fence” about a proposal, what does it mean?',['They are undecided','They strongly support it','They drafted it','They disclosed it early'],'They are undecided','On the fence means someone has not committed to either side.'],
    ['Tenses','medium','Choose the verb form: “By next Friday, we ___ the audit.” Choose the future perfect.',['completed','will have completed','had completed','have completed yesterday'],'will have completed','The future perfect describes an action expected to be complete by a specified future point.']
  ])
];

export const cglMocks = [
  {id:'cgl-tier1-mini-01', title:'SSC CGL Tier I Mini Mock 1', questions:mockOne},
  {id:'cgl-tier1-mini-02', title:'SSC CGL Tier I Mini Mock 2', questions:mockTwo}
];

export const cglMockRules = {minutes:12, correctMark:2, penalty:0.5};
export const cglNotice = 'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf';
export const cglPaperNotices = [
  {
    cycle:2026,
    tier:'Tier I',
    date:'2026-11-04',
    examDates:'30 September–28 October 2026',
    key:'Tentative answer keys and candidate response sheets',
    access:'Candidate login was required during the 4–7 November 2026 window. SSC restricts saved papers to personal use. The notice gives the exam date range; individual shifts were not verified.',
    url:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/writeup_04112026.pdf'
  },
  {
    cycle:2025,
    tier:'Tier II',
    date:'2026-06-17',
    examDates:'18–19 January 2026',
    schedule:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/CGLE2025ImportantNoticedated19_12_2025.pdf',
    key:'Final answer keys and candidate response sheets',
    access:'SSC provided individual access by candidate login from 17 June to 16 July 2026. The official schedule lists papers by date. Individual question sheets and answer keys were available through candidate login.',
    url:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Final_writeup_17062026.pdf'
   },
  {
    cycle:2025,
    tier:'Tier I',
    date:'2026-01-09',
    examDates:'12–26 September 2025 and 14 October 2025 (re-examination)',
    schedule:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/writeup_181225.pdf',
    key:'Final answer keys and candidate response sheets',
    access:'Individual keys and response sheets required candidate login. The SSC access window closed on 8 February 2026.',
    url:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Answer_key_09012025.pdf'
  }
];
