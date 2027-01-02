---
id: m1-xss
lang: en
title: "Cross-site scripting (XSS) and output encoding"
minutes: 150
outcomes:
  - "Explain XSS as injection in the browser context, and name the three types."
  - "Fix XSS with context-aware output encoding and use framework auto-escaping correctly."
  - "Add a Content Security Policy as defence in depth."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop the page running attacker code

Cross-site scripting puts attacker JavaScript into your page, running in your users' browsers — stealing sessions, acting as the user, defacing the page. It is injection again, this time in the browser. Learn the correct fix — context-aware output encoding — use your framework's auto-escaping properly, and add a Content Security Policy as a second layer. Then fix XSS across a practice app.

## Before you begin

You work in the app's templates and any place it builds HTML from data. Examples use Python's `html` module and a template engine; the principle is universal.

```console
$ python3 -c "import html; print(html.escape('<script>alert(document.cookie)</script>'))"
&lt;script&gt;alert(document.cookie)&lt;/script&gt;     # now inert text, not a tag
```

The one idea to hold: **XSS is untrusted data becoming executable code in the browser — the fix is to encode data for the exact context where it is inserted, so it is rendered as text, not parsed as markup or script.** It is the same data-versus-code bug as SQL injection, relocated to the page. The decisive fact is *context*: the correct encoding for HTML body (`<` → `&lt;`) differs from HTML attribute, from JavaScript, and from URL contexts, and using the wrong one leaves a hole. Modern frameworks auto-escape HTML body for you, which is why using them correctly matters — and why the danger spots are the places you bypass them (raw HTML, `innerHTML`, inline event handlers). A Content Security Policy adds a second wall.

## Concept

**XSS** happens when an app includes untrusted data in a page without proper **output encoding**, so data containing markup or script executes in the victim's browser. It is injection in the browser context.

### The three types

| Type | Where the payload lives | Example |
|---|---|---|
| Stored | saved in the app, served to others | a `<script>` in a profile name, run on everyone who views it |
| Reflected | echoed back from the request | a search term reflected into the results page unencoded |
| DOM-based | client-side JS writes untrusted data into the DOM | `el.innerHTML = location.hash` |

### The fix: context-aware output encoding

Encode untrusted data for the exact place it is inserted:

| Context | Encode so that… | Example |
|---|---|---|
| HTML body | `< > &` become entities | `&lt;script&gt;` (inert text) |
| HTML attribute | quotes/entities encoded | `&quot;` so input cannot break out of the attribute |
| JavaScript | JS-string-escaped (or, better, pass as data, not into a script) | avoid building JS from input at all |
| URL | URL-encoded | `%3C` for `<` in a query value |

```python
import html
html.escape(user_name)                       # HTML body
html.escape(user_value, quote=True)          # HTML attribute (encode quotes too)
```

Run on `<script>alert(document.cookie)</script>`, the encoded output is `&lt;script&gt;…` — the browser shows the text and runs nothing.

### Use the framework correctly

Modern template engines **auto-escape** HTML body by default — which is why most XSS today is in the *bypasses*: marking content "safe"/`| safe`, building HTML strings by hand, setting `innerHTML`, or adding inline `onclick=` handlers from data. Treat every "render this as raw HTML" as a red flag that needs justification and, if genuinely needed, sanitisation with a vetted library (e.g. DOMPurify).

### CSP: defence in depth

A **Content Security Policy** response header restricts what the browser will execute — e.g. only scripts from your own origin, no inline scripts:

```text
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'
```

CSP does not replace encoding (a missed encode is still a bug) but it can turn a successful injection into a blocked one — a valuable second wall.

## Watch it done

Hawa sets her profile name in the practice app to `<script>alert(document.cookie)</script>`. On every page that shows her name, the alert fires — stored XSS, and in a real attack that script would exfiltrate session cookies or act as the viewer. She finds the template used a `| safe` filter "to allow formatting." She removes it so the engine auto-escapes, and the name now renders as visible text. She audits for other bypasses (`innerHTML`, a hand-built HTML string) and fixes them, then adds a CSP that forbids inline scripts. "Same bug as SQLi — data became code — just in the browser. Encode for the context, stop fighting your framework's escaping, and let CSP catch what you miss."

## Lab

1. **Find** XSS in the practice app: stored (saved data shown unencoded), reflected (request echoed), and DOM-based (`innerHTML`/`document.write` from input).
2. **Fix** with context-aware encoding: remove unjustified "safe"/raw-HTML bypasses, let the framework auto-escape, and for any genuine raw-HTML need, sanitise with a vetted library.
3. **Add a CSP** that disallows inline scripts and restricts sources.
4. **Verify** (the stored payload now renders as text; the reflected one is encoded; CSP blocks inline) and commit with the before/after.

**Try it yourself:** take one value that is shown in two different contexts — say a username displayed in the page body *and* placed inside an HTML attribute (`title="..."`) — and confirm that HTML-body escaping alone is *not* enough for the attribute context (an input like `" onmouseover="alert(1)` can break out). Encoding is context-specific; the same value needs different encoding in different places.

## Common mistakes

- Marking content "safe" to allow formatting. That disables the one defence; if you need some HTML, sanitise with a vetted allow-list library instead of trusting input.
- One encoding for all contexts. HTML-body escaping does not protect an attribute, a URL, or a JS context; encode for where the data lands.
- Building HTML with `innerHTML`/string concatenation in JS. That is the DOM-XSS path; use `textContent` or safe DOM APIs, not raw HTML from data.
- Treating CSP as the fix. CSP is a second wall; a missed encode is still a vulnerability, and CSP can be bypassed or misconfigured.
- Forgetting stored XSS is delayed. The payload saved today fires on whoever views it later (including admins) — output encoding must happen at *render*, every time, not just validate at input.

## Go deeper

XSS severity comes from what the script can do *as the user*: read the page, make authenticated requests (the reason `HttpOnly` cookies from Week 3 do not fully save you — the script acts from within the page), exfiltrate data, or chain into account takeover. That is why it sits in the Injection family at the top of the Top 10, and why a single unescaped field is not "just a popup" but a foothold to act as any viewer, admins included.

CSP deserves respect and realism: a strict policy (`script-src 'self'`, no `'unsafe-inline'`, nonces or hashes for the scripts you do need) genuinely neutralises most injected scripts, but a loose one (`'unsafe-inline'`, wildcards) provides little. Rolling out CSP usually means refactoring inline scripts and styles out of your HTML first — which is real work, and is why teams adopt it in report-only mode, watch what it would have blocked, then enforce. It is defence in depth done properly, not a header you paste in.

**Think it through:** your framework auto-escapes everything and you have no `| safe` anywhere, yet a pentester still lands stored XSS. Where did it come from? *(Almost certainly client-side (DOM-based) XSS or an attribute/JS context the server-side template engine does not cover: e.g. JavaScript that does `element.innerHTML = data` or `eval`/`document.write` with server-provided data, or data placed into an inline event handler or a `<script>` block where HTML-body escaping does not apply. Server-side auto-escaping protects the HTML body it renders; it does not protect what your own client-side JS later does with data, nor non-HTML-body contexts. The fix is safe DOM APIs (`textContent`), context-appropriate encoding, and a CSP that blocks inline script as a backstop.)*

## Check yourself

1. What is XSS, and which injection principle does it share?
2. Why is output encoding context-specific?
3. Why is "mark it safe to allow formatting" dangerous, and what do you do if you truly need some HTML?
4. Does a framework's auto-escaping make you safe from all XSS?
5. What does a CSP add, and what does it *not* replace?

**Answers.**
1. Untrusted data included in a page without encoding, so it executes as script in the browser; it is the same data-becoming-code principle as SQL injection, in the browser context.
2. Because the correct escaping differs by where data is inserted (HTML body vs attribute vs JavaScript vs URL); the wrong encoding for a context leaves a hole.
3. It disables the auto-escaping that prevents XSS; if you genuinely need some HTML, sanitise it with a vetted allow-list library (e.g. DOMPurify) rather than trusting the input.
4. No — it protects the HTML body it renders, but not DOM-based XSS from your own client-side JS (`innerHTML`, `eval`) or non-body contexts; those need safe DOM APIs and context-appropriate encoding.
5. CSP restricts what the browser will execute (e.g. no inline scripts, same-origin only), turning some injections into blocked ones; it does not replace output encoding — a missed encode is still a bug.

## Your variation

Take one value shown in both the HTML body and an HTML attribute, and show that body-escaping alone leaves the attribute context exploitable (e.g. `" onmouseover="alert(1)`). State the encoding each context needs.

## Workplace note

XSS remains one of the most common web vulnerabilities, and the modern version lives in the bypasses — `| safe`, `innerHTML`, inline handlers — and in client-side code the server template never touches. Knowing to encode for the context, to treat every raw-HTML escape hatch as a red flag, and to back it with a real CSP is exactly the secure-coding judgement that keeps attacker script out of your users' browsers.
