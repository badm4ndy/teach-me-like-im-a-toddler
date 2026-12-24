---
name: teach-me-like-im-a-toddler
description: Researches something complicated, then teaches it as a picture book for a tiny child, with one small idea on each page, drawings, and boxes to tap for guessing what happens next. Use when the user says "teach me like I'm a toddler", "teach me this like I'm a first grader", "explain it like I'm five", "what even is", or "go learn this and explain it to me", or wants to understand something complicated without reading an article.
---

# Teach Me Like I'm a Toddler

The user wants to understand something, and long explanations make their eyes slide off the page. Learn it properly first. Then tell it as a picture book for a small child: one little idea, turn the page.

## Steps

1. **Find out what they already know** from the conversation. Ask only if you truly can't tell what they want explained.
2. **Research it.** Read real sources: the official page, the manual, the code, somebody who does it for a living. Check every fact you plan to use. If you can't check something, leave it out.
3. **Find the spine.** Write the one sentence they should be able to say afterwards. Then list the smallest ideas that lead to it, in order, each one standing on the one before. Cut everything else.
4. **Write `story.json`** in a temporary folder.
5. **Open the book:** run `python3 <this skill's folder>/build.py <path to story.json>` **in the background**. It opens in their browser. The command finishes when they reach the end, and prints what they guessed, which pages they needed said another way, and which chapter they want next. If it prints a problem instead, fix that and run it again.
   - Can't open a browser on their computer, can't run things in the background, or they want a copy to keep or share? Add `--file`. That makes `story.html`, and one file is the whole book.
6. **In chat, say one line:** the book is open. Don't explain the thing in chat too.
7. **When they finish:** if they asked for another chapter, research and write that one. Begin where this one ended, and lean on what they missed or needed said another way. If they'd had enough, stop. Never grade them.

## How to write it

- **One idea on a page, in one or two short sentences.** The builder refuses anything over 130 letters. Aim for half that.
- Start with something they've already done or touched, like watching a movie on their phone. Get to the new thing from there.
- Words a six-year-old knows. When a real word matters, say what it is first and name it second: "That kind of computer is called a server."
- **Simple, never wrong.** Leave details out, but don't say anything an expert would have to correct. "Lots of ads," not "all ads."
- One comparison for the whole book. If the server is a waiter, it stays a waiter.
- Light and a bit silly. The silliness goes in the pictures and the wrong guesses, never in the facts.
- Around 12 pages, 16 at most. If there's more, that's what the next chapter is for.

**Guesses.** Two to four in a book, on things they can work out from the pages before. Two or three boxes, and exactly one is `right`. Make one wrong guess the thing most people believe, and another one silly. Every box needs a `then`, which says what's true. The page already says "You got it!" or "Good guess!", so don't repeat that.

**Say it another way.** Give the hardest pages an `again`: the same idea from a different angle, not the same words shuffled.

**Drawings.** Every page needs one to five, written as emoji. The book swaps them for OpenMoji drawings standing on a little hill. Build a scene, not a row of icons: one `big` thing the page is about, a couple of `small` things beside it, and `"up": true` for whatever belongs in the sky. Use the same drawing for the same thing on every page. `"night": true` turns the lights off.

## The file

```json
{
  "title": "What is a home lab?",
  "cover": ["🌳", {"pic": "🏠", "size": "big"}],
  "pages": [
    {
      "say": "That kind of computer is called a server. It serves you things.",
      "again": "A server is like a waiter. You ask for a movie, and it brings you the movie.",
      "draw": [{"pic": "🖥️", "size": "big"}, {"pic": "🍽️", "size": "small"}]
    },
    {
      "say": "People say their photos are in the cloud. Where are they really?",
      "draw": ["📷", {"pic": "☁️", "up": true}],
      "guess": [
        {"text": "Up in the sky", "pic": "🌤️", "then": "The sky is busy with rain. The cloud is really big buildings full of servers."},
        {"text": "In a building full of servers", "pic": "🏢", "right": true, "then": "The cloud is just buildings full of servers. They belong to big companies."}
      ]
    }
  ],
  "remember": "A home lab is your own computer, at home, doing jobs that big companies usually do for you.",
  "more": [{"text": "How to start one", "pic": "💻"}],
  "sources": [{"title": "Red Hat", "url": "https://www.redhat.com/en/blog/building-home-lab"}]
}
```

Everything here is required except `again`, `guess`, `night`, `size`, `up`, the `pic` on a box and the `url` on a source. `more` is one to three chapters you could write next. `sources` is where you really checked, and it's shown on the last page. The whole example is in `example/story.json` in the repo.
