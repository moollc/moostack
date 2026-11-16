# Human-paced browser

Works with: either an agent with its own computer or an agent driving your desktop or browser.

A workflow skill for any agent that drives a real browser: act like a calm person, not a scraper.

There are no scripts to install. Copy this folder into your agent's skill library (see the [moostack root README](../README.md)) and apply it whenever the agent is browsing, shopping or filling in web apps.

## Why it exists

Rapid URL jumping, parallel tabs and page-script scraping trip bot defenses, wear out signed-in sessions and produce worse answers because the agent never actually reads the page. This skill is etiquette, not camouflage. It does not cover fingerprint spoofing, proxies or CAPTCHA-solving. If a site pushes back, the agent should stop and hand control to the user.

If a route looks like a scam, spam or adult site or would hand your info to another untrusted party, stop, warn and offer a safer option.

## What's in the skill

- One tab, one task, 3 to 8 second pauses between actions
- Use the site's own search box; don't paste constructed result or product URLs
- Read what is visible; no injected scripts or bulk DOM harvests
- Open only the 1 to 3 listings a person would click
- Confirm with the user before checkout, payments or account changes
- A paste-ready dispatch block for any delegated browser session

Pair this with [whatsapp-web-safety](../whatsapp-web-safety/) whenever the browser is on WhatsApp Web.
