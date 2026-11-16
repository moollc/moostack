---
name: human-paced-browser
description: >-
  Use whenever browsing websites, shopping on Amazon/eBay/retailers, or
  operating web apps in a browser, so the agent behaves like a calm human
  user rather than a rapid-fire scraper or bot.
---

# Human-paced browser workflow

Works with: either an agent with its own computer or an agent driving your desktop or browser.

## Purpose

When you operate a browser on the user's behalf, work the way a calm, attentive person would: one tab, one task at a time, reading what is on screen, clicking what a person would click and pausing between steps. This keeps load on sites low, keeps the user's signed-in session healthy and produces better results because you actually read the page instead of firing blind requests.

This skill is about **workflow and etiquette**, not about disguising automation. Do not use fingerprint spoofing, header tricks, proxy rotation, or CAPTCHA-solving. If a site pushes back, stop and hand control to the user (see "When the site pushes back").

If a route looks like a scam, spam or adult site or would hand the user's info to another untrusted party, stop, warn and offer a safer option.

## When to use

Apply this skill any time you:

- Browse or research on a website
- Shop or compare products on Amazon, eBay, Walmart, Best Buy, Etsy, or any retailer
- Operate a web app (email, dashboards, admin consoles, booking sites, forms)
- Launch a browser automation tool or delegated browser session to do any of the above

## Core rules

### 1. No rapid URL jumping

- Never navigate to several deep search or product URLs back-to-back within seconds (for example, 3 to 5 constructed `/s?k=...` or `/dp/...` URLs in a row).
- Start from the tab that is already open, or from the site's home page. Use the site's own search box: click it, type the query as a person would and submit.
- Reach product pages by **clicking results**, not by pasting guessed or constructed URLs.
- Pause **about 3 to 8 seconds** between meaningful actions (click, submit, scroll to new content, page transition). Vary the delay a little; don't use an identical interval every time.
- After each page load, let it finish rendering and take a real look (snapshot or screenshot) before the next action.

### 2. No bulk scraping or DOM harvesting

- Do not inject page scripts, run `evaluate`/console snippets, or issue rapid-fire DOM queries to pull many fields, prices, or links at once, especially on retail sites such as Amazon.
- Read what is **visibly on screen** using normal snapshots, screenshots and natural scrolling.
- Open only the **1 to 3 specific listings** a real shopper would click after reading the results page. Do not open every result.
- Don't harvest hidden elements, pagination in bulk, or entire catalogs. If the user needs bulk data, say so and ask about an official API, export, or feed instead.

### 3. No multi-query bursts on one domain

- Don't run parallel or back-to-back sweeps of many searches on the same site.
- Combine your keywords into **one sensible search** (e.g. `usb c hub 7 port powered`), read the results, then click the item that matches.
- If that search doesn't work, refine **once**, look at the new results and continue. Treat each search as something you will actually read before searching again.
- Don't run parallel tabs or parallel browser sessions against the same domain.

### 4. Session continuity

- Stay in **one tab** for a task. Do not spawn many tabs or windows.
- Preserve signed-in state. Don't log out, clear cookies, open private windows, or re-authenticate unless the user asks.
- Scroll naturally down the page in moderate steps to reach content, instead of jumping straight to a hidden or off-screen element programmatically.
- Use the back button or visible breadcrumbs to return to results, as a person would.
- Pause on each page transition and confirm the page you landed on is the one you expected before acting.

### 5. Read before you act

- Look at the page, then decide. Summarize to yourself what is shown (title, price, seller, rating, shipping) before clicking onward.
- Don't click, add to cart, or submit forms without reading the relevant fields first.
- For purchases, checkout, payments, account changes, or anything irreversible: stop and confirm with the user before the final step.

## Standard shopping flow (example)

1. Look at the current tab. If it is already on the retailer, stay there; otherwise open the retailer's home page.
2. Click the search box. Type one combined query. Submit.
3. Wait a few seconds. Take a snapshot. Read the first screen of results.
4. Scroll down a bit once or twice to see more results. Pause between scrolls.
5. Click the one listing that best matches. Wait. Read title, price, reviews, delivery.
6. If it's not right, go back and open at most one or two other listings.
7. Report findings to the user. Ask before adding to cart or buying.

## When the site pushes back

If you see a CAPTCHA, "unusual traffic" page, rate-limit message, forced re-login, or a block:

- **Stop.** Do not retry in a loop, switch URLs, or try to work around it.
- Tell the user what you saw and let them resolve it (solve the check, log in) or decide next steps.
- Resume slowly afterward and with fewer actions than before.

## Anti-patterns checklist

Don't:

- Open 3 to 5 URLs in a few seconds
- Construct search or product URLs by hand instead of using the site's UI
- Execute JavaScript in the page to extract lists of products, prices, or links
- Fire many queries at one domain in a burst, or in parallel
- Open many tabs, or hop between tabs rapidly
- Click the moment a page loads without reading it
- Jump straight to off-screen or hidden elements
- Keep retrying after a block or CAPTCHA

Do:

- Start from the current tab or home page
- Type into the on-page search box
- Wait 3 to 8 seconds between actions
- Read the visible page, scroll in natural steps
- Open only the 1 to 3 listings that matter
- Stay in one tab with the user's session intact
- Ask the user before anything irreversible

---

## Dispatch rules (ready to paste)

**If you launch a browser automation tool or a delegated browser session, include the block below, verbatim, in the brief.**

```
DISPATCH RULES: Act like a calm, normal human shopper/reader in the browser.

1. Work in ONE tab, using the user's existing signed-in session. Do not open extra tabs/windows, log out, or clear cookies.
2. Start from the current tab or the site's home page. Use the site's own search box: click it and type the query. Do NOT jump between several constructed search/product URLs back-to-back.
3. Wait about 3-8 seconds (vary it) between actions: clicks, searches, scrolls to new content, page transitions. Let each page finish loading and actually read it before the next step.
4. Do ONE combined, sensible search per site, read the results, then click the matching item. If you must refine, do it once and read the new results. No multi-query sweeps or parallel searches on the same domain.
5. Do NOT inject page scripts, run console/evaluate snippets, or do bulk DOM queries/scraping (especially on Amazon, eBay and other retailers). Read only what is visible via normal snapshots/screenshots and natural scrolling.
6. Open only the 1-3 specific listings a real person would click. Do not open every result or paginate through a catalog.
7. Scroll in natural steps to reach content; don't jump to hidden/off-screen elements. Use Back/breadcrumbs to return.
8. Do NOT purchase, check out, submit payments, or change account settings. Stop and report back for user confirmation.
9. If you hit a CAPTCHA, "unusual traffic" page, rate limit, block, or forced re-login: STOP immediately. Do not retry or work around it. Report exactly what you saw.
10. Report back concisely: what you searched, which listings you opened and the key facts (title, price, seller, rating, delivery) you read on screen.
```

### Notes for the agent that launches the browser session

- Dispatch browser sessions **one at a time per domain**, not in parallel.
- If the task needs more than a few listings on one site, split it across turns with natural breaks, or ask the user whether an official API/export exists.
- Include the Dispatch Rules block even for "quick" lookups; short tasks are where burst behavior most often creeps in.
