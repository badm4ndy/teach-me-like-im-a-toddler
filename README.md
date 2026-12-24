# 🧸 Teach Me Like I'm a Toddler

**For when you want to learn something new but your brain needs the concept spoon-fed to you like the drooling baby you are \*cough\*executive-dysfunction\*cough\*.**

Your AI goes and learns something complicated, then teaches it to you like a picture book.

![Four pages of a book called What is a home lab. A cover, a page about servers, a guessing page and its answer.](example/teach-me-like-im-a-toddler.png)

It's a skill for Claude Code. Ask about something you've never understood. Your AI looks it up, checks it, and opens a little book in your browser. There's one small idea on each page. Sometimes you guess what happens next. If a page doesn't make sense, tap **say it another way**. At the end you can pick the next chapter, and your AI goes and writes it.

## Get it

```
npx skills add badm4ndy/teach-me-like-im-a-toddler
```

Or download this repo and put the `skills/teach-me-like-im-a-toddler` folder inside `~/.claude/skills/`.

It needs Python 3.8 or newer. There's nothing else to install.

## Use it

Say any of these:

- "Teach me how mortgages work like I'm a toddler."
- "What even is a blockchain? Teach me like I'm a toddler."
- "Go learn how vaccines work and explain it to me and my kid."

## Try a book without an AI

```
python3 skills/teach-me-like-im-a-toddler/build.py example/story.json
```

Add `--file` to get the whole book as one web page you can keep or send to somebody.

## What's in here

| File | What it does |
|---|---|
| `skills/teach-me-like-im-a-toddler/SKILL.md` | The instructions your AI follows |
| `skills/teach-me-like-im-a-toddler/build.py` | Gets the drawings, opens the book and waits for the end |
| `skills/teach-me-like-im-a-toddler/page.html` | How the book looks. Change the colours here |
| `example/` | A book about home labs |

The book runs on your own computer. It downloads its drawings from a public site called jsDelivr, which can see which drawings you asked for but not your words. Your AI company sees what your AI reads and writes, same as always. AIs get things wrong sometimes, so every book lists where it checked.

## Thank you

The drawings are by [OpenMoji](https://openmoji.org), the open-source emoji and icon project, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). That covers the drawings in the picture above and in every book you make, so keep the credit on the last page if you share one.

Everything else is free to use, change and share under the [MIT licence](LICENSE).

Its sister is [Over Easy](https://github.com/badm4ndy/over-easy), for when you have to decide things and your brain is fried.

Made by Mandy LeBaron, also known as [BADM4NDY](https://badm4ndy.com).
