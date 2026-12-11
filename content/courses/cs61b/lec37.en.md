# Lecture 37: The Social Implications of Computing (Handout)

> This lecture has no matching textbook chapter; the official materials are the slides and the in-class recording (see the links on this course item). This page is a reading guide written by the HIANA team (a platform supplement), not a translation of an official handout; the authoritative views and positions are the ones in the official recording and slides.

## What happens in this lecture

Lecture 37 is "The Social Implications of Computing": data structures and algorithms do not run in a vacuum. This lecture steps away from concrete data structures to discuss the ethical and societal questions computer scientists meet in their work — algorithmic bias, privacy, the dual use of technology, and the responsibility of engineers. Berkeley schedules it in the final week of the course as a reminder: every tool this course teaches will eventually act on real people.

## The kinds of questions discussed

The topics below are directions that appear again and again in this 61B lecture and related Berkeley courses (exactly what is covered is what the official recording says). For each one, ask yourself three questions: what does the technology amplify? Who benefits, and who bears the risk? What did my choices as the implementer change?

- **Algorithmic bias**: models trained on historical data reproduce and even amplify the injustices in that history. Ranking and scoring systems (hiring screens, credit scoring, risk prediction) look objective, but bias in the training data becomes bias in the system.
- **Privacy**: the hash tables of this course, in real systems, store *people*: locations, behavior, and social relationships, all neatly structured. "Anonymization" is often far more fragile than it looks.
- **Dual use**: the same techniques power both recommendation systems and surveillance; they optimize logistics and weapons alike. It is worth thinking through what your code will be used for before you write it.
- **Automated decisions and accountability**: decisions made by algorithms (a loan, an appeal) should be explainable and contestable; when something goes wrong, responsibility should not vanish behind "that's how the system works".
- **The engineer's place**: most technical decisions have no single right answer, only trade-offs; noticing that you have a choice, and owning the consequences, is what this lecture really wants to teach.

## Platform supplement: how to study this lecture

1. Watch the official recording (the item has both a Bilibili and a YouTube source), and note the year and source of every case the instructor cites — most are publicly reported, so you can follow the trail to the original coverage.
2. Read it alongside textbook chapter 36 (Software Engineering IV: the end), which is about weighing technical trade-offs — the two make a pair.
3. The final exam does not test this lecture, but its discussion questions ("what would you do if you found your project was being used for X") deserve a serious answer.
