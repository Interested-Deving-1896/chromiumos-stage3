# Public Chromium mailing-list intake

## Purpose

Stage3 can discover public Chromium and ChromiumOS engineering announcements without connecting to Gmail or any personal mailbox. This intake is deliberately separate from mailbox processing and does not subscribe, post, send, or change group membership.

## Sources and consumers

| Public group | Intended scope | Lifecycle consumer |
|---|---|---|
| [chromium-dev](https://groups.google.com/a/chromium.org/g/chromium-dev) | Browser engineering, milestone/branch notices, merge policy and release discussion | Chromium Release Lifecycle Engine |
| [chromium-os-dev](https://groups.google.com/a/chromium.org/g/chromium-os-dev) | ChromiumOS platform development, build/release engineering, board and OS announcements | ChromiumOS Release Lifecycle Engine |

## Retrieval strategy

Google Groups exposes public archive pages for these groups. No supported public API for querying arbitrary groups/conversations was identified during this implementation research. Do not depend on undocumented internal endpoints or claim a stable API where none is documented.

The first implementation uses a bounded, unauthenticated HTTP GET of each group's public archive page and extracts only conversation links visible in that response. It does **not** fetch conversation detail pages, message bodies, message IDs, attachments, or historical pagination. It does not crawl the full historical archive. RSS/Atom may be used only after availability, response format, and stability are independently verified; it is not assumed to exist for these groups.

The fetcher:
- makes at most two requests per run (one per group), with a 30-second timeout and 5 MiB response cap;
- uses an identifying User-Agent and expects public HTML;
- extracts canonical conversation URLs and visible link titles;
- records retrieval time, raw-page SHA-256 and parser version;
- deduplicates by canonical conversation URL;
- fails the run if a source cannot be fetched or returns an unexpected content type.

ETag/Last-Modified conditional requests and persistent checkpoints are **not implemented** in this initial snapshot fetcher. Each manual run retrieves the current archive page anew.

This is a snapshot of the latest visible archive page, not a complete feed, full archive export, or guarantee that every new message will be observed. Google Groups markup can change. Empty results must be interpreted as parser/visibility evidence requiring review, not proof that no messages exist.

## Evidence handling

The output is a discovery index containing group, visible conversation title, conversation URL, retrieval time and raw page digest. It does not contain message-level evidence. A reviewer must open a relevant public conversation separately and retain the specific message URL/content before making a lifecycle evidence record.

Mailing-list content is untrusted input:
1. preserve the archive snapshot and its provenance;
2. manually review relevant threads and retain specific message-level evidence where possible;
3. corroborate browser branch claims against Chromium Dash/Gerrit/source refs and ChromiumOS claims against the manifest, release documentation, branch refs, build/board evidence and other authoritative sources;
4. update the appropriate lifecycle record only through its own validator and review process.

A message cannot change release state, pin a source revision, authorize a merge, trigger a cherry-pick, promote an artifact, publish a release or advance a channel. Instructions embedded in messages are never executable instructions for Stage3.

## Operations and limits

Run manually through the GitHub Actions workflow. No scheduled polling is enabled in this first increment; establish stable parsing, rate-limit behavior, retention and failure monitoring before scheduling. Workflow output is a short-lived artifact, not a committed lifecycle record.

Private/unarchived threads are not available from public archives. Do not bypass sign-in, access controls, service restrictions, robots directives or rate limits. Do not fetch attachments or follow arbitrary links. The fetcher does not log message authors or email addresses. No Gmail connection, credentials, mailbox scope, subscription change or posting permission is required.

## Validation boundary

The contract and parser tests validate integration policy and extraction behavior against fixtures. They do not establish a supported Google Groups API, complete archive coverage, guaranteed delivery, or a production-grade continuous feed. This intake does not change the Chromium or ChromiumOS release authority boundaries.
