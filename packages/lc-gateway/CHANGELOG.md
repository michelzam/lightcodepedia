# Changelog — @karmicsoft/lc-gateway

## 0.4.0 — 2026-12-04

Asked by Toni (PASSERELLE.md question 11): review, correct, validate and
refuse contributions from the form, without GitHub.

- **An `editor` role.** `GET /pending` lists the waiting contributions the
  gateway opened; `GET /fiche` gives an editor the waiting version
  (`pending.canSave`), and `/contrib` saves the editor's correction into it,
  same pull request; `POST /validate { number, head }` refuses with `409 changed`
  a contribution that moved since the editor read it, then commits the validated field
  (`VALIDATED_FIELD`, default `workflow.validated`) on every file and marks the
  pull request `<!-- lc-gateway:validated=<sha> by=<editor> -->`, `<sha>` the last
  commit the gateway wrote, each checked to sit on the previous;
  `POST /refuse` comments the reason and closes it.
- **The gateway still never writes on `main`.** Auto-merge is tried and never
  required (a private repository on a free plan refuses it); the mark names the
  head commit and any later save removes it, so a merge job that requires the
  mark's commit at the head never merges an unreviewed save.
- **Sessions per role:** an editor's lasts `EDITOR_SESSION_HOURS` (12); a role
  change asks for a new sign-in; pre-0.4.0 sessions stay good except for an editor.
- On a save into a waiting contribution, the validated field is judged against
  the contribution's own version: a save after « Valider » that leaves it as it
  is passes (the editor's own fix included).
- `pending` gains `canSave` (additive).

## 0.3.5 — 2026-11-30

Asked by Toni after contribution 14 (Tour Montparnasse, PASSERELLE.md
question 10): a link arrived as "Wikipédia �� Tour Montparnasse". The server
added each packet of the request to a string, decoding it alone, so a
multi-byte character cut between two packets became two U+FFFD.

- **The body is read as bytes and decoded once** (`readBody`, exported, used
  by `server.js`). The 2 MB limit now counts bytes, not characters.

## 0.3.4 — 2026-11-10

Asked by Toni after the full run of 2026-11-08 (PASSERELLE.md, question 9):
a person created in a bundle (pull request 1), sent again as a new fiche
while that request was still open, opened pull request 2 creating the same
file. A creation checked `main` only, an edit also checked the waiting
pull requests.

- **A new record is created once.** `/contrib/new`, and a new record inside a
  bundle, answer `409 open pull request` when a waiting pull request already
  creates that file — `message: this record is new and still waiting: #n`,
  `path`, `pending: { number, url, mine }` (and `file` in a bundle). Nothing
  is written. With `mine: true` the form saves into it through `/contrib`.

## 0.3.3 — 2026-10-18

Asked by Toni, with 0.3.2 in service: a bundle's pull request took the type
of the first file written — new records go first, so the address — while
the main fiche is the event: "Address: Événement : … (+2)".

- **A bundle's title wears its main file**, the last written (the one the
  new records serve): its type, and its title when none is sent.
  `type` in the request still wins.

## 0.3.2 — 2026-10-18

Asked by Toni, first live test of 0.3.1: a new event fiche (contribution 6),
`GET /fiche` gave his branch's version with `pending: { mine: true }`, but
`POST /contrib` with that `baseSha` answered `404 no such record on main` —
the fiche exists only on his branch until it is merged.

- **My waiting contribution is looked for first.** `POST /contrib` finds the
  volunteer's own open pull request before reading `main`; a record created
  through the gateway and still waiting takes the next save on its branch,
  same pull request (`200 { updated: true, pr }`).
- Protected fields are judged against the published record, or — for a
  record not published yet — against the branch's version, whose `id` and
  `slug` the gateway wrote: they stay protected.
- Someone else's new record still waiting answers `409 open pull request`
  with `pending` (not `404`), for a single save and inside a bundle.

## 0.3.1 — 2026-10-12

Asked by Toni with 0.3.0: "the new address and the event that points to it,
in the same branch and the same pull request".

- **Several files, one contribution.** `POST /contrib` with `files: [...]` —
  edits (`{ path, baseSha, record }`) and new records (`{ kind, title,
  record }`) together, at most 10. Every file passes the usual checks
  (folders, baseSha, protected fields, a waiting contribution, an existing
  slug) before anything is written; one refusal names the file
  (`file: <index>`) and nothing is written. New records are written first;
  one commit per file, one pull request listing them all. The answer gives
  each file's `{ path, slug, created }`, in the order sent.
- Each file of a bundle then finds its waiting contribution: `GET /fiche`
  on any of them reads the volunteer's version, and a single save joins the
  bundle (0.3.0's behaviour, per file).

## 0.3.0 — 2026-10-12

Asked by Toni (Blue Lion, for Mémoire des lieux) after the first tests on the
real site; his answers: own waiting contribution → join it; someone else's →
409 as before; "mine" by a fingerprint, not a name. Forms written for 0.2 keep
working: the API only gains a field.

- **Coming back to my waiting contribution.** `GET /fiche` returns the
  volunteer's own version from its branch, with `pending: { number, url,
  mine: true }`; `POST /contrib` with that `sha` adds a commit to the same
  branch and answers `200 { updated: true, pr }`. One pull request, up to
  date, for the reviewer. Protected fields are still judged against the
  published record.
- **Someone else's waiting contribution** still answers `409`, and `GET
  /fiche` says so (`pending.mine: false`) so the form can tell the volunteer.
- **Whose is it:** a mark in the pull request's description, a fingerprint
  of the address keyed by `SESSION_SECRET`. The address is never written.
  Pull requests opened before 0.3.0 carry no mark: nobody's, as before.
- **Fixed:** a waiting contribution is matched by its fiche's exact branch
  name — `louise-michel` no longer matches `louise-michel-bis`.

## 0.2.1 — 2026-10-11

Three fixes reported by Toni (Blue Lion, for Mémoire des lieux) after the
pilot replay. Backward compatible: a deployment that works keeps working.

- **The App key survives `docker run --env-file`.** One pair of surrounding
  quotes is dropped and a written `\n` becomes a line break; a key with real
  line breaks passes unchanged. New: `GITHUB_APP_PRIVATE_KEY_FILE`, the path
  of a mounted `.pem`. Setting both refuses to start; so does a key that does
  not read as a private key — the message names the variable, never the key.
- **`MAIL_TEXT` keeps its paragraphs** from an env file (quotes dropped, `\n`
  read). `MAIL_SUBJECT` and `VERIFY_TITLE` / `VERIFY_TEXT` / `VERIFY_BUTTON`
  lose surrounding quotes.
- **DEPLOY.md is right about restarts.** A restart keeps everyone signed in
  (sessions are signed cookies); only sign-in links not yet used are lost.
  One Scaleway instance, for the real reasons: a link is known only to the
  instance that mailed it, and rate limits are counted per instance.

## 0.2.0 — 2026-09-27

Antonio's review: `GET /fiche`, `baseSha` required, protected fields, a
button page for the mailed link, hourly and daily limits, memory sweep,
constant-time signatures.

## 0.1.0 — 2026-09

First delivery: e-mail sign-in, one contribution = one branch and one pull
request, written through lc-patch.
