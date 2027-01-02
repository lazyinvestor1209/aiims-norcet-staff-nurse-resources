# Optional expressive Kore review payload (held)

Current published pipeline used one sustained `speech_metadata.style` instruction for the whole narration; the voice response may still be too flat. Keep the existing approved stock Kore identity and current Gemini 3.8 Flash Lite TTS model. Do not change any live workflow, slot, existing generated artifact, project quota or account binding.

[Official Google TTS documentation](https://aistudio.google.com/docs/speech-generation) documents the Interactions endpoint, separate verbatim text and sustained delivery annotations, and short human vocal pause tags. Its multi-content REST sample explicitly uses two different speaker identities; it does not establish that a multi-item same-Kore single-speaker request is supported. Treat that as a future experiment only. This candidate emits one text item, one style annotation and one fixed voice in one request body. No network method or secret argument exists here. A future approved caller can optionally insert one reviewed short pause immediately after punctuation. Keep the canonical source transcript and SHA separate from provider text and request JSON SHA. Any ASR or human check compares the canonical exact spoken words, and holds unexpected spoken tag words or factual errors.

Modes: concept, verified news, quiz question, quiz answer. The question and options remain untouched; no tag inserted. The teaching persona is a lively, direct-to-one-student Indian short-video creator, with a curious opening, a brief reflective beat, clear emphasis/reveal, warm ending, and no forced shouting or invented text. For clinical or recruitment updates preserve factual qualifiers; no sensational urgency. No claim that the provider followed style or that audio is actually natural; actual one-off owner-approved listening and source/ASR checks are still needed.

Offline test: `python -m unittest social_voice.test_expressive_kore -v`. Do not connect to VoiceClient or enable this in actual publication without the existing immutable admission, free-project and single-request reservation. Approved Kore remains unchanged; alternative stock voice or custom design requires a separate explicit audition decision, no voice cloning.

## Hindi short-video research, observed 2 January 2027

These public examples were examined for structure and language, not copied scripts, voice likeness or a claim of guaranteed growth:

| Public reference | Observed evidence | Transferable principle |
| --- | --- | --- |
| [FactTechz](https://www.youtube.com/watch?v=78ml_VxhNjw) | 6.8M visible views; 58s; Hindi auto-transcript about 166 words (~172 wpm). Direct viewer question in first 0–2s, familiar English terms in Hindi syntax, brief transition words, 2–3s subtitle groups; one 6s caption-start gap. | Start with a real question, conversational transition into the fact, visual captions in small groups. Subtitle spacing is not measured speech silence or tempo per sentence. |
| [DAMS Nursing](https://www.youtube.com/watch?v=_DXXLxNPbJE) | 24s Hindi auto-transcript about 56 words (~140 wpm); an English exam term within conversational Hindi instruction and early list/question interaction. No view-count conclusion. | Preserve the exact exam terminology but address an individual learner as a peer. A short list can be natural, without a spoken numbering template. |
| [Kaagaz Lab](https://www.youtube.com/watch?v=2G_znTXK5ac) | 8.3M visible views after 5 days; 64s English auto-dub transcript about 152 words with 11 speaker markers. Hindi caption/title presents a situation and choice. | A concrete scenario and short response beats create a sense of interaction. English dub is not evidence of original Hindi cadence, pitch, or timing. |

Counts and age reflect the observed snapshot, not current guaranteed values. Auto-transcripts are approximate, not human audio analysis. No actual pitch, pauses, vocal delivery or retention measurement was verified from these transcript-only examples. Apply the interaction and phrasing principles, not another creator's script, speaker persona or voice.

### Original authoring examples: a menu, never a mandatory template

Use plain, natural Hindi with familiar English medical/exam terms; author and source-review the actual words first. The following original example fragments illustrate different jobs in the story, not extra words to append to an approved transcript.

- Curious hook: **एक बात बताओ, ऐसा क्यों होता है?** / **इस situation में तुम क्या करोगे?**
- Quiet thought: **ज़रा दोनों बातों का फर्क समझो।** / **पहले ये सोचकर देखो।**
- Aha reveal: **असल फर्क यहीं है!** / **यही वो point है जो answer बदलता है।**
- Warm explanation: **इसे एक simple example से समझते हैं।** / **अब इसी logic को अगले सवाल में लगाओ।**
- Friendly CTA: **काम का लगा तो revision के लिए रख लो।** / **अगले practice सवाल में इसे याद रखना।**

Rotate or omit phrases when the topic calls for it. Don't repeat a forced catchphrase or demand immediate comments. A time-sensitive recruitment reel needs exact dates/eligibility, not fake urgency. A medical lesson needs accurate qualifiers, not sensational simplification. Ask a direct exam-relevant question when appropriate; preserve official English question/options without introducing hints or changing meaning.

**Delivery arc:** a curious opener, quiet thought, bright aha reveal, warm explanation and friendly CTA. About 140–170 words per minute is an observed transcript range, not a hard target; prioritize intelligibility and accurate terms. No spoken stage markers, speaker names, directions, numbering artifacts or unsourced extra claims. The optional short pause is provider-only metadata text, not part of canonical learner captions or words.

The held builder now explicitly asks for friend-to-friend everyday Hindi/Hinglish, natural short breath groups and varied conversational cadence, with a quiet thought and lively aha-like reveal. This is an original directing brief for the same approved Kore. Provider response is untested in this candidate; actual listening remains a separate one-call owner-approved review.
