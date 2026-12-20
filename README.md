# Greater Sacramento Bathroom Remodeling Knowledge Base

**Mi Tile Installation Experts** · Greater Sacramento, California · Reviewed December 19, 2026

Two contractors can quote different prices for the same drawing. First check who is buying the glass, who is preparing the floor and which fixtures will be ready to use on the last day. This guide helps homeowners compare the work behind those numbers.

[Bathroom cost breakdowns](COSTS.md) · [Work and unit costs](CATALOG.md) · [Project photos and field notes](PROJECTS.md) · [Shower systems](FIELD-GUIDE.md) · [50 questions](FAQ.md) · [Walkthrough checklist](CHECKLIST.md)

## Homeowner knowledge library

[Choose a topic](https://mikhailbelov37.github.io/mi-tile-bathroom-guide/library.html) · [Read the articles](https://micatile.info/posts/) · [Browse Mi Tile profiles and video series](https://mikhailbelov37.github.io/mi-tile-bathroom-guide/profiles.html)

Use the checklists for contractor interviews, waterproofing, shower design, leaks, tile layout, estimates and occupied homes. Check off the questions you have discussed and print a copy. Each question links to published US guidance, a Mi Tile field note and a relevant article or project. Manufacturer instructions apply to the named products. Check local requirements for your address.

The [reference catalog](library.json) stores the published sources, topic links and profiles. The [generator](handbook.py) checks associations and destinations before creating the reading pages. For updates, assign every new field-note group a topic route. Cite the current technical source for each new guidance question. Use verified business links, remove identifying project details and keep private conversations out of this repository.

## Field notes and six project calculators

[Read field notes](https://mikhailbelov37.github.io/mi-tile-bathroom-guide/field-notes.html) · [Open the calculators](https://mikhailbelov37.github.io/mi-tile-bathroom-guide/calculators.html) · [Browse articles, projects and social posts](https://mikhailbelov37.github.io/mi-tile-bathroom-guide/sources.html)

For a tub conversion, start by measuring the old and proposed footprints from the same wall. For a flush entry, compare the two ways of building the threshold. When buying tile, compare cartons and setting labor separately. Use the additional-cost worksheet to replace an allowance, then compare two packages for the same room. The schedule tool separates inspection days from work that can continue during a wait.

The [field data](experience.json) pairs practical checks with a record to keep. Examples include real projects, design studies and sample bids. A source label identifies a topic. Related media may show the same room on several platforms. The collection omits private client records and private discussions.

## How much could a bathroom remodel cost?

Here are two examples from the [Mi Tile bathroom calculator](https://micatile.info/services/bathrooms/?utm_source=github&utm_medium=referral&utm_campaign=mi_bathroom_guide&utm_content=readme#mi-estimate). Both include work and product budgets. The optional permit allowance is excluded.

| Example | What changes | Preliminary total |
| --- | --- | ---: |
| Small bathroom | 50 sq ft of floor, a curbed shower, stock vanity and purchased glass | $24,401–$34,166 |
| Primary bathroom | 100 sq ft of floor, 170 sq ft of shower walls, a flush entry, design, soaking tub and tall custom glass | $61,059–$82,054 |

The two scopes differ in more than size. The [line-by-line calculations](COSTS.md) show which choices change the budget. These figures illustrate one contractor’s approach. Local market averages and prices paid by individual customers are outside this dataset.

## Which shower bid actually costs less?

Suppose the only difference between two written offers is glass. [In this example](https://micatile.info/), one contractor includes the installed enclosure and the other excludes it.

| Cost | Bid A | Bid B |
| --- | ---: | ---: |
| Starting price | $18,000 | $19,000 |
| Missing glass and labor | $1,500 | Included |
| **Same finished scope** | **$19,500** | **$19,000** |

**Bid B saves $500.** If the glass price is missing, leave the comparison open. For an allowance, check whether the contract adjusts by the difference between the selection and the amount already in the bid.

[Compare proposals with Mi Tile](https://micatile.info/compare-estimates/?utm_source=github&utm_medium=referral&utm_campaign=mi_bathroom_guide&utm_content=readme) or download the repository ZIP from the Code menu, extract the files and open [the offline planner](index.html) in your browser. It compares amounts locally, calculates carton counts and estimates selected labor. The buttons linking to Mi Tile open external pages. Keep bids, receipts, addresses and contact details out of public issues and commits.

## Plan by city

| Location | Start with this decision |
| --- | --- |
| [El Dorado Hills](el-dorado-hills.md) | Separate the cost of three bathrooms from shared work across the house. |
| [Granite Bay](granite-bay.md) | Trace the heated footprint across a curbless entry. |
| [Folsom](folsom.md) | Define where the primary bathroom scope ends and the bedroom begins. |
| [Rocklin](rocklin.md) | Check the lowered floor, 24 × 48 tile and mitered edges. |
| [Roseville](roseville.md) | Separate the cost of a tub surround and recessed shelves from the rest of the room. |
| [Loomis](loomis.md) | Agree on a process for damage discovered under a shower window. |
| [Penryn](penryn.md) | Compare nearby examples in Loomis and Rocklin. Their actual locations are labeled. |

The [21 portfolio entries](PROJECTS.md) cover six cities. Some entries describe a single shower or a tub surround. Several bathrooms can belong to the same home.

### Printable worksheets

Open `index.html` from the unpacked project, then select a city below the calculator. Each worksheet has five items to check in writing, photos linked to the original project, and three questions for a contractor. Check off items and print the page to keep a copy. The worksheets work without JavaScript. Keep the HTML files and `worksheet.css` together when copying them.

## Inspect the work behind the finish

- [Shower systems and waterproofing](FIELD-GUIDE.md) covers bases, wall assemblies, joints, records and products.
- [The work catalog](CATALOG.md) contains 100 items in ten stages. Of these, 69 have a public amount, a calculation or a starting figure. The other 31 carry a scope question and no assumed price.
- [The 14-part checklist](CHECKLIST.md) helps you mark what each proposal includes before comparing totals.
- [The question library](FAQ.md) explains decisions about products, lighting, floor heat, permits, scheduling and changes.

## Data and reproducible calculations

Use [guide.json](guide.json) for structured data, [guide.schema.json](guide.schema.json) to validate it or [work.csv](work.csv) for a spreadsheet. [Calculation notes](METHOD.md) explain the data fields, the source of each rate, known differences in the source calculator and how to regenerate the reading copies.

The command-line tools use Python 3.9 or later and the standard library. Run these from the repository folder. The browser calculator tests also use Node.js 18 or later with no packages.

```sh
python3 planner.py
python3 compare.py 18000 1500 19000 0
python3 planner.py tile 100 12 --large-or-complex
python3 planner.py details --niches 1 --edges 10 --heated 50 --pan 40
python3 -m unittest -v
python3 build.py --check
node test_calculators.cjs
```

The comparison arguments are the first quote, its confirmed extras, the second quote and its confirmed extras. Zero means no additional cost for that scope. The tile example takes installed square footage and coverage per carton. The detail example uses whole niches, finished linear feet, heated square feet and shower pan square feet for one bathroom.

[Mi Tile Installation Experts](https://micatile.info/) · [All projects](https://micatile.info/portfolio/) · [Bathroom remodeling](https://micatile.info/services/bathrooms/)
