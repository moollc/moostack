---
name: cinematic-storyboard-frames
description: >-
  Use when making AI storyboard or shot frames for a film, documentary or
  commercial shoot: one frame at a time, cinematic photoreal prompts lit for
  the time of day, cheapest tool first (ChatGPT or Gemini web), a per-frame
  check and a 2x2 contact sheet every four frames.
---

# Cinematic storyboard frames

Works with: an agent that can use ChatGPT or Gemini on the web (or an image API) and run Python.

## Rules

- Generate ONE frame at a time and check it against the real place and the brief before starting the next. Never batch a whole set; batch output reads as slop.
- Look: cinematic photoreal documentary, lit for the expected time of day and weather, a camera-style grade (for example a natural cinematic picture profile), natural skin tones, believable greens, slight grain, no text or invented signage.
- People: ordinary local people with no real likeness, in plain everyday clothes. Write "no safari outfits" in the prompt, because models default to khaki safari looks.
- Keep phone numbers, payment details and other private information out of prompts.
- Ask the user before any paid image run.

## Prerequisites

- The shot list or brief with, per shot: ID, action, support, lens, aperture, framing, people, background, time and month, weather.
- Reference photos of the real location if any.
- A storyboard folder for the project.
- Python with PIL for the contact sheet.

## Plan before the first frame
1. Name the payoff: the one image the sequence builds toward (the reveal, the result or the end line's picture). Check that the opening sets it up and that the last frame delivers it.
2. Give each shot a short record: shot ID, what happens, shot size, screen direction of any movement, incoming eyeline and what motivates the cut to the next shot. Add these to the shot list fields above when the board will be handed to an edit.
3. Keep the same screen direction across neighbouring shots unless a visible turn motivates the reversal.
4. Still generate one frame at a time in shot order (see Rules). The plan guides each prompt; it is not a reason to batch.

## Steps

1. Tool routing, cheapest first:
   1. ChatGPT web or Gemini web (no extra cost while the plan's quota lasts). See `web-llm-offload`. Keep one storyboard chat per project so the look stays consistent.
   2. If both are limited, a paid image API at a small size (about 1K) as backup, with the user's OK. Check current prices first.
      Prices seen Nov 2026: Gemini Flash Lite image at 1K about US$0.034 a frame (about half that in Batch mode); Gemini Flash at 0.5K about US$0.045. OpenRouter rejects the 512 or 0.5K size for Flash Lite, so use 1K there.
   3. The web apps have no size picker and don't publish quotas per size, so smaller renders do not save web quota.
2. Write the prompt from this template:
   "Same look and same <place>. Shot <ID>: <what happens>. <Support: sticks/handheld/drone>, <lens and focal length>, <aperture>, <framing and eyeline>. <People and wardrobe>. <Background>. Time about <clock time> <month>: <light quality and direction, weather>. <Grade> documentary grade, natural skin tones, slight grain, no text."
   - Interviews: eyeline just beside the lens, discreet lav, face in open shade, background soft but not blown.
   - Establishing: low angle, subject in the lower third, layered terrain behind, small figures for scale.
3. Generate the frame and save it as `NN_<ShotID>.png` in the storyboard folder.
4. Check the frame (Verification). Regenerate once with a corrected prompt if it fails.
5. After every four frames build a 2x2 contact sheet with PIL: 960x540 tiles, 10 px gaps, a small black label with the shot ID, JPEG quality 85.

## Verification (each frame)

- Time of day and light match the brief, with no harsh midday shadows unless intended.
- Lens and depth of field look believable for the stated settings.
- Place matches the real location (terrain, vegetation, buildings). Flag any landmark that is a stand-in when no reference photo exists.
- Wardrobe, eyeline and props are right; no text artifacts.

## Verification (whole board, after the last frame)
- Read the contact sheets in order with the captions hidden. Each frame should show where to look and why the next cut happens.
- Compare each frame with the next one. Flag an unexplained jump in eyeline, screen direction, light or time of day and a prop or wardrobe change between frames that should match.
- Shrink the board until each panel is about 120 px wide. The subject and point of focus should still read.

## Failure modes and fixes

| Problem | Fix |
|---|---|
| Safari or khaki wardrobe | Add "plain everyday clothes, no safari outfits" and regenerate. |
| Look drifts between frames | Keep the same chat and start with "Same look and same <place>". |
| Text or signage in the frame | Add "no text, no signage" and regenerate. |
| Web quota limited | Switch to the other web app, then the paid backup with the user's OK. |
| Screen direction flips between neighbouring frames | Regenerate the later frame with the same direction stated, unless the action turns. |
| A prop, wardrobe or light changes between frames that should match | Restate the matching detail from the earlier frame in the prompt and regenerate. |

## After

Send the new frame plus the latest contact sheet, with a one or two sentence pass or list of misses, then move to the next frame. After the last frame, run the whole-board check and send the final contact sheets with the shot records.
