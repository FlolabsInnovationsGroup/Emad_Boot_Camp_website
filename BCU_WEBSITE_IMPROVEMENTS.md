# BCU Website Improvements

Base: `BCU_17cards_hold_dissolve_all_FULL_site.zip` (17 cards, hold-and-dissolve on 14 loop cards).
Scope: improvement pass, not a redesign. Preview only, nothing was deployed.

## 1. Summary of changes

| # | Change | Why |
|---|--------|-----|
| 1 | Ecosystem section now lists all 17 projects in six groups (was 14 projects in five groups, missing Cosmos Intelligence, Space Buddy and Athletic Performance Intelligence). Big number, caption, count sentence, group counts and the "Read the 17 case studies" link all come from one data file. | Fix the stale 14-count and the three omissions. |
| 2 | One central project file, `tools/projects.json`, plus `tools/build_site.py`. The generator writes the carousel cards, tick buttons, filter chips and counts, and the ecosystem section. Re-running it on the shipped `index.html` produces a byte-identical file. | One source of truth, no conflicting hard-coded counts. |
| 3 | Category filter above the carousel: All Projects (17), AI & Software (6), Robotics (2), Space (3), Research & Institutes (2), Design & Creative (2), Group & Global Hubs (2). | Requested feature. |
| 4 | The 8 cards that had no tags (Hephaestus, FloLabs Innovations Group, FloTravel, Legal & Ethics, Space Ventures, Cosmos, Space Buddy, Athletic Performance Intelligence) now show their category label as a tag. | Requested: missing category tags on newly added cards. |
| 5 | Pause/resume button in the carousel controls. | Requested accessibility control. |
| 6 | Visible focus ring on cards (white outline plus dark halo). | The old dark ring was invisible on dark photos. |
| 7 | Home and End keys on the carousel (ArrowLeft/Right already existed). | Keyboard completeness. |
| 8 | `.mcard[hidden]{display:none}`. | Needed so filtered cards really leave the layout. |
| 9 | Scrim overrides on 7 cards where measured text contrast was below 4.5:1 (see section 7). | Contrast over animated backgrounds. |
| 10 | `data-poster` added to the FloStudios and Cosmos videos (existing stills). | See section 5. |
| 11 | Stale HTML comment "ecosystem and the fourteen streams" corrected. | Consistency. |

## 2. Files modified

- `index.html`: the only existing file that changed. `media/` is byte-identical to the previous version (checked with `diff -rq`).
- Added: `tools/projects.json`, `tools/build_site.py`, `tools/qa/` (test scripts, logs, contrast results), this report.
- Change-control check: after removing the regenerated regions from both versions, the remaining diff is the comment fix and the three count lines in the ecosystem header.

## 3. Categories and assigned cards

Card order is unchanged inside every category. Default is All Projects.

- **AI & Software (6):** MoodChanger, CAIPO, MoodChanger for Pets, FloBrain, FloTravel, Athletic Performance Intelligence
- **Robotics (2):** Humanoid Robots, TARRL
- **Space (3):** Space Ventures Institute, Cosmos Intelligence, Space Buddy
- **Research & Institutes (2):** Hephaestus International, Legal & Ethics Ventures Institute
- **Design & Creative (2):** FloStudios, Connecting The Dots
- **Group & Global Hubs (2):** FloLabs Innovations Group, FloLabs International

Deviations from the brief's suggested labels, and why:

- "Robotics & IoT" became **Robotics**. No card is primarily IoT. CAIPO has an IoT tag but is a wearable AI product, so it sits under AI & Software.
- "Space & Emerging Technologies" became **Space**. I could not verify "emerging technologies" as a category for any project.
- **Group & Global Hubs** was added. FloLabs Innovations Group and FloLabs International are hubs. Putting them in Research & Institutes would have been a miscategorization. The old ecosystem section already treated them as their own group.
- The ecosystem groups now equal the filter categories. The old five groups were replaced. Space Ventures Institute moved from "Institutes" to Space. Cosmos Intelligence calls itself an "open research and product initiative", not an institute, so Space is the better fit than Research & Institutes. This is a judgment call and easy to change in `projects.json`.

## 4. Video playback improvements

Preserved: all MP4s, hold-and-dissolve timings, the cap of 3 simultaneous videos, visible-first priority, lazy loading.

Changed in the playback logic (no video was re-encoded):

- Filtered-out cards are hidden, so they count as off screen. Their videos pause at once and release their buffer after 5 s.
- Playback position is remembered when a buffer is released and restored when the card returns, so the video resumes instead of restarting. Checked: stored 3.44 s, first reading after return 3.42 s.
- Returning to a card within 5 s keeps the loaded video (no reload).
- Videos still never start in reduced-motion or data-saver/2G mode.
- On a load error the still stays visible and the video stays transparent.
- The old per-frame loop that measured every card with `getBoundingClientRect` is replaced by arithmetic on `scrollLeft`.

No defect (ghosting, black flash, frozen frame) was found in the existing clips, so none was re-encoded. File-level checks from the earlier build showed no black frames at the loop point.

## 5. Poster additions

FloStudios and Cosmos were not missing stills. Their card art already showed `media/img/fs_card.webp` and `media/img/cosmos.webp` through CSS. What they lacked was the `data-poster` attribute on the video. I added it, pointing at those existing files. No image was generated or extracted. Both files exist. Test with all MP4 requests blocked: cards 3, 15, 16 and 17 kept their stills and the videos stayed transparent.

## 6. Accessibility

- Filters: native `<button>` elements with `aria-pressed`, grouped as "Filter projects by category". A polite status line announces, for example, "Showing 3 projects in Space".
- Filtering updates the carousel label, each card's "N of M" label, the tick labels and the counter. Hidden cards leave the accessibility tree and the tab order.
- Keyboard: Tab to a chip, Enter or Space to select. On the carousel, ArrowLeft, ArrowRight, Home and End work.
- Pause/resume button: 44 px, `aria-label` flips between "Pause card animations" and "Play card animations", the choice is remembered in `localStorage` (guarded). It is hidden when nothing can animate (reduced motion, data-saver, no IntersectionObserver).
- Reduced motion: no video loads or plays, stills show, the pause button is hidden, filtering is instant (no fade).
- Touch targets: filter chips are 44 px tall on coarse pointers.
- Contrast: measured per card (section 7).

## 7. Performance and contrast

Performance: one scroll computation without layout reads per card, no new libraries, no extra observers (the existing pair now also covers filtered cards), one small set of chip listeners. **Not benchmarked.** I did not measure frame times or memory, so I make no numeric claim.

Contrast method: for each card I hid the text, captured the card at the poster and at four video positions, took the brightest 5% of pixels behind each text element, and computed the WCAG ratio for the real text colour and opacity (4.5:1, or 3:1 for large text). This is deliberately conservative.

- Before: 7 cards below 4.5:1 in their worst frame: FloStudios 3.88, Hephaestus 3.1, FloLabs International 3.89, FloTravel 3.45, Space Ventures 4.05, Space Buddy 4.08, Athletic Performance Intelligence 2.91.
- Fix: per-card scrim overrides (`--scrim-t1`, `--scrim-t2`, `--scrim-b`). The other 10 cards keep their exact original scrim, because the new variables default to the old values.
- After: all 17 pass; the lowest worst-case ratio is about 4.7:1.
- The 7 cards are slightly darker behind their text than before. Check them by eye.

## 8. Issues identified but not changed

Content (no policy text was changed):

1. **"Paid contributor" wording vs stipends.** The Why section says interns "transition from an intern role to a paid contributor", and the FAQ calls Tier 2 "the paid contributor tier". Elsewhere stipends are described as performance-based, region-adjusted, unpublished and not guaranteed. This reads as a tension and needs a decision from whoever owns the program terms.
2. **39 paths wording.** The stats say "39 Internship roles open now", the careers heading says "39 Internship Paths to Choose From". The number is consistent (the seven career groups sum to 6+6+6+7+5+5+4 = 39), but "open now" and "paths" are different claims.
3. **"Live initiatives instead of simulations"** appears above a list that includes Space Buddy, whose own site says its capabilities are planned. The Space Buddy card already says "currently in development".
4. **"Each link opens that initiative's own site"**: Connecting The Dots links to a YouTube channel, and Space Buddy links to a product page on the Cosmos Intelligence site.
5. **Tags are mixed.** Older cards use skill tags (Front-end, Back-end, Design, Internet of Things). The 8 previously empty cards now show a category label. FloLabs International carries a single "Design" tag. Whether these should share one vocabulary is an editorial call.
6. Scholarship and payment plans are consistently described as "still being confirmed". Tier 1 is consistently $500 up front plus $50 per month, 500 hours (450 plus 50). No issue found.

Media: third-party marks remain visible in some clips (the boot in the Athletic Performance Intelligence clip, flag patches, UNITREE, SpaceX, FloTravel marks). Not changed.

## 9. Tests performed and results

**Static validation (no browser):**
- 53 local file references checked: all resolve. (One false positive: a CSS attribute selector `[data-src="live"]` that existed before.)
- No duplicate ids, no broken `#` anchors, 0 `target="_blank"` links without `rel="noopener"`.
- No remaining "14 initiatives", "five groups" or "fourteen" in visible text.
- Generator round trip: rebuilding the 17 original cards from `projects.json` was byte-identical to the originals; rebuilding the final page is byte-identical to itself.

**Runtime validation (headless Chrome via Playwright, 41 checks, all passed; log in `tools/qa/qa1_final.log`):**
- At 1440, 1024, 768, 390 and 320 px: no horizontal overflow, filter bar visible with 7 chips, no JavaScript errors, no failed requests (apart from Google Fonts, which the sandbox blocks).
- Each filter shows the right cards in the original order with the right counts, tick count, carousel label and status text. After filtering, hidden cards hold no video and at most 3 videos play.
- No page reload during filtering.
- Keyboard: Tab, Enter and Space on chips; Home, End and arrows on the carousel; focus ring present on card links.
- Pause stops all playback and shows stills, resume restarts it.
- Reduced motion (emulated): no video loaded, pause button hidden, filtering works.
- Poster fallback with all MP4 requests blocked.
- Layout shift: 0 at 1440 and 390 px, including after five filter switches.
- After filtering, each visible card's "N of M" label and each tick label were renumbered correctly (checked on Research & Institutes), and returning to All restored "17 of 17" with no hidden cards.
- Screenshots reviewed at 1440 (all, Space filter, ecosystem, dark theme with a filter selected) and 390 (filter bar).
- Contrast measurement (section 7).

**Not tested:**
- Safari, iOS and Firefox. Only Chrome ran.
- Real touch devices. Touch was emulated only.
- Screen readers (VoiceOver, NVDA, TalkBack). The ARIA structure and status text were checked, not heard.
- Data-saver/2G mode at runtime (the logic is unchanged and untested).
- Real-time playback smoothness. I verified frames and states, not perceived motion.
- Layout shift and text wrapping with the real DM Sans font. The sandbox blocks Google Fonts, so every run used the fallback font.
- Dark theme of the pause button. The filter chips were checked in dark mode by screenshot; the pause button sits below the carousel and was not looked at there.
- Production deployment. None was done.
