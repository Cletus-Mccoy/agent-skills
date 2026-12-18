---
name: humanizer
description: "Humanize text: strip AI-isms and add real voice."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
related_skills: []
---

# Humanizer

Rewrite text so it reads like a person wrote it. The work is **subtraction**:
most AI-sounding prose is not wrong, it is padded, hedged, and symmetrical. Cut
that and the voice that remains is the author's.

Attribution: this skill derives from the humanizer skill by Siqi Chen (MIT),
see `LICENSE`.

## Order of operations

Work through these in sequence. Later steps assume the earlier ones are done.

1. Delete filler openers.
2. Kill the AI vocabulary list.
3. Break the rhythm.
4. Cut hedging and throat-clearing.
5. Remove em-dash and rule padding.
6. Fix the summary tail.
7. Read it aloud.

## 1. Delete filler openers

Sentences that announce rather than begin:

- "It's important to note that..."
- "In today's fast-paced world..."
- "This document provides a comprehensive overview of..."
- "Let's dive in."

Start with the claim. If the opener carried no information, the sentence is
gone and nothing is lost.

## 2. Kill the AI vocabulary

These words are the tell. Replace or delete:

| Avoid | Use instead |
|---|---|
| leverage | use |
| utilize | use |
| facilitate | help |
| robust | solid, strong |
| seamless | smooth, works |
| delve | dig, look at |
| myriad | many |
| crucial, vital | important |
| holistic | complete |
| paradigm | model, approach |
| innovative | new |
| streamline | simplify |
| empower | let |
| foster | build |
| navigate (metaphor) | handle |
| tapestry, landscape, realm | the actual noun |

Also cut: "not only... but also", "whether... or", "it's worth noting",
"game-changer", "unlock", "elevate".

## 3. Break the rhythm

AI prose is metronomic: same sentence length, same clause order, every
paragraph three to five sentences. Humans are uneven.

- Mix short sentences with long ones. A four-word sentence after a 30-word one
  lands hard.
- Vary paragraph length. One-line paragraphs are fine.
- Don't parallelize everything. Three bullet points in a row is a pattern; the
  fourth breaks it.
- Start some sentences with "And", "But", "So".

## 4. Cut hedging and throat-clearing

- "arguably", "somewhat", "fairly", "quite", "generally speaking"
- "may potentially", "could possibly"
- "I think that perhaps..."

State the thing. If it is uncertain, say *how* uncertain once, then commit.

## 5. Remove em-dash and rule padding

Em-dashes used as a connective tissue are a strong tell. Prefer a period, a
comma, or a colon. Keep an em-dash only for a genuine mid-thought break.

Same for "Additionally," / "Furthermore," / "Moreover," at paragraph start —
either delete them or let the sentences connect on their own.

## 6. Fix the summary tail

The reflex to end with a paragraph that restates what was just said:

- "In conclusion..."
- "Overall, this demonstrates..."

If the piece already made the point, stop. Ending on the last concrete detail
is usually stronger than ending on a summary.

## 7. Read it aloud

Read the result out loud, or have the reader do it. Anything you stumble on,
or would not say to a colleague, gets rewritten. This step catches what the
lists above cannot.

## What not to do

- **Don't inject slang.** "gonna", "kinda", "damn" are not voice; they are a
  different costume.
- **Don't add typos or filler words** to seem human. That reads as careless.
- **Don't strip precision.** Technical accuracy, numbers, and exact terms stay.
  Humanizing is about tone, not about dumbing down.
- **Don't homogenize.** A legal memo and a changelog entry should not end up
  sounding identical.

## Domain notes

- **Technical docs**: keep the structure, cut the padding. Headings and code
  blocks stay; the prose around them gets shorter.
- **Email**: drop the formal wrapper. "Hi — quick note:" beats "I hope this
  message finds you well."
- **Marketing**: cut superlatives that carry no claim. "Best-in-class" with no
  comparison is noise.
- **Academic**: hedging is sometimes required. Keep the discipline's conventions;
  remove only the padding that the field does not need.

## Done when

- No entry from the vocabulary table survives.
- No sentence opens with a filler phrase.
- Sentence lengths vary.
- No summary tail restating the piece.
- It reads aloud without a stumble.
