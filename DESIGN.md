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
   | `--t-small` | 15px | Role line, journal line, Recent entries |
   | `--t-micro` | 14px | Dates, labels, captions, the authorship key |

3. Three weights (checked): 400 for text, 500 for headings and labels, 600 for links and your name in a citation.
4. Two line heights (checked): 1.6 for text, 1.5 for headings and labels.
5. Labels (Recent, Published, Under review, In preparation) share one style: mono, 14px, grey, sentence case.
6. No line of prose is wider than 62 characters.

## Layout

7. All spacing comes from the nine `--space` tokens (checked).
8. Text sits in one 40rem column. Recent, the logos and the figures share the 18rem column to its right. The menu ends on that column's right edge.
9. Funding and Background use the same 10rem date column, so their text starts on one line. Publications use 5rem, because they show only a year.
10. The layout changes only at 36, 48, 60 and 68rem (checked).

## Colour

11. All colours are tokens defined at the top of the file (checked). Text uses the three inks, and links use Heritage Blue.
12. Logos stay grey until hovered.

## Links and motion

13. Links are blue and semibold, except in the masthead, where they are regular weight.
14. Every text link gets lighter and underlined on hover. Icons only get lighter.
15. Every focus outline is 2px of blue, 3px away (checked).
16. Every transition takes 200ms and switches off for visitors who ask for reduced motion (checked).

## Content

17. Months in Recent are three letters and a year: `Dec 2026`. Newest first, five entries at most.
18. Date ranges are written `2026 to 2028` or `2026 to present`.
19. A title links to its DOI once published. Before that it links to the preprint's landing page, never to a raw PDF on another site.
20. Links within the site start with `/`. Only the metadata spells out the full address.
21. Any new page needs a title, a description and a canonical link, and uses `assets/site.css`.
