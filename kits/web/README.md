# Web

Lets agents search the web and read pages. They also read PDFs and what is said in YouTube videos. It needs no key.

<img src="window.webp" width="760" alt="The agent searches the web, reads a page of sqlite.org and answers with a link to it.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

Then ask something that needs the web, such as `What changed in the latest release of SQLite?` or `Sum up this talk: https://www.youtube.com/watch?v=...`. You see each search and each page that the agent reads, and it can tell you where it found something.

## What leaves your machine

Your machine loads most pages itself. Two services do the rest, both without an account:

| What is sent | To whom |
| --- | --- |
| the words of a search | Parallel, and Exa if Parallel finds nothing |
| the address of a public page that your machine can't read, such as a PDF, a video or a page that needs a browser | the same two, which send back the text |

An address in your own network, or one with a key in it, is never sent. To load pages only from your own machine, open `/config` and turn off `Read blocked pages`.

## Limits

- It reads pages but can't click or sign in. The kit [browser](https://github.com/uael/furb-browser) does that.
- A page can have 10 MB at most.
