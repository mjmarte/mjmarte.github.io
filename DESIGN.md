# Design rules

These rules cover every page on manueljmarte.com. The styles live in `assets/site.css`. Run
`python3 tools/check_design.py` before publishing; it fails if a rule marked (checked) is broken.

## Type

1. Inter sets everything you read, and IBM Plex Mono sets the name, dates and small labels.
2. Four sizes, all from tokens (checked):

   | Token | Size | Used for |
   |---|---|---|
   | `--t-lede` | 20px | The name in the masthead |
   | `--t-body` | 17px | Text, section headings, navigation |
   | `--t-small` | 15px | Role line, journal names, Recent entries |
   | `--t-micro` | 14px | Dates, labels, words inside pictures, small print |

3. Three weights (checked): 400 for text, 500 for headings and labels, 600 for links and your name in a citation.
4. Two line heights (checked): 1.6 for text, 1.5 for headings and labels.
5. Labels (Recent, Published, Under review, In preparation) share one style: mono, 14px, grey, sentence case.
6. No line of prose is wider than 62 characters.

## Layout

7. All spacing comes from the nine `--space` tokens (checked).
8. Text sits in one 40rem column. Recent and the logos share the 18rem column to its right. The menu ends on that column's right edge. Research is the one section that runs across both, and so do the lines above and below it.
9. Funding and Background use the same 10rem date column, so their text starts on one line. Publications use 5rem, because they show only a year.
10. The layout changes only at 36, 48, 60 and 68rem (checked).

## Research pictures

11. Research is four pictures, one per area. Under each go the area's name, one short line and where the work was published. No paragraphs, no captions, no sample sizes.
12. Every picture is 15rem tall, links to its source, and keeps its labels at 14px whatever the width of the screen.
13. Blue marks what a study is about and grey marks what it is compared with. Each line also has its name beside it. On the word map, a dashed line marks an improvement that can happen but is not certain.
14. A chart prints at least one number near the top of its scale and one near the bottom.
15. The two charts are drawn from `tools/research_figures.json`, which holds numbers read from the published figures. Run `python3 tools/research_figures.py` after changing it.
16. The brain is the MNI152 template. The blue half of the cerebellum is the target of the PART-CN trial. The template's copyright notice is stored inside the picture file and has to stay there.
17. The small print under the pictures says what the shading is, how the curves were made and who owns the source. Nothing else goes there.

## Colour

18. All colours are tokens defined at the top of the file (checked). Text uses the three inks, and links use Heritage Blue.
19. Logos stay grey until hovered.

## Links and motion

20. Links are blue and semibold, except in the masthead, where they are regular weight.
21. Every text link gets lighter and underlined on hover. Icons and pictures only get lighter.
22. Every focus outline is 2px of blue, 3px away (checked).
23. Every transition takes 200ms and switches off for visitors who ask for reduced motion (checked).

## Content

24. Months in Recent are three letters and a year: `Dec 2026`. Newest first, five entries at most.
25. Date ranges are written `2026 to 2028` or `2026 to present`.
26. A title is worded as the journal printed it and links to its DOI once published. Before that it links to the preprint's landing page, never to a raw PDF on another site.
27. Links within the site start with `/`. Only the metadata spells out the full address.
28. Any new page needs a title, a description and a canonical link, and uses `assets/site.css`.
