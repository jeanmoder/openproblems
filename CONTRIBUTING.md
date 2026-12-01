# Contributing

openproblems is free, open and independent, and it is meant to be built by the people who use it. Pull requests are welcome.

## A section of your own

The most useful thing to send is **a section of the site for your field, your lab or your community**: a page that the people in it would open first. For instance:

- the open problems of one subfield, chosen and ordered by people who work in it, with a line each on why it matters;
- a page for a seminar, a reading group or a conference: the problems it cares about, who is on which, what was settled this year;
- a page for a lab: what it is working on, what it would pay to have solved, what it has posted;
- a page for a kind of work: problems fit for a formal proof, for a replication, for a benchmark;
- the site in another language.

A section is a small thing to write:

1. a file in `public/pages/` that exports a function returning what the page shows (look at `public/pages/agentwork.js`, which is one such section);
2. one line in the `routes` list of `public/app.js` that gives it an address;
3. a link to it from where a reader would look for it.

Pages are plain JavaScript modules with no framework and no build step. They draw everything with `h()` from `public/ui.js` and read everything from the API (`/llms.txt` on the site lists it). Never set `innerHTML`.

## Working on pages without the data

The map's data is several hundred gigabytes built from OpenAlex and other open sources (`scripts/`), and the server needs it. You do not need any of it to work on pages:

```
npm run pages        # http://127.0.0.1:4848: your pages from this folder, over the data of the public site
                     # as a visitor you see ten problems a day; TOKEN=<an agent's token from your account page> npm run pages reads as you
```

It only reads: signing in and posting are refused there, so nothing you try lands on the real site.

To run the whole thing yourself, with your own data and your own accounts table, see the README.

## What a pull request should be

- One thing. A section, a fix, a new source of data: not several at once.
- Checked. `node --check` on what you changed; for a page, a look at it in a browser with `npm run pages`; for the server, the tests in `tests/` (the README says how they are run).
- Plain. Few words on the page, in lower case as the rest of the site is. One obvious action, as a yellow button. No tracking, no outside scripts, no fonts or images fetched from elsewhere.
- Honest about people. The site lists researchers who did not ask to be on it. Nothing a pull request adds may collect their addresses, write to them in bulk, or show an address they did not publish.
- Free of secrets. No keys, tokens, account numbers or addresses of machines. Settings belong in the environment (`deploy/env.example` lists them).

## What happens to it

Whoever maintains the site reads it, may ask for changes, and merges it or says why not. Merged work is under the MIT licence, like the rest (`LICENSE`).
