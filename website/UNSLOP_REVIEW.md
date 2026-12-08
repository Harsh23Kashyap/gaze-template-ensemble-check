# Unslop review

Signs list: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png (3 of the QA set).

## Found and fixed
- Chart: the mean value labels sat on top of the dots, and the axis title touched the tick labels. Means moved into the row labels ("Whole image, mean 0.353"), axis title moved below the ticks.
- First QA run: the loaded-status line was kept as a 1px hidden element, which read as squeezed text at 200% and 250%; it is now removed from layout after load. The h1 at 250% on a phone was narrower than four characters of its own size; side padding now scales with the viewport and the h1 starts smaller.
- Layout shift on load (Lighthouse CLS about 0.9): the footer jumped when results arrived. The main column now holds the viewport height and the status line is positioned out of flow.

## Checked and left
- Surfaces: one neutral paper, one card step, hairlines; no gradients, glows or blobs.
- Accent: plum appears on the CE row, the selected case, the primary export button and focus rings only.
- Type: headings at weight 500, sentence case, no tracked uppercase labels. MULTIPLE TEMPLATES and WHOLE IMAGE stay in capitals because the paper names its methods that way.
- Icons and emoji: none.
- Copy: no exclamation marks, no hype words, every number carries its denominator.
- Motion: one user-started step-through, no load animation, no hover scaling on cards.
- Charts: one chart, two strong series (MT slate, CE plum) and two hollow muted series.

## Not fixed
- The first screen repeats the C1 and C2 sentences that appear again in the study section. Kept on purpose: the first screen must carry the finding, and the study section must stand alone.
