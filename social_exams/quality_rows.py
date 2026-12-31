"""Independently reviewed original SSC-style learning tasks; not official PYQs."""
from priority import TOPICS, SYLLABUS
from dataclasses import replace

ROWS=[
 [
  "polity-01",
  "Indian polity",
  "Which article empowers High Courts to issue writs for rights beyond Fundamental Rights?",
  "Article 226",
  [
   "Article 32",
   "Article 280",
   "Article 324"
  ],
  "Article 226 lets High Courts issue writs for Fundamental Rights and other legal purposes. Article 32 provides Supreme Court remedies specifically to enforce Fundamental Rights.",
  "High Court: 226. Supreme Court: 32 for Fundamental Rights.",
  "मौलिक अधिकारों के अलावा अन्य अधिकारों के लिए उच्च न्यायालय को रिट जारी करने की शक्ति कौन-सा अनुच्छेद देता है?",
  "अनुच्छेद 226 के तहत उच्च न्यायालय मौलिक और अन्य कानूनी अधिकारों के लिए रिट जारी कर सकता है।",
  [
   "अनुच्छेद 226",
   "अनुच्छेद 32",
   "अनुच्छेद 280",
   "अनुच्छेद 324"
  ],
  "https://www.legislative.gov.in/static/uploads/2025/07/359f70a69695affb9d72f8393102bd2e.pdf#page=265"
 ],
 [
  "polity-02",
  "Indian polity",
  "Which body recommends how shareable tax revenue is divided between the Union and States?",
  "Finance Commission",
  [
   "Election Commission",
   "GST Council",
   "NITI Aayog"
  ],
  "Under Article 280 the Finance Commission recommends how divisible tax revenue is shared between the Union and States. The GST Council deals with GST matters, not general tax devolution.",
  "Article 280: Finance Commission.",
  "केंद्र और राज्यों के बीच कर की रकम बाँटने की सिफारिश कौन-सी संस्था करती है?",
  "अनुच्छेद 280 के तहत वित्त आयोग केंद्र और राज्यों में कर बाँटने की सिफारिश करता है।",
  [
   "वित्त आयोग",
   "चुनाव आयोग",
   "जीएसटी परिषद",
   "नीति आयोग"
  ],
  "https://www.legislative.gov.in/static/uploads/2025/07/a9a17323c7cf9baa66a29fa8887e5c3e.pdf#page=192"
 ],
 [
  "history-01",
  "Indian history",
  "Gandhi's action at Dandi marked the start of which national movement?",
  "Civil Disobedience Movement",
  [
   "Quit India Movement",
   "Non-Cooperation Movement",
   "Swadeshi Movement"
  ],
  "At Dandi in April 1930, Gandhi broke the salt law by making salt. This launched Civil Disobedience, a peaceful defiance of colonial laws, unlike the earlier refusal to cooperate with British institutions.",
  "Non-Cooperation: boycott. Civil Disobedience: break unjust laws.",
  "गांधीजी की दांडी में कार्रवाई से कौन-सा राष्ट्रीय आंदोलन शुरू हुआ?",
  "अप्रैल 1930 में दांडी में गांधीजी ने नमक कानून तोड़ा। इससे सविनय अवज्ञा आंदोलन शुरू हुआ।",
  [
   "सविनय अवज्ञा आंदोलन",
   "भारत छोड़ो आंदोलन",
   "असहयोग आंदोलन",
   "स्वदेशी आंदोलन"
  ],
  "https://www.ncert.nic.in/textbook/pdf/jess302.pdf#page=11"
 ],
 [
  "history-02",
  "Indian history",
  "Which land-revenue system permanently fixed what Bengal zamindars owed the East India Company?",
  "Permanent Settlement",
  [
   "Ryotwari System",
   "Mahalwari System",
   "Subsidiary Alliance"
  ],
  "Under the Permanent Settlement of 1793, Bengal zamindars collected rent from peasants and paid a fixed amount of revenue to the Company. A zamindar could lose the estate for non-payment.",
  "Company revenue was fixed, not the rent peasants paid.",
  "बंगाल में किस व्यवस्था ने जमींदारों का कंपनी को लगान हमेशा तय किया?",
  "1793 के स्थायी बंदोबस्त में जमींदारों को कंपनी को तय लगान देना था।",
  [
   "स्थायी बंदोबस्त",
   "रैयतवाड़ी व्यवस्था",
   "महालवाड़ी व्यवस्था",
   "सहायक संधि"
  ],
  "https://ncert.nic.in/textbook/pdf/hess203.pdf#page=3"
 ],
 [
  "geography-01",
  "Indian geography",
  "Why is the region east of the Western Ghats generally drier during the Arabian Sea monsoon?",
  "Air descends and warms",
  [
   "Moist winds rise on eastern slopes",
   "Bay of Bengal blocks all winds",
   "No summer heating"
  ],
  "Moist winds rise and cool on western slopes, causing heavy rain. After crossing the range, air sinks and warms, so less rain falls on the eastern side. This is called a rain-shadow area.",
  "Windward: rising and cooling. Leeward: sinking and warming.",
  "अरब सागर के मानसून में पश्चिमी घाट के पूर्व में कम बारिश क्यों होती है?",
  "पश्चिम में हवा ठंडी होकर बारिश देती है। पूर्व में नीचे उतरकर गर्म होती है।",
  [
   "हवा नीचे उतरकर गर्म होती है",
   "नम हवा पूर्व में ऊपर चढ़ती है",
   "बंगाल की खाड़ी हवा रोकती है",
   "गर्मियों में गर्मी नहीं होती"
  ],
  "https://www.ncert.nic.in/textbook/pdf/kegy104.pdf#page=9"
 ],
 [
  "geography-02",
  "Indian geography",
  "Which pair of west-flowing rivers forms major estuaries on India's western coast?",
  "Narmada and Tapi",
  [
   "Mahanadi and Godavari",
   "Krishna and Kaveri",
   "Ganga and Brahmaputra"
  ],
  "Narmada and Tapi flow toward the Arabian Sea and are known for major estuaries. The other three pairs drain toward the Bay of Bengal and form or contribute to delta regions.",
  "Narmada and Tapi: western estuaries, not eastern deltas.",
  "पश्चिम की ओर बहने वाली किन दो नदियों के बड़े ज्वारनदमुख हैं?",
  "नर्मदा और ताप्ती अरब सागर में मिलती हैं और बड़े ज्वारनदमुख बनाती हैं।",
  [
   "नर्मदा और ताप्ती",
   "महानदी और गोदावरी",
   "कृष्णा और कावेरी",
   "गंगा और ब्रह्मपुत्र"
  ],
  "https://ncert.nic.in/textbook/pdf/gees101.pdf#page=19"
 ],
 [
  "science-01",
  "General science",
  "Which image property makes a convex mirror useful for observing traffic behind a vehicle?",
  "Upright, smaller image with wider view",
  [
   "Enlarged inverted image",
   "Upright image with narrow view",
   "Only a same-size image"
  ],
  "The outward-curved convex mirror gives an upright but smaller virtual image. Its larger field of view lets a driver see more of the road than a plane mirror would.",
  "Convex: small, upright image, wide view.",
  "वाहन के पीछे का ट्रैफिक देखने में उत्तल दर्पण की कौन-सी खासियत काम आती है?",
  "उत्तल दर्पण सीधी, छोटी तस्वीर बनाता है और सड़क का बड़ा हिस्सा दिखाता है।",
  [
   "सीधी छोटी तस्वीर और ज्यादा इलाका",
   "बड़ी उलटी तस्वीर",
   "सीधी तस्वीर और कम इलाका",
   "सिर्फ बराबर आकार की तस्वीर"
  ],
  "https://www.ncert.nic.in/textbook/pdf/jesc109.pdf#page=9"
 ],
 [
  "science-02",
  "General science",
  "Which lens corrects myopia by helping distant objects focus on the retina?",
  "Concave lens",
  [
   "Convex lens",
   "Plane glass",
   "Cylindrical lens"
  ],
  "In myopia, light from a distant object focuses in front of the retina. A concave lens spreads incoming rays so they can be focused on the retina; convex lenses correct ordinary hypermetropia.",
  "Myopia: distant blur, concave lens.",
  "दूर की चीजें धुंधली दिखने की समस्या में कौन-सा लेंस मदद करता है?",
  "मायोपिया में रोशनी रेटिना से पहले फोकस होती है। अवतल लेंस किरणें फैलाता है।",
  [
   "अवतल लेंस",
   "उत्तल लेंस",
   "सपाट काँच",
   "बेलनाकार लेंस"
  ],
  "https://ncert.nic.in/vocational/pdf/kevt103.pdf#page=8"
 ],
 [
  "grammar-01",
  "Grammar and error spotting",
  "Which option completes 'The list of selected candidates ___ published yesterday'?",
  "was",
  [
   "were",
   "is",
   "have been"
  ],
  "The subject is list, not candidates. Yesterday puts the action in the past. The singular past form is was: the list was published yesterday.",
  "Find the main noun before matching the verb.",
  "",
  "",
  [],
  ""
 ],
 [
  "grammar-02",
  "Grammar and error spotting",
  "Which option completes 'By the time we reached the station, the train ___ already left'?",
  "had",
  [
   "has",
   "is",
   "will have"
  ],
  "Both events happened in the past; the train left first. Use had + past participle for the earlier completed action: had left. The other forms do not express the earlier completed past action.",
  "Earlier of two completed past actions: past perfect.",
  "",
  "",
  [],
  ""
 ],
 [
  "grammar-03",
  "Grammar and error spotting",
  "Which option completes '___ the heavy rainfall, the match continued'?",
  "Despite",
  [
   "Although",
   "Because",
   "In spite"
  ],
  "Despite is followed by a noun phrase, here the heavy rainfall. Although needs a clause, such as although it rained. In spite needs of.",
  "Despite + noun; although + subject and verb.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-01",
  "Vocabulary",
  "In 'Her reply was evasive and avoided the issue', which word is closest to evasive?",
  "Indirect",
  [
   "Frank",
   "Accurate",
   "Concise"
  ],
  "An evasive reply avoids giving a clear answer. Frank means open and direct; concise means brief. The clue 'avoided the issue' makes indirect the best fit.",
  "Use nearby words to identify the intended meaning.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-02",
  "Vocabulary",
  "In 'The new measures helped alleviate hardship', which word is closest to alleviate?",
  "Relieve",
  [
   "Intensify",
   "Prolong",
   "Conceal"
  ],
  "Alleviate means make a problem or suffering less severe. Relieve fits that sense; intensify means make it stronger, and prolong means make it last longer.",
  "Alleviate = reduce suffering, not hide it.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-01",
  "One-word substitution",
  "What is a person who speaks many languages called?",
  "Polyglot",
  [
   "Orator",
   "Lexicographer",
   "Interpreter"
  ],
  "A polyglot speaks several languages. An orator gives speeches; a lexicographer prepares dictionaries; an interpreter translates speech. These roles do not necessarily mean knowing many languages.",
  "Poly = many; glot relates to language.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-02",
  "One-word substitution",
  "Which word describes someone who cannot be corrected or reformed?",
  "Incorrigible",
  [
   "Infallible",
   "Invincible",
   "Indispensable"
  ],
  "Incorrigible describes someone resistant to correction. Infallible means incapable of error, invincible means impossible to defeat, and indispensable means essential.",
  "Break down in- + corrigible (able to be corrected).",
  "",
  "",
  [],
  ""
 ],
 [
  "series-01",
  "Number series",
  "Which number comes next in 7, 10, 20, 23, 46, 49?",
  "98",
  [
   "52",
   "95",
   "100"
  ],
  "Operations alternate: +3, then ×2. 7+3=10; 10×2=20; 20+3=23; 23×2=46; 46+3=49. Now double 49 to get 98.",
  "If gaps keep changing, test alternating operations.",
  "7, 10, 20, 23, 46, 49 के बाद अगली संख्या क्या होगी?",
  "पहले 3 जोड़ें, फिर 2 से गुणा करें। 46+3=49, फिर 49×2=98।",
  [],
  ""
 ],
 [
  "series-02",
  "Number series",
  "Which number comes next in 11, 15, 24, 40, 65?",
  "101",
  [
   "90",
   "95",
   "100"
  ],
  "The differences are 4, 9, 16 and 25: consecutive squares 2², 3², 4², 5². Next gap is 6²=36. Therefore add 36 to 65 and get 101.",
  "Check whether increasing gaps are perfect squares.",
  "श्रृंखला 11, 15, 24, 40, 65 में अगली संख्या क्या है?",
  "अंतर 4, 9, 16, 25 हैं। अगला अंतर 36 है। 65+36=101।",
  [],
  ""
 ],
 [
  "analogy-01",
  "Number analogy",
  "If 4 relates to 20 and 6 relates to 42, what relates to 9 by the same rule?",
  "90",
  [
   "81",
   "72",
   "99"
  ],
  "Multiply each number by its next integer: 4×5=20 and 6×7=42. Apply the same rule to 9: 9×10=90. Both original pairs use this rule.",
  "Check both sample pairs before choosing a relationship.",
  "अगर 4 से 20 और 6 से 42 बने, तो उसी नियम से 9 से क्या बनेगा?",
  "हर संख्या को अगली संख्या से गुणा करें: 9×10=90।",
  [],
  ""
 ],
 [
  "analogy-02",
  "Number analogy",
  "If 5 relates to 24 and 8 relates to 63, what relates to 11 by the same rule?",
  "120",
  [
   "121",
   "110",
   "122"
  ],
  "Square the number and subtract one: 5²−1=24; 8²−1=63; 11²−1=120. The distractor 121 misses the final subtraction.",
  "A square near each result is a useful clue.",
  "अगर 5 से 24 और 8 से 63 बने, तो उसी नियम से 11 से क्या बनेगा?",
  "हर संख्या का वर्ग लेकर 1 घटाएँ। 11²−1=121−1=120।",
  [],
  ""
 ],
 [
  "code-01",
  "Coding and decoding",
  "If LAMP is coded as QNBM and CARD as ESBD, how is MINT coded by the same rule?",
  "UOJN",
  [
   "NJOU",
   "TNIM",
   "UOJM"
  ],
  "Reverse the letters first, then advance each letter by one. LAMP→PMAL→QNBM; CARD→DRAC→ESBD; MINT→TNIM→UOJN.",
  "Check letter order before applying the letter shift.",
  "अगर LAMP का कोड QNBM और CARD का ESBD है, तो MINT का कोड क्या होगा?",
  "पहले अक्षर उलटें, फिर हर अक्षर एक आगे बढ़ाएँ: MINT → TNIM → UOJN।",
  [],
  ""
 ],
 [
  "code-02",
  "Coding and decoding",
  "If PACE is coded as QZDD and MILD as NHMC, how is RAIN coded?",
  "SZJM",
  [
   "SBJO",
   "QZHM",
   "SZJN"
  ],
  "Move odd-position letters forward one; even-position letters backward one. P→Q, A→Z, C→D, E→D. R→S, A→Z, I→J, N→M: SZJM.",
  "Alternating shifts can move first and third letters together.",
  "अगर PACE का कोड QZDD और MILD का NHMC है, तो RAIN का कोड क्या होगा?",
  "पहला और तीसरा अक्षर एक आगे, दूसरा और चौथा एक पीछे करें।",
  [],
  ""
 ],
 [
  "blood-01",
  "Blood relations",
  "Asha is the mother of both Meera and Raj. Asha's father is Dev. How is Dev related to Meera?",
  "Maternal grandfather",
  [
   "Paternal grandfather",
   "Maternal uncle",
   "Father"
  ],
  "Asha is Meera's mother. Dev is Asha's father, so he is Meera's mother's father. This is the maternal grandfather, rather than the father's father.",
  "Maternal means mother's side; paternal means father's side.",
  "आशा मीरा और राज की माँ है। आशा के पिता देव हैं। देव का मीरा से क्या रिश्ता है?",
  "आशा मीरा की माँ है और देव आशा के पिता हैं, इसलिए देव मीरा के नाना हैं।",
  [
   "नाना",
   "दादा",
   "मामा",
   "पिता"
  ],
  ""
 ],
 [
  "blood-02",
  "Blood relations",
  "Kunal is Priya's brother. Priya is the mother of Anya. How is Kunal related to Anya?",
  "Maternal uncle",
  [
   "Paternal uncle",
   "Grandfather",
   "Brother"
  ],
  "Priya is Anya's mother. Kunal is Priya's brother, hence Anya's mother's brother. That is a maternal uncle, not her father's brother.",
  "Start at the person named after 'related to'.",
  "कुणाल प्रिया का भाई है। प्रिया अन्या की माँ है। कुणाल का अन्या से क्या रिश्ता है?",
  "कुणाल अन्या की माँ का भाई है, यानी अन्या का मामा।",
  [
   "मामा",
   "चाचा या ताऊ",
   "दादा या नाना",
   "भाई"
  ],
  ""
 ],
 [
  "vocab-03",
  "Vocabulary",
  "In 'The committee reached a unanimous decision.', which word is closest to 'unanimous'?",
  "Agreed by all",
  [
   "Reached quickly",
   "Uncertain",
   "Opposed by all"
  ],
  "Unanimous means every member agreed. A decision may be reached quickly or slowly, but speed does not tell us whether everyone supported it.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-04",
  "Vocabulary",
  "In 'The evidence was insufficient to establish the claim.', which word is closest to 'insufficient'?",
  "Inadequate",
  [
   "Excessive",
   "Precise",
   "Reliable"
  ],
  "Insufficient means not enough for the purpose. Here the evidence did not meet the amount or standard needed. Excessive means more than is needed.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-05",
  "Vocabulary",
  "In 'The instructions were ambiguous.', which word is closest to 'ambiguous'?",
  "Open to more than one meaning",
  [
   "Highly accurate",
   "Clearly explained",
   "Completely irrelevant"
  ],
  "Ambiguous wording allows different interpretations. Someone may follow an instruction in different ways because it is unclear, not because the instruction is irrelevant.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-06",
  "Vocabulary",
  "In 'The witness gave a candid account of the incident.', which word is closest to 'candid'?",
  "Frank",
  [
   "Hesitant",
   "Misleading",
   "Brief"
  ],
  "Candid means open and honest, without trying to hide one's opinion. Frank fits this meaning; a brief account can still conceal important information.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-07",
  "Vocabulary",
  "In 'The storm caused extensive damage.', which word is closest to 'extensive'?",
  "Widespread",
  [
   "Minor",
   "Temporary",
   "Accidental"
  ],
  "Extensive describes a large amount or area. Widespread damage covers a broad area; temporary describes duration, not extent.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-08",
  "Vocabulary",
  "In 'The manager was reluctant to approve the request.', which word is closest to 'reluctant'?",
  "Unwilling",
  [
   "Anxious",
   "Delighted",
   "Indifferent"
  ],
  "Reluctant means not willing or hesitant to do something. The manager did not want to approve readily. Delighted would express a positive reaction.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-09",
  "Vocabulary",
  "In 'The team had to devise a new strategy.', which word is closest to 'devise'?",
  "Plan",
  [
   "Abandon",
   "Copy",
   "Criticise"
  ],
  "To devise is to come up with a method or plan. A new strategy must be designed; abandon means to give it up, rather than create it.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-10",
  "Vocabulary",
  "In 'She showed remarkable perseverance despite repeated failures.', which word is closest to 'perseverance'?",
  "Persistence",
  [
   "Impatience",
   "Disbelief",
   "Indifference"
  ],
  "Perseverance is continued effort despite difficulties. Repeated failure did not stop her. Persistence best matches this idea, rather than losing patience.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-11",
  "Vocabulary",
  "In 'The teacher gave a lucid explanation of the rule.', which word is closest to 'lucid'?",
  "Clear",
  [
   "Confusing",
   "Lengthy",
   "Unrelated"
  ],
  "Lucid describes something easy to understand. A lucid explanation makes the rule clear. A lengthy explanation is not necessarily easy to understand.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-12",
  "Vocabulary",
  "In 'The obsolete equipment was replaced.', which word is closest to 'obsolete'?",
  "Outdated",
  [
   "Efficient",
   "Expensive",
   "Portable"
  ],
  "Obsolete equipment is no longer in common use because it has been superseded. Its price and portability are separate from whether the technology is outdated.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-13",
  "Vocabulary",
  "In 'Her impartial judgment earned everyone's trust.', which word is closest to 'impartial'?",
  "Unbiased",
  [
   "Uncertain",
   "Unfair",
   "Hasty"
  ],
  "Impartial means not favouring one side over another. An impartial decision is unbiased; a hasty decision is one taken too quickly, which is a different quality.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-14",
  "Vocabulary",
  "In 'The team made a futile attempt to repair the damaged device.', which word is closest to 'futile'?",
  "Useless",
  [
   "Successful",
   "Necessary",
   "Careful"
  ],
  "A futile attempt produces no useful result. The effort may be careful or necessary at first, but futile describes its lack of success.",
  "Use the sentence context, not merely the sound of the word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-03",
  "One-word substitution",
  "Which term describes a person who gives money to help others?",
  "Philanthropist",
  [
   "Misanthrope",
   "Economist",
   "Arbitrator"
  ],
  "A philanthropist uses money or resources to support the welfare of others. A misanthrope dislikes people, an economist studies the economy, and an arbitrator settles disputes.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-04",
  "One-word substitution",
  "Which term describes the study of birds?",
  "Ornithology",
  [
   "Entomology",
   "Botany",
   "Geology"
  ],
  "Ornithology is the scientific study of birds. Entomology studies insects, botany studies plants, and geology studies Earth materials.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-05",
  "One-word substitution",
  "Which term describes a person who walks in their sleep?",
  "Somnambulist",
  [
   "Insomniac",
   "Pedestrian",
   "Automaton"
  ],
  "A somnambulist walks while asleep. Insomnia is difficulty sleeping, and a pedestrian walks while awake. The key idea is movement during sleep.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-06",
  "One-word substitution",
  "Which term describes a speech made without prior preparation?",
  "Extempore",
  [
   "Monologue",
   "Prologue",
   "Eulogy"
  ],
  "An extempore speech is delivered without advance preparation. A monologue is a long speech by one speaker, a prologue introduces a work, and a eulogy praises a person.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-07",
  "One-word substitution",
  "Which term describes a government ruled by a small group?",
  "Oligarchy",
  [
   "Monarchy",
   "Democracy",
   "Anarchy"
  ],
  "An oligarchy concentrates political power in a small group. Monarchy is rule by a monarch, democracy involves rule by the people, and anarchy lacks government.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-08",
  "One-word substitution",
  "Which term describes a person who dislikes humankind?",
  "Misanthrope",
  [
   "Philanthropist",
   "Optimist",
   "Pacifist"
  ],
  "A misanthrope has a dislike or distrust of people in general. A philanthropist helps others, an optimist expects good outcomes, and a pacifist opposes war.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-09",
  "One-word substitution",
  "Which term describes a person who studies insects?",
  "Entomologist",
  [
   "Ornithologist",
   "Geologist",
   "Botanist"
  ],
  "An entomologist studies insects. Birds are studied by ornithologists; geology studies Earth materials, and botany is the study of plants.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-10",
  "One-word substitution",
  "Which term describes a book written by a person about their own life?",
  "Autobiography",
  [
   "Biography",
   "Anthology",
   "Bibliography"
  ],
  "An autobiography is the account of the writer's own life. A biography describes someone's life but is written by another person. An anthology is a collection of works.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-11",
  "One-word substitution",
  "Which term describes the scientific study of the origin and history of words?",
  "Etymology",
  [
   "Ecology",
   "Ethnology",
   "Phonetics"
  ],
  "Etymology traces the origins and historical development of words. Phonetics studies speech sounds; ecology studies relationships between organisms and their environment.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-12",
  "One-word substitution",
  "Which term describes a person who does not eat any animal products?",
  "Vegan",
  [
   "Vegetarian",
   "Carnivore",
   "Omnivore"
  ],
  "A vegan avoids foods derived from animals, including dairy and eggs. A vegetarian may consume dairy or eggs, while a carnivore eats meat.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "polity-03",
  "Indian polity",
  "What is the maximum time Rajya Sabha has to return a Money Bill with recommendations?",
  "14 days",
  [
   "7 days",
   "30 days",
   "6 months"
  ],
  "Article 109 allows Rajya Sabha to recommend changes within 14 days. Lok Sabha can accept or reject them. If the bill is not returned in time, the Lok Sabha version is deemed passed by both Houses.",
  "Money Bill: Lok Sabha starts it and decides recommendations.",
  "राज्यसभा को धन विधेयक सिफारिशों के साथ लौटाने के लिए अधिकतम कितने दिन मिलते हैं?",
  "राज्यसभा के पास 14 दिन हैं। समय पर नहीं लौटाया तो लोकसभा का विधेयक पारित माना जाता है।",
  [
   "14 दिन",
   "7 दिन",
   "30 दिन",
   "6 महीने"
  ],
  "https://www.legislative.gov.in/static/uploads/2025/08/7af1daa22d65f9d04c00ae9b9aa5a799.pdf#page=144"
 ],
 [
  "history-03",
  "Indian history",
  "In which colonial land-revenue system was assessment made directly with individual cultivators rather than zamindars?",
  "Ryotwari System",
  [
   "Permanent Settlement",
   "Mahalwari System",
   "Subsidiary Alliance"
  ],
  "Ryot means cultivator. In the Ryotwari arrangement the Company assessed cultivated fields and settled revenue directly with cultivators. Mahalwari was based on the village or estate.",
  "Ryot = individual cultivator; mahal = village or estate.",
  "किस अंग्रेजी राजस्व व्यवस्था में लगान सीधे किसानों से तय था?",
  "रैयतवाड़ी में कंपनी सीधे किसान की जमीन का लगान तय करती थी।",
  [
   "रैयतवाड़ी व्यवस्था",
   "स्थायी बंदोबस्त",
   "महालवाड़ी व्यवस्था",
   "सहायक संधि"
  ],
  "https://ncert.nic.in/textbook/pdf/hess203.pdf#page=4"
 ],
 [
  "geography-03",
  "Indian geography",
  "Which soil, common in the Deccan Trap region, retains moisture well and is suited to cotton?",
  "Black soil",
  [
   "Laterite soil",
   "Desert soil",
   "Mountain soil"
  ],
  "Black or regur soil develops in the Deccan basalt region. Its fine clayey material holds moisture well, helping cotton cultivation. This is why black soil is often called black cotton soil.",
  "Deccan basalt + moisture retention + cotton = black soil.",
  "दक्कन में कपास के लिए अच्छी, नमी रोकने वाली मिट्टी कौन-सी है?",
  "काली मिट्टी की बारीक चिकनी मिट्टी नमी रोकती है और कपास के लिए उपयोगी है।",
  [
   "काली मिट्टी",
   "लैटराइट मिट्टी",
   "रेगिस्तानी मिट्टी",
   "पहाड़ी मिट्टी"
  ],
  "https://www.ncert.nic.in/textbook/pdf/jess101.pdf#page=7"
 ],
 [
  "science-03",
  "General science",
  "Why does coating an iron gate with paint help prevent rusting?",
  "It blocks contact with air and moisture",
  [
   "It adds oxygen to the iron",
   "It removes carbon from iron",
   "It makes iron non-metallic"
  ],
  "Rusting of iron needs oxygen and water. A continuous paint layer separates iron from air and moisture, reducing the reaction. A scratched patch may still rust.",
  "Rusting needs oxygen and water; isolate the iron.",
  "लोहे के गेट पर रंग लगाने से जंग लगने की संभावना क्यों कम होती है?",
  "जंग के लिए ऑक्सीजन और पानी चाहिए। रंग की परत इन दोनों को लोहे से दूर रखती है।",
  [
   "हवा और नमी से संपर्क रोकता है",
   "लोहे में ऑक्सीजन जोड़ता है",
   "लोहे से कार्बन हटाता है",
   "लोहे को अधातु बनाता है"
  ],
  "https://www.ncert.nic.in/textbook/pdf/gesc105.pdf#page=6"
 ],
 [
  "vocab-15",
  "Vocabulary",
  "In 'The judge dismissed the frivolous claim.', which word is closest to 'frivolous'?",
  "Trivial",
  [
   "Serious",
   "Complicated",
   "Unresolved"
  ],
  "A frivolous claim lacks serious purpose or merit. Trivial means of little importance, whereas serious describes a claim deserving careful attention.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-16",
  "Vocabulary",
  "In 'The explorers faced an arduous journey.', which word is closest to 'arduous'?",
  "Strenuous",
  [
   "Brief",
   "Pleasant",
   "Simple"
  ],
  "An arduous journey involves great effort or difficulty. Strenuous matches the demand for effort; a brief journey may still be very hard.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-17",
  "Vocabulary",
  "In 'Her response was succinct.', which word is closest to 'succinct'?",
  "Concise",
  [
   "Confused",
   "Detailed",
   "Repeated"
  ],
  "Succinct describes an expression that is clear and brief, without unnecessary words. Concise matches this meaning; detailed and repeated imply more information.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-18",
  "Vocabulary",
  "In 'The medicine produced a transient effect.', which word is closest to 'transient'?",
  "Temporary",
  [
   "Permanent",
   "Gradual",
   "Severe"
  ],
  "Transient means lasting only a short time. The effect disappears after a while. Permanent means lasting indefinitely, while severe describes intensity rather than duration.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-19",
  "Vocabulary",
  "In 'The workers were given adequate resources.', which word is closest to 'adequate'?",
  "Sufficient",
  [
   "Limited",
   "Excessive",
   "Defective"
  ],
  "Adequate resources are enough for the job at hand. Sufficient has the same sense. Excessive means more than necessary, not simply enough.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-20",
  "Vocabulary",
  "In 'He tried to deter the children from entering.', which word is closest to 'deter'?",
  "Discourage",
  [
   "Persuade",
   "Accompany",
   "Entertain"
  ],
  "To deter someone is to make them less willing to do something. Discourage is the closest meaning; persuade may instead encourage a person to act.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-13",
  "One-word substitution",
  "Which term describes a person who never drinks alcohol?",
  "Teetotaller",
  [
   "Gourmet",
   "Sommelier",
   "Glutton"
  ],
  "A teetotaller abstains from alcoholic drinks. A gourmet appreciates fine food, a sommelier specialises in wine, and a glutton eats excessively.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-14",
  "One-word substitution",
  "Which term describes a place where bees are kept?",
  "Apiary",
  [
   "Aviary",
   "Aquarium",
   "Arboretum"
  ],
  "An apiary is a place containing beehives. An aviary houses birds, an aquarium houses aquatic life, and an arboretum is a collection of trees.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-15",
  "One-word substitution",
  "Which term describes a person who believes that God does not exist?",
  "Atheist",
  [
   "Theist",
   "Agnostic",
   "Deist"
  ],
  "An atheist does not believe in the existence of a deity. A theist believes in a deity, while agnosticism concerns uncertainty or lack of knowledge about existence.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-16",
  "One-word substitution",
  "Which term describes a system of government by hereditary rulers?",
  "Monarchy",
  [
   "Anarchy",
   "Oligarchy",
   "Republic"
  ],
  "In a hereditary monarchy, the ruler inherits office through a royal family. Anarchy lacks governing authority, and an oligarchy concentrates power in a small group.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-17",
  "One-word substitution",
  "Which term describes a word formed by rearranging the letters of another word?",
  "Anagram",
  [
   "Palindrome",
   "Acronym",
   "Homonym"
  ],
  "An anagram rearranges the same letters into a different word or phrase. A palindrome reads the same backwards, while an acronym uses initial letters.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "oneword-18",
  "One-word substitution",
  "Which term describes a written account of someone's life by another person?",
  "Biography",
  [
   "Autobiography",
   "Bibliography",
   "Diary"
  ],
  "A biography recounts another person's life. An autobiography is written by the person whose life is described, and a bibliography is a list of sources.",
  "Match the complete definition, not just a related word.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-21",
  "Vocabulary",
  "In 'The committee sought to reconcile their differences.', which word is closest to 'reconcile'?",
  "Resolve",
  [
   "Ignore",
   "Worsen",
   "Record"
  ],
  "To reconcile differences is to make opposing views compatible or bring people to agreement. Resolve is the closest meaning in this sentence; worsen means to make the conflict greater.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-22",
  "Vocabulary",
  "In 'The organisation faced severe constraints.', which word is closest to 'constraints'?",
  "Restrictions",
  [
   "Advantages",
   "Promises",
   "Suggestions"
  ],
  "Constraints limit what a person or organisation can do. Restrictions have the same sense. An advantage helps rather than restricts an action.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-23",
  "Vocabulary",
  "In 'He expressed his profound gratitude.', which word is closest to 'profound'?",
  "Deep",
  [
   "Temporary",
   "False",
   "Casual"
  ],
  "Profound describes a feeling or thought that is intense and deep. The gratitude was deeply felt; casual gratitude would be less serious.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-24",
  "Vocabulary",
  "In 'The officer examined the discrepancy in the figures.', which word is closest to 'discrepancy'?",
  "Inconsistency",
  [
   "Agreement",
   "Increase",
   "Explanation"
  ],
  "A discrepancy is a difference or lack of agreement between things that should match. Inconsistency fits when two sets of figures do not agree.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-25",
  "Vocabulary",
  "In 'The decision was taken reluctantly after a long debate.', which word is closest to 'reluctantly'?",
  "Unwillingly",
  [
   "Eagerly",
   "Carelessly",
   "Briefly"
  ],
  "Reluctantly means doing something without being willing or enthusiastic. The decision was taken despite hesitation. Eagerly describes the opposite attitude.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-26",
  "Vocabulary",
  "In 'The report contains a plausible explanation.', which word is closest to 'plausible'?",
  "Believable",
  [
   "Impossible",
   "Definite",
   "Irrelevant"
  ],
  "Plausible means seeming reasonable or believable. It does not mean the explanation has already been proven. Definite describes certainty rather than likelihood.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-27",
  "Vocabulary",
  "In 'The instructions were explicit.', which word is closest to 'explicit'?",
  "Clearly stated",
  [
   "Implied",
   "Complicated",
   "Optional"
  ],
  "Explicit means expressed clearly and directly, leaving little to inference. Implied means suggested without being directly stated. The two contrast with each other.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-28",
  "Vocabulary",
  "In 'The restrictions were imposed to curb inflation.', which word is closest to 'curb'?",
  "Control",
  [
   "Increase",
   "Measure",
   "Predict"
  ],
  "To curb something is to restrain or limit it. The restrictions are meant to control inflation rather than merely measure or predict it.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-29",
  "Vocabulary",
  "In 'The manager gave a coherent account of the problem.', which word is closest to 'coherent'?",
  "Logical",
  [
   "Contradictory",
   "Incomplete",
   "Unrelated"
  ],
  "A coherent account is connected and makes sense as a whole. Its parts fit logically. A contradictory account has statements that cannot all be true.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ],
 [
  "vocab-30",
  "Vocabulary",
  "In 'The old records were preserved.', which word is closest to 'preserved'?",
  "Protected",
  [
   "Destroyed",
   "Altered",
   "Removed"
  ],
  "Preserved means kept safe from damage, loss or destruction. Protected fits the treatment of records, whereas destroying or removing them has a different effect.",
  "Check the intended sense of the word in the sentence.",
  "",
  "",
  [],
  ""
 ]
]
def reviewed_rows():
    from bank import make
    for key, topic, stem, correct, wrong, explanation, tip, hi, hi_exp, hi_options, evidence in ROWS:
        level="Medium" if key in ("grammar-02","code-01") else "Easy"
        q=make("quality-"+key,TOPICS[topic][0],stem,correct,wrong,explanation,tip,level)
        mapping=dict(zip([correct,*wrong],hi_options))
        yield replace(q,topic=topic,hindi_stem=hi,hindi_explanation=hi_exp,
                      hindi_options=tuple(mapping[o] for o in q.options) if mapping else (),
                      evidence=evidence or SYLLABUS)
