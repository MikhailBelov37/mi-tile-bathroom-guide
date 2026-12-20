# How to read and reproduce the data

**Edition 1.1.0** · Reviewed December 19, 2026 · Greater Sacramento, California

## Source and scope

The public [Mi Tile bathroom planner](https://micatile.info/services/bathrooms/#mi-estimate) supplies the two example budgets and most prices. Open the small or master bathroom example, expand the total and check the labor, product and custom glass sections. The primary bathroom in this guide corresponds to the master example. Some rates appear only after opening the detailed estimate or selecting a surface. The [assessment page](https://micatile.info/services/consultation/) supplies the two visit options.

**A discrepancy to keep in view.** The combined wall preparation selector showed a top rate of $18.50 per sq ft. The itemized samples showed $10 for panels and $8 for waterproofing at the upper end. This edition uses the two itemized lines W055 and W056. Their sum reproduces both published totals. Confirm the applicable price before using it for a real project.

Each portfolio source identifies the project and the city. Related checks and homeowner questions are editorial prompts. Their presence does not mean the listed task was billed at the home. Penryn uses the [public service area](https://www.houzz.com/professionals/tile-and-stone/mi-tile-installation-experts-pfvwus-pf~348638533) and references nearby work with the original city retained.

## Calculation rules

- **Installation and purchases** use different quantities. For one finish product, multiply installed area by 1.20 for standard tile or 1.25 for large format or complex layouts. Round the result up to whole cartons after dividing by coverage. The samples use the target area before carton rounding because no carton sizes were specified.
- **Pan setting** uses a $600 minimum for the first 15 sq ft and $40 per additional sq ft for one pan. Zero omits this detail. Custom cuts need a separate price.
- **Grout and silicone** in the two sample bathrooms each use a quantity of the larger of one or installed area divided by 200. The standard rates are $300 and $100. Epoxy is an alternative at three times standard grouting labor. Actual joint lengths, products and conditions require review.
- **Heating** uses $12–$20 per heated square foot plus $1,500 for one thermostat and testing stage. The live example input starts at 30 sq ft. The standalone detail tool computes the area entered, so confirm minimums for small jobs. Heating preparation replaces ordinary preparation on that portion of the floor. Equipment and additional circuits need their own budget.
- **Comparison** in the workbook adds required exclusions to each starting bid, then applies the selected product amount minus its included allowance when the terms permit that adjustment. Enter a selection only for a corresponding allowance. The four-value command-line version accepts the base and confirmed extras for each bid. Unknown costs leave a comparison unresolved.
- **Products and packages** are counted once. In the primary case, custom glass includes labor and the product. In the small case, the purchased glass and setting labor are two distinct inputs. Confirm actual supplier prices, delivery, taxes, access, product compatibility and any additional work. A provisional permit allowance is independent of the actual fees for a specific address.

## Data dictionary

[guide.json](guide.json) is the source of the generated pages. Prices are in USD. Stable identifiers connect project records, city guides, questions and checks. Source URLs preserve the original web location.

| Field | Interpretation |
| --- | --- |
| reviewed, version | Review date and edition. These are separate from the project construction dates. |
| work_items | W001–W100 with category, unit, scope note, source and an optional price object. |
| usd | Null requires a discussion. A missing high value on a priced row means the low value is a starting price. Equal endpoints mean a single planning figure. |
| usd.basis | Published covers options and itemized example rates. Derived is calculated from a published multiplier. Allowance is a provisional budget. Starting has no upper estimate. |
| scenarios | Quantities keyed by work code for labor and packages, example product budgets, purchase inputs and expected totals. Quantity uses the listed unit or the scaling rule above. |
| projects | Public portfolio entries, each with city, type, scope, discussion question, suggested checks and photo source. |
| areas | Seven local guides. The examples field distinguishes local projects from nearby references. |
| faq | Q01–Q50 with topic, question, answer and supporting page. |
| planning_items_usd, example | Three calculator details and the illustrative glass comparison retained from the first edition. Count the heating setup once only if selected. |
| tile_order | Published extras for purchases. Actual order quantities depend on product packaging and layout. |

The exported [CSV](work.csv) has blank amount cells for unpriced scope. For a starting price only the upper amount is blank. Do not treat blanks as free work.

## Updating this edition

Review changes against the public calculator and project pages. Update the JSON, source links and review date. Keep client records, private proposals and purchase receipts outside this repository. Changes to samples require corresponding verified totals and updated tests. Review the introduction, table counts and written examples as well.

```sh
python3 build.py
python3 -m unittest -v
python3 build.py --check
```

The city worksheets are static HTML. The worksheet checkboxes can be printed. Links from worksheet files use the same campaign with a worksheet label, so the label identifies the document rather than proving where it was opened. Rebuild the seven worksheets, their directory and sitemap with the same command as the calculator. For a different project address, change BASE and REPO in locality.py and review the live link in README before publishing.

The static workbook reads embedded data locally. It uses no cookies, remote libraries, external fonts or network requests to make calculations. Selected links identify the guide as the referral source for Mi Tile. Amounts entered in the workbook stay out of those links. A separate external form opens only when a reader chooses the comparison service.

[Guide](README.md) · [Budgets](COSTS.md) · [Scope catalog](CATALOG.md)
