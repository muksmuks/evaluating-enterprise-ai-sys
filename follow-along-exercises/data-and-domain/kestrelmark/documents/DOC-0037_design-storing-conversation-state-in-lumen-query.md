---
id: DOC-0037
title: "Design: Storing conversation state in Lumen Query"
date: 2026-04-20
type: "design_doc"
product: "Lumen Query"
author: "Vikram Bose"
status: "approved"
---
# Design: Storing conversation state in Lumen Query

**Author:** Vikram Bose
**Date:** 2026-04-20
**Status:** Approved
**Approved by:** Oliver Costa

## 1. Context

Lumen Query lets business users ask questions of their data warehouse in plain language. Each answer comes back with the SQL it ran, so the user can check what was asked. Most sessions are not one-off questions. A typical user asks a question, narrows it, changes a date range, adds a segment, then asks something that depends on all of those earlier steps. "Now split that by region" only means something if the system remembers which dataset, which filters and which metric the previous answer used.

At present the conversation state is held in the browser and sent with each request. This works for short exchanges but has two problems. The payload grows with every turn, and the state can be altered by the client without the server noticing. Neither is acceptable as usage grows, and the second matters for audit: the SQL shown to a user should be the SQL that was actually run against the data.

This document compares two ways of storing conversation state and recommends one.

## 2. Goals

- Follow-up questions resolve correctly across a session of any realistic length.
- The server is the authority on what filters and dataset a conversation uses.
- Request sizes stay small and predictable.
- The design works across our regions (Bengaluru, Pune, London, Austin and Singapore) without a single point of failure for active sessions.
- Expiry and cleanup are simple to reason about and to operate.

## 3. Options

### Option A: Server-side sessions

Each conversation gets an opaque session identifier. The state (dataset reference, accumulated filter history, last metric, last generated SQL) is stored in a session table keyed by that identifier. The client sends only the identifier with each request. The server loads the state, applies the new question, and writes the updated state back.

Costs: an extra read and write per turn; a session store that must be replicated and monitored; a cleanup job for expired sessions; some care needed to handle concurrent requests in the same session.

### Option B: Signed client-side tokens

The full conversation state is serialised, signed with a server key, and returned to the client as a token. Each request carries the token; the server verifies the signature and uses the state inside it. Nothing is stored server-side.

Costs: the token grows with the filter history, and the filter history grows with the conversation. Tokens are sent on every request and may be logged by proxies and browsers. Signing prevents tampering but does not prevent replay of an old token after the user has moved on. Revoking or invalidating a conversation means rotating keys or adding a server-side deny list, which reintroduces server state.

## 4. Trade-offs

| Concern | Server-side sessions | Signed client-side tokens |
|---|---|---|
| Request size | Small and constant | Grows with each turn |
| Tamper resistance | Server holds the truth | Signed, but the client holds the state |
| Replay after change | Session state is current | Old tokens remain valid until expiry |
| Operational load | Session store and cleanup job | Key management only |
| Long conversations | No practical limit | Bounded by header and token size limits |
| Audit of executed SQL | Straightforward | Requires trusting what the client returned |

Option B is simpler to run on day one. It is weaker on every dimension that matters once conversations get long, and our telemetry shows that a meaningful share of sessions already run to more than ten turns.

## 5. Recommendation

We should use server-side sessions rather than signed client-side tokens. The deciding factor is that follow-up questions need the full filter history, which is too large for a token. A token that carries twenty turns of filters would be large enough to hit header limits and would be resent in full on every request. Keeping the history on the server lets the request stay small and lets us change how state is stored without changing the client contract.

To keep the cost of Option A under control we will:

- store only the filter history and the last generated SQL, not the full result sets;
- expire sessions after a fixed period of inactivity, with the expiry value set in configuration;
- serialise writes per session so that two quick questions in the same conversation cannot overwrite each other's state.

## 6. Open questions

- Whether a session should survive a dataset change made by the user in another tab. Current proposal: start a new session.
- Whether session identifiers should be scoped to a user or to a workspace. This needs input from the Driftwood Catalogue access model before we decide.

## 7. Status

This design is **Approved**. Oliver Costa approved it on the basis of the trade-offs above. Implementation planning can begin once the session store has been agreed with the platform team.
