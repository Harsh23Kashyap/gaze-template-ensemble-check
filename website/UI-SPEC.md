# UI spec: gaze templates and the pointy question

## Audience and job
A vision researcher who knows attribute learning, reading for five minutes. They should leave knowing what the paper set out to do, how its MULTIPLE TEMPLATES method works in plain terms, what our held-out setting reproduced, and what the whole-image cluster ensemble control showed. A second job: pick one shoe image, see how each method voted on it across the 10 cross-validation repeats, compare two methods, and export that case.

## Type pairing
Optima headings, Iowan Old Style text, SF Mono figures and image ids (system stacks, no web font fetch). Optima reads like the label on an eye-tracker calibration card; Iowan keeps long method text calm; mono keeps the repeat counts aligned.

## Palette with contrast
- Paper #fbf9f6, ink #1f1a1d (16.3:1), muted ink #5a5258 (7.2:1).
- Accent plum #6c1860 (10.3:1 on paper), used for the CE arm, the selected case and focus rings. Plum stands for the fixation dot of a gaze plot.
- Second series slate #3d4a57 (8.6:1) for MT; WI and RE use muted ink and hollow marks.
- Dark: paper #171316, ink #eee8ec, muted #b8adb5, accent #e2a6d6.
- Every pair is in palette.json and checked by the contrast tool.

## Spacing
4px base, steps 4, 8, 12, 16, 24, 32, 48. Sections 48 apart, items inside 12 to 16.

## Layout archetype
Calibration-card split: the first screen holds the question and the paper's pointy result on the left and our CE against MT result with its WI control beside one saved case strip on the right. Below: the paper half and our half under headings that name their own setting, the measured chart, the case bench, then closed disclosures.

## Signature visualisation
The repeat strip, drawn from the research object: for one shoe image, four rows (WI, RE, MT, CE) of 10 cells, one per repeat of 5-fold cross-validation, filled when that method said pointy in that repeat. The human majority label sits at the head of the strip. It is the evidence a reader needs to see why only 2 images separate MT from CE.

## Measured chart
One dot chart: pointy F per repeat for each method (10 dots per row) with the mean as a tick. No second chart.

## Control states
Buttons and list items: rest, hover (surface step), focus (3px plum ring), selected (plum left rule and aria-pressed or aria-current), disabled (muted, not used). Loading text with aria-busy, an explained error with Retry.

## Motion
One user-started step-through of the 10 repeats on the strip (600 ms per step, finite, Pause, stops on hidden tabs). Under reduced motion the Play button is hidden and all repeats show at once.

## Copy tone
Plain, specific, numbers with denominators, no hype. Headings say which setting the text describes: "The paper, on its pooled test set" and "Our study, held-out inside the 300 gaze images".

## References and the decision each informed
1. Tobii and EyeLink fixation plots: the plum fixation dot became the accent.
2. Paper Table 1 of the WACV 2017 article: rows per method, which set the order WI, RE, MT, CE in the strip and chart.
3. Unslop signs (Damir Sokolovsky, CC BY 4.0): one accent used on the one thing that matters, no tracked uppercase labels, weights 400 and 500.
4. Cleveland dot plots: dots over bars for 10 repeats, so spread is visible.
