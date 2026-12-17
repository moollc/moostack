---
name: invoice-layout-design
description: >-
  Use before designing or changing any invoice, receipt, estimate,
  statement, financial table or totals block (screen, print or PDF) and
  before signing off on a screenshot of one.
---

# Invoice and financial document layout

Works with: any agent that builds documents or screens and can render a PDF.

Money layouts have long-settled conventions from accounting, typesetting and billing tools like Stripe, Xero, FreshBooks and Wave. Follow them. Getting creative with how figures are laid out is a bug, not a style choice. A client should be able to read the amount due and the due date in under 3 seconds.

## Rules

- Run section 3 on every invoice screenshot or PDF before the user sees it.
- In an existing invoicing app or ledger, never change the established layout on your own; write layout ideas down for the owner to decide.

## Prerequisites

The document rendered on screen and as a PDF (for example headless Chrome `Page.printToPDF`) so both can be checked.

## How to use

1. Apply sections 1 and 2 while designing.
2. Render screen and PDF.
3. Run the section 3 checklist.
4. Check section 4.
5. Show the user the fixed render.

## 1. Core rules for money and tables

### Alignment

- **Right-align every amount column**: Qty, Unit price, Rate, Tax, Amount and every figure in the totals block. Never left-align or center money.
- **Align headers the same way as their data.** A numeric header sits right-aligned over its numbers. Text headers are left-aligned.
- **Left-align text**: descriptions, names, dates, invoice and PO numbers, phone numbers, ids. They are read, not added up.
- **One right edge for money.** Line amounts, Subtotal, Tax, Discount, Total and Amount due all end on the same x-position. The totals block lines up under the Amount column, not floating with its own padding.
- **Labels in the totals block** sit in a fixed label column directly beside the amounts. Never put the label at the far left of the page with the figure at the far right; the eye loses the row.
- Center only small icons and checkboxes that are all the same width.
- In CSS: `text-align: right` (or `end`) on both `th` and `td` of numeric columns. Put padding on the cell, not on the number, so edges stay identical.

### Numerals

- **Tabular lining figures** for every number in a column or stack: `font-variant-numeric: tabular-nums lining-nums;`. Proportional figures make equal-length numbers different widths and break the right edge.
- Test: a row of `0000` above a row of `1111` should be the same width. If not, change the font or turn on `tnum`.
- Never use old-style (descending) figures in tables or next to all-caps text.

### Decimals and precision

- **Same number of decimal places everywhere in a document** (normally the currency's minor unit: 2 for USD, EUR or JMD, 0 for JPY). Write `$500.00`, not `$500` beside `$12.50`.
- With equal decimals, tabular figures and right alignment, the decimal points line up for free. Only reach for true decimal alignment if precision varies, for example in quantities like `1.5 h`.
- Use thousands separators on every amount at or above 1,000.
- Do rounding once, in code, in minor units (integer cents). The displayed line items must add up exactly to the displayed subtotal.
- Format with `Intl.NumberFormat(locale, { style: 'currency', currency })` and one shared formatter. Never concatenate strings by hand.

### Currency

- **One currency per document.** Say it once, clearly: in the header or the Amount column header ("Amount (USD)"), and on the Total row.
- Use the symbol on the Total and Amount due. Inside line items, either put the symbol on every amount or on none. Never mix the two.
- Symbols like `$` are ambiguous. Show the ISO code at least once whenever the client could be abroad, or when the symbol is shared by several currencies (`currencyDisplay: 'code'`, or "Total due (USD)").
- Follow the locale for symbol position and separators (`€1.234,56` vs `$1,234.56`). Don't hand-roll this.

### Negatives, credits, discounts, payments

- Negative amounts must be **unmistakable** and still read correctly in grayscale print. Use a minus sign (−, U+2212, or the locale default) or accounting parentheses `($50.00)` (`currencySign: 'accounting'`). Pick one style per document.
- Red may be added on screen, but never as the only signal.
- Discounts, deposits, payments received and credit notes appear as negative rows, with labels that say what they are: "Discount (10%)", "Payment received 12 Oct", "Credit note CN-004".
- With parentheses, keep the digits aligned: give positive cells a trailing space the width of ")" (for example `padding-right: 0.6ch`) so the closing parenthesis hangs past the edge.

### Totals hierarchy (top to bottom)

1. Line items
2. **Subtotal**
3. Adjustments: discounts, then tax lines (show the rate and name, for example "VAT 15%" or "Sales tax 8%"), shipping and fees
4. **Total**
5. Payments and credits (negative)
6. **Amount due / Balance due**, the most prominent figure on the page

Rules:

- Mark subtotals with a thin rule above them. Mark the final figure with a stronger rule (2 px, or a double rule in print style) and extra space above.
- **Amount due** gets the largest size and heaviest weight of any number on the page, plus its own label. It may also be repeated in the header summary next to the due date.
- If nothing has been paid, Total is Amount due. Don't show two identical bold lines; drop one or demote it.
- Intermediate rows stay at body size and regular weight.

### Grids, rules and whitespace

- Start with no borders. Add only horizontal rules, and only where they help: under the header row, above subtotal, above total. Cut vertical lines and full cell grids.
- Use cell padding, not lines, to separate rows.
- Give columns fixed widths: Description is flexible; number columns are sized to their widest realistic value, for example `9,999,999.00`.
- Size the totals block to match the numeric columns (usually Rate plus Amount), anchored to the right edge.
- Use a single spacing scale (4 or 8 px based).

### Type scale

- About 4 sizes at most: document title or amount due (about 20 to 28 px), section labels (about 12 to 13 px, muted), body and table (about 13 to 15 px, or 9 to 11 pt print), fine print (about 11 to 12 px, 8 pt print minimum).
- One typeface family. A second one only for the logo or brand.
- Show hierarchy with weight and color before size. Labels are muted and values are full contrast.

### Document structure (what clients expect)

- Top: seller identity and logo (left), document type plus number, issue date and due date (right or top block).
- Then "Bill to" (and "Ship to" if needed), side by side on desktop and print, stacked on mobile.
- Then the line items table: Description | Qty | Unit price | Amount, with optional Tax or Date columns.
- Then the totals block, bottom right.
- Then payment instructions or a pay link, terms, notes and a footer with tax id and legal text.
- Due date: show a concrete date ("Due 16 Nov 2026"), with "Net 30" as extra context only.

### Print and PDF

- Support A4 (210×297 mm) and US Letter (8.5×11 in). Design for the narrower width (A4) and the shorter height (Letter).
- Margins about 15 to 20 mm on every side. Use `@page { size: A4; margin: 18mm; }` plus a Letter variant.
- Use pt or mm in print CSS. Avoid viewport units, fixed overlays, shadows, transparency and background fills that matter (browsers drop backgrounds by default).
- `thead { display: table-header-group }` so header rows repeat on later pages. `tr { break-inside: avoid }`. Keep the totals block together with at least the last line item.
- Hide app chrome (nav, buttons, toasts) with `@media print`.
- Black text on white. The document must still work printed in grayscale.
- Show page numbers ("Page 1 of 2") and the document number on every page of multi-page documents.

### Mobile (on-screen invoice)

- Don't squeeze a 5-column table into 360 px. Below about 600 px, collapse each line into a block: description on top, `qty × rate` muted on the left, amount bold on the right. Amounts still share one right edge.
- The totals block becomes full-width, but labels and values stay as pairs in one row with values right-aligned.
- Never let horizontal scroll hide the Amount column.

### Accessibility

- Text contrast at least 4.5:1 (WCAG 2.2 AA), and at least 3:1 for large text and for meaningful rules or borders. Muted labels still pass 4.5:1. Light gray (#999 on white) fails.
- Use a real `<table>` with `<th scope="col">` (and `scope="row"` for totals labels), plus a `<caption>` or aria-label.
- Never use color alone to show status (paid, overdue) or negatives.

## 2. General layout principles (as checks)

- **Alignment lines:** count the distinct left and right edges. Every element sits on one of about 2 to 4 shared lines. Any edge off by 1 to 8 px is a defect.
- **Proximity:** the gap inside a group is smaller than the gap between groups. A label is closer to its own value than to anything else.
- **Hierarchy:** squint. The order you notice things should be Amount due, then due date, then client and document number, then everything else.
- **Consistency:** same date format, same currency format, same label wording ("Amount due", not "Balance" in one place and "Total owing" in another).
- **Contrast:** at most two text colors (primary and muted) plus one accent, used for one thing.
- **Restraint:** no decorative boxes, gradients or shadows on a document that will be printed.

## 3. Verification: pre-ship visual review (run on every screenshot)

Look at the actual rendered pixels, not the code. Zoom in on the totals block.

- [ ] Do all amounts (line items plus totals) end on one right edge?
- [ ] Are numeric headers right-aligned over their columns?
- [ ] Is anything money-related left-aligned or centered? If so, it fails.
- [ ] Are tabular figures on?
- [ ] Same decimals, same currency format and same symbol policy everywhere?
- [ ] Is the currency stated unambiguously?
- [ ] Do the line items add up exactly to the subtotal? Subtotal plus adjustments to the total? Total minus payments to the amount due? Check the arithmetic.
- [ ] Are negatives obvious without color?
- [ ] Is Amount due the most prominent figure, with a clear label and the due date near it?
- [ ] No duplicate bold totals, and rule weight follows subtotal < total?
- [ ] Is each label in the totals block close to its value?
- [ ] Are the gaps between rows even and on the spacing scale?
- [ ] No text clipped or overflowing (test a long description, a 9-digit amount and a long client name)?
- [ ] Mobile width (about 375 px): still readable, no hidden Amount column?
- [ ] PDF on A4 and Letter: margins, page breaks, header repeat, totals not orphaned, app chrome hidden?
- [ ] Does contrast pass for muted text?
- [ ] Would this look out of place next to a Stripe or Xero invoice? If yes, find out why and fix it.
- [ ] Edge states: zero line items, zero tax, 100% discount, a partial payment, a fully paid invoice.

## 4. Common mistakes to avoid

- Money left-aligned, or totals using `justify-content: space-between` across the full width so labels and figures sit far apart.
- A totals block with its own padding, so its right edge doesn't match the Amount column.
- `$500` next to `$12.50`, or symbols on some rows and not others.
- Proportional figures in a column, so digits wobble.
- Red as the only sign of a negative, or a hyphen too small to see.
- Total and Amount due both bold and identical.
- Everything bold, so nothing stands out. Or the business name bigger than the amount due.
- Grid borders on every cell. Zebra stripes on a 3-line invoice.
- Light-gray labels that fail contrast.
- Tax shown without its rate or name.
- "Net 30" with no actual due date.
- Formatting numbers by hand (`'$' + n.toFixed(2)`), which breaks other locales and negatives.
- Designing only for desktop and never opening the print preview.

## 5. Sources

- Butterick, Practical Typography: Tables: https://practicaltypography.com/tables.html
- Butterick: Alternate figures: https://practicaltypography.com/alternate-figures.html
- GOV.UK Design System: Table: https://design-system.service.gov.uk/components/table/
- Material Design: Data tables: https://m2.material.io/components/data-tables
- MDN: font-variant-numeric: https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric
- MDN: Intl.NumberFormat: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat/NumberFormat
- Stripe docs: Customize invoices: https://docs.stripe.com/invoicing/customize
- FreshBooks: Invoice design: https://www.freshbooks.com/hub/invoicing/design-an-invoice
- Refactoring UI: https://refactoringui.com/
- Edward Tufte, The Visual Display of Quantitative Information: https://www.edwardtufte.com/
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Maersk Design System: Table: https://designsystem.maersk.com/components/table/
- Elastic UI: Table layout guidelines: https://eui.elastic.co/docs/components/tables/layout-guidelines/
- Stripe: Creating an invoice, explained: https://stripe.com/resources/more/creating-an-invoice-explained
- Accounting presentation conventions: the Penn State ACCTG 211 open textbook (psu.pb.unizin.org/acctg211) and Financial Edge Training (fe.training)

## After

Show the user the final render and list what the review changed.
