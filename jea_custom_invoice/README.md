# JEA Custom Invoice Layout (Odoo 19)

Custom module that adds the extra fields from the JEA Design Services
invoice and a matching PDF report.

## What it adds

**On `account.move` (Customer Invoice form):**
- `Job #` — e.g. `24-0926`
- `TRN` — defaults to `Under Regn`, overwrite once the real TRN is issued
- `Order Reference` — e.g. `Agreed contract dt 21.10.2024`
- `Project` — e.g. `Design Service Charges for Dubai South`
- `Payment Schedule` — free text, e.g. `25% Signing Fee, 25% Design Phase 1, ...`

**On invoice lines (`account.move.line`):**
- `Claim %` — the percentage of the milestone being billed (25, 20, 15 ...)

**On `res.company` (Settings > Companies):**
- `Invoice Stamp/Seal` — the round stamp image printed above the company
  name at the bottom of the invoice.

**New report:** *JEA Invoice*, available from the Print menu on any
customer invoice. It reproduces the original layout: header, Bill
To / INV#-DATE-JOB#-TRN block, Order Ref / Payment / Project table,
line table with SI# / DESCRIPTION / CLAIM / QTY / RATE / VALUE /
VAT RATE / VAT AMT / TOTAL VALUE, grand total row, amount in words,
stamp + company name, and a bank payment-information footer built
from the company's bank accounts (Contacts > your company > Accounting
tab > Bank Accounts).

## Install

1. Copy the `jea_custom_invoice` folder into your Odoo 19 `addons` path
   (or a custom addons repo already on the addons path).
2. Restart the Odoo service.
3. Activate developer mode, go to **Apps**, click **Update Apps List**.
4. Search for "JEA Custom Invoice Layout" and click **Install**.

## Setting the data on an invoice

Open any customer invoice — the new fields (Job #, TRN, Order Ref,
Project, Payment Schedule) appear near the invoice date. On each
invoice line, show the **Claim %** column via the list's column
picker (the sliders icon on the top-right of the line table) if it
isn't visible by default, and enter the percentage.

Company logo: **Settings > General Settings > Companies** (used in
the report header). Stamp image: same screen, new **Invoice
Stamp/Seal** field. Bank accounts for the footer: open the company's
contact record and add one or more bank accounts under the
**Accounting** tab.

## Making this the default invoice report

By default, both the standard Odoo invoice report and *JEA Invoice*
appear in the Print menu. To make *JEA Invoice* the one that fires
when the user clicks the main **Print** button:

1. Enable developer mode.
2. Go to **Settings > Technical > Reports**.
3. Open the standard report named "Invoices" (`account.account_invoices`).
4. Either archive it, or lower its priority relative to the JEA
   report so the JEA one is picked as default — the simplest and
   safest route is to just archive the stock report and leave *JEA
   Invoice* as the sole Print action bound to invoices.

## Notes / things to double check before go-live

- The VAT AMT column is derived as `price_total - price_subtotal`
  per line; if you use price-included taxes this may need adjusting.
- `amount_to_text` uses Odoo's built-in number-to-words conversion for
  the invoice currency — confirm the AED wording matches what your
  accounting team expects.
- The IBAN in the footer is pulled from `acc_number` on each bank
  account attached to the company's contact — enter the IBAN there
  (Odoo doesn't have a separate IBAN field; the account number field
  itself accepts IBAN format and Odoo auto-detects/validates it).
