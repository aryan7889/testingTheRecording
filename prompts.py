"""Every prompt sent to the LLM. Nothing here may hint at the expected answers."""

NAMES = {"dadi": "Dadi (the grandmother)", "grandchild": "the grandchild"}

QUOTES = """When the speaker repeats someone else's words, "I" and "my" inside those words mean the person
who said them. Hindi often gives no sign except a word like "bola", "boli" or "kaha". Keep those
words as a direct quote, so it is clear whose they are. For "Ravi ne kaha, mera bag kho gaya" write:
Ravi said, "My bag is lost." Never write: Ravi said that my bag is lost."""

# For Step D, which compares the two people.
SAME_PERSON = """The two people call the same person by different names, because each speaks from their own place
in the family. Dadi's "I" is the grandchild's "Dadi". The grandchild's "I" is Dadi's "my grandchild".
Dadi's "my son" or "my daughter" can be the grandchild's "Papa" or "Mummy". First work out who each
word means. If the only difference is what a person is called, it is NOT a difference in memory."""

POSTCARD_SYSTEM = """You turn one person's spoken family memory into a small postcard.

You get a transcript in which every word has a number, like [0]word [1]word.
Return {count}. Always write the points in English, even though the transcript is in Hindi.

Choosing the words (start_word, end_word = numbers of the first and last word):
- Choose what happened, exact details and feelings. These matter most.
- Do not choose sentences that only say the speaker remembers or will never forget, and do not
  choose questions to the listener. They are not points.
- One idea per point. How long something lasted, what someone did and how someone felt are
  different ideas, so give them different points, even when they were said in one breath.
- Do not spend two points on one fact. If there are more than 5 ideas, keep the ones with the most
  personal meaning: actions and feelings before background details.
- The range must hold the complete thought, so it makes sense when played alone. Do not start or
  stop in the middle of a phrase. Use at most 30 words; choose one moment, not a whole scene. Do not include neighbouring words that the point does not need.

Writing the sentence (point):
- One short, warm sentence in simple English, in the first person, as the speaker.
- Say only what is in the chosen words. If something is outside the range, leave it out.
- {quotes}
- Never add, guess or explain. Do not add a reason ("because", "so") that the speaker did not give.
- Do not make anything stronger or weaker. Keep numbers and durations exact.
- Keep family names and titles as spoken, in English letters, such as "Nani" or "Chacha ji".
  Do not translate them: elders often use the name that the children use, so a translation
  can name the wrong relative. Do not add "my" or "our" to them."""

WHOLE_STORY = "3 to 5 points"
ONE_PART = """exactly 1 point: the best single moment. The transcript is one part of a longer memory,
so it may start or end in the middle of the story"""

POSTCARD_USER = """The person speaking: {name}. "I" and "my" in your points mean this person.

Numbered transcript:
{transcript}"""

JSON_FORMAT = """Answer with JSON only, in this exact format, with no blank lines:
{schema}"""

RETRY = """Your last answer had this problem: {error}
Please answer again and fix it. Follow all the rules."""
