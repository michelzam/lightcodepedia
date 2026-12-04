# @karmicsoft/lc-gateway

**E-mail sign-in and pull-request writer for git-backed content.** A LightCode
brick, shipped as a container image. One volunteer, one edit, one branch, one
pull request — without a GitHub account.

The host keeps its own form (built on `lc-record`). The gateway does what the
host's static site cannot: hold the secrets, sign people in by e-mail, and
write to GitHub under a single service identity with the volunteer credited
by name.

## What it does

| Route | Verb | Does |
|---|---|---|
| `/health` | GET | `{ ok, version }` |
| `/auth/request` | POST `{ email }` | mails a magic link through Brevo — same answer whether the address is known or not; rate-limited |
| `/auth/verify?t=` | GET | the mailed link opens a page with one button; it reads nothing and consumes nothing, so a mail scanner that follows it does no harm |
| `/auth/verify` | POST `t` (the button) | the one use of the link, 15 minutes; sets the session cookie (7 days) and redirects to the app |
| `/me` | GET | `{ name, role }` of the signed-in volunteer |
| `/fiche?path=` | GET | `{ path, sha, text, record, pending? }` of a record, for a form whose repository is private; content folders only. When a contribution on it is waiting: `pending: { number, url, mine }` — `mine: true` and the record is the volunteer's own waiting version, from its branch (0.3.0) |
| `/contrib` | POST `{ path, baseSha, record, title?, type?, message? }` | one branch `contrib/<slug>-<yyyymmdd-hhmm>` + one pull request to `main`, the file written through **lc-patch**. `baseSha` is required. On the volunteer's own waiting contribution: one more commit on its branch, `200 { updated: true, pr }` (0.3.0) — also for a record they created that is not on `main` yet, protected fields judged against their branch's version (0.3.2); someone else's new record still waiting answers `409 open pull request` |
| `/contrib` | POST `{ files: [ { path, baseSha, record } \| { kind, title, record }, … ], title?, message? }` | several files in one branch and one pull request (0.3.1) — edits and new records together, at most 10; each is checked as above before anything is written, new records first; `201 { pr, files: [{ path, slug, created }] }` in the order sent. A refusal names the file (`file: <index>`) |
| `/contrib/new` | POST `{ kind, title, record }` | a new record under the folder named by `kind`; `id`/`slug` derived from the title, never editable. A record a waiting pull request already creates answers `409 open pull request` with `pending` — `mine: true` when it is the volunteer's own: save into it with `/contrib` (0.3.4) |
| `/pending` | GET, **editor** | the waiting contributions the gateway opened: `{ pending: [{ number, url, title, branch, head, files, validated }] }`; `validated` is true only while the mark names the head (0.4.0) |
| `/validate` | POST `{ number, head }`, **editor** | `head` is the commit the editor read (from `/pending`): if the contribution moved since, `409 changed` and nothing is written. Commits `validated: true` (the field `VALIDATED_FIELD`) on every file of the contribution, on its branch; marks the pull request `<!-- lc-gateway:validated=<sha> by=<editor> -->` with the last commit the gateway wrote (each one checked to sit on the previous); tries GitHub's auto-merge and does not fail when the repository refuses it. `200 { pr, sha, autoMerge }` (0.4.0) |
| `/refuse` | POST `{ number, reason }`, **editor** | comments the reason on the pull request and closes it; `reason` is required. Contributors have no GitHub access: the form or a mail relays it (0.4.0) |

Refusals the host must expect, each with `keep: true` so the form keeps the
edit in the browser:

- `400 baseSha required` — the form must send the sha the record was opened
  with (`GET /fiche` gives it);
- `401` not signed in, session expired, or address removed from the allowlist;
- `403` path outside the content folders;
- `403 protected fields` — the record changes a field the form may never
  touch (`id`, `slug`, `workflow.published`, `validated`, `withdrawnReason`,
  `periods`, `districts`, configurable); the answer names them. Refused for
  every role, so a trusted author's auto-merge cannot carry one either;
- `409 stale` — the record moved on `main` since it was opened: reload it;
- `409 open pull request` — someone else's contribution on this fiche is
  already waiting; the answer names it (`pending.mine: false`). Your own
  waiting contribution is never refused: the save joins it.
  A **new** record that a waiting pull request already creates answers the
  same 409, mine or not, alone or in a bundle (0.3.4): never two pull
  requests that create one file.

**The editor (0.4.0).** An `editor` in the allowlist reads and saves into any
waiting contribution (`/fiche` answers `pending.canSave`), lists them, validates
or refuses them; a plain save never changes the validated field (it stays
protected, judged against the contribution's own version so a later save that
leaves it as it is passes). The gateway still never writes on `main`: the
validation mark names the commit the editor validated, any later save removes it, and whatever merges (GitHub's
auto-merge, or the repository's own merge job) must find the mark's commit at
the head. An editor's session lasts `EDITOR_SESSION_HOURS` (12); a role change
asks for a new sign-in.

Roles: `contributor` → the pull request waits for review. `trusted` → the
gateway enables GitHub **auto-merge**; GitHub merges it only once the
required check (`fiche-check`, enforced by branch protection on `main`) is
green. A private repository on a free plan has neither auto-merge nor branch
protection: the attempt is logged, never fatal, and a merge job of the
repository's own takes over (see the editor's mark above). The gateway itself never merges and never commits to `main`.

Identity: commits are authored by the GitHub App. The message ends with
`Co-authored-by: <Name> <the service address you configure>` — the
volunteer's personal address is never written to git, GitHub, or a log.

## Run

```sh
cd packages && docker build -f lc-gateway/Dockerfile -t lc-gateway .
docker run --env-file gateway.env -p 8080:8080 lc-gateway
```

Every knob is an environment variable; see **DEPLOY.md** for the list, the
GitHub App, Brevo, the OVH and Scaleway recipes, and the live test mode.

## Prove

`npm test` runs the sign-in and write scenarios agreed with a partner — link
once and 15 minutes, a scanner that opens it consumes nothing, no
enumeration, limits per minute, per hour and a daily mail quota, nothing
outliving its window in memory, session expiry, revocation, the fiche read,
one branch and one pull request, name never address, folders only, roles,
open-pull-request, stale, missing-sha and protected-field refusals, creation
— against an in-memory GitHub,
a mailbox and a clock of its own: no network, no secret. The service is a pure
function of an abstract request (`createGateway().request`), which is why it
can be tested that way and why `server.js` is fifteen lines.

The host's side — the form on `lc-record` and the pull-request check the
branch protection requires — is the host's to build.

MIT © 2026 KarmicSoft — [lightcodepedia.org](https://lightcodepedia.org)
