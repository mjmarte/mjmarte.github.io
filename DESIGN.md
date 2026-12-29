# Design rules

These rules cover every page on manueljmarte.com. The styles live in `assets/site.css`. Run
`python3 tools/check_design.py` before publishing; it fails if a rule marked (checked) is broken.

## Type

1. Inter sets everything you read, the name included, and IBM Plex Mono sets dates and small labels.
2. Five sizes, all from tokens (checked):

   | Token | Size | Used for |
   |---|---|---|
   | `--t-name` | 30px | The name under the portrait, on narrow screens |
   | `--t-lede` | 20px | The name in the masthead |
   | `--t-body` | 17px | Text, section headings, navigation |
   | `--t-small` | 15px | Posts, journal names, Recent entries |
   | `--t-micro` | 14px | Dates, labels, words inside pictures, small print |

3. Three weights (checked): 400 for text, 500 for headings and labels, 600 for links and your name in a citation.
4. Two line heights (checked): 1.6 for text, 1.5 for headings and labels.
5. Labels (Recent, Published, Under review, In preparation) share one style: mono, 14px, gray, sentence case.
6. No line of prose is wider than 62 characters.

## Layout

7. All spacing comes from the nine `--space` tokens (checked).
8. Text sits in one 40rem column. Recent has the 18rem column to its right. The logos close the opening in one row across both, under a full-width line (two rows of two on a phone). The menu ends on that column's right edge. Research is the one section that runs across both, and so do the lines above and below it.
9. Funding and Background use the same 10rem date column, so their text starts on one line. On wide screens the Research pictures start on that line too, with the area names to their left. Publications use 5rem, because they show only a year.
10. The layout changes only at 36, 48, 60 and 68rem (checked).

## Opening

11. The name appears once. Below 60rem the page opens with the portrait, then the name, the menu under it, a line in ink, and the posts. From 60rem up, the name and menu share the top line and the posts sit beside the portrait. Each post is in medium weight with its institution under it.

## Research pictures

12. Research is five areas with two pictures each. An area has a name and nothing else, and under each picture goes only the source it links to, with its open data if there is any. No subtitles, no captions, no sample sizes. Trials are spelled out with the short name in parentheses.
13. Every picture is 15rem tall, links to its source, and keeps its labels at 14px whatever the width of the screen.
14. One color, one meaning, in every picture: ruby is people with aphasia, blue is healthy adults, orange is stroke in the past, teal is where stimulation goes, purple and gold are a bilingual person’s two languages, with purple for the practiced or first one. The first two match the papers. Black and gray are for references, such as a first stroke or the gist, and for electrodes. Every line and group has its name beside it, and groups also differ in shape. In the network of words, a dashed line marks an improvement that can happen but is not certain.
15. A chart prints at least one number near the top of its scale and one near the bottom. The map of retellings has no scale, because only the distances on it mean anything.
16. The charts are drawn by `tools/research_figures.py` from `tools/research_figures.json`, which names the source of every number. Run the script after changing the numbers.
17. The two brains are the MNI152 template, drawn by `tools/brain_pictures.py`. The stroke under the electrodes is an example, not a patient. Electrodes are solid, all alike, and sit in a tight ring. A colored area on a brain is one flat color, because a fade looks like measured current. The copyright notices are stored inside the picture files and have to stay there.
18. Trials are described only from their public registrations. Example words are chosen for the picture and are never items from a test. No conference result appears before its embargo lifts.
19. The small print under the pictures says what the shading, ovals and dots are, how the curves were made, what was counted and who owns the sources. Nothing else goes there.

## Color

20. All colors are tokens defined at the top of the file (checked). Text uses the three inks, and links use Heritage Blue. The Johns Hopkins Medicine accents (teal, orange, ruby, purple, gold) appear only inside the Research pictures.
21. Logos stay gray until hovered.

## Links and motion

22. Links are blue and semibold, except in the masthead, where they are regular weight. A conference in Recent links to its own page.
23. Every text link gets lighter and underlined on hover. Icons and pictures only get lighter.
24. Every focus outline is 2px of blue, 3px away (checked).
25. Every transition takes 200ms and switches off for visitors who ask for reduced motion (checked).

26. From 60rem up, the menu stays at the top of the window and turns to frosted glass once the page scrolls under it. It is the only glass on the site. The section on screen is underlined in it.
27. Jumps within the page glide, and the longer publication lists unfold and fold in 320ms, because they travel further than a hover does. The name in the menu leads back to the top. Nothing else on the page moves by itself.

## Content

28. Months in Recent are three letters and a year: `Dec 2026`. Newest first, five entries at most.
29. Date ranges are written `2026 to 2028` or `2026 to present`.
30. A title is worded as the journal printed it and links to its DOI once published. Before that it links to the preprint's landing page, never to a raw PDF on another site.
31. Links to another page or file on the site start with `/`; links to a section of the same page start with `#`. Only the metadata spells out the full address.
32. Any new page needs a title, a description and a canonical link, and uses `assets/site.css`. Every page links it with the version the checker prints (checked), so a browser never shows a new page with old styles.
