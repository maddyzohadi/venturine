# Calculation formulas

These formulas describe the Venturine calculator engine, version 0.2.1. They are here so the arithmetic can be shown. A figure worked out from this page is a **manual calculation, not engine-validated**.

The engine uses exact decimal arithmetic. It rejects inputs that break its rules, rounds break-even up to whole units, rounds other displayed amounts as described below, and, for a forecast, prints a receipt. Applying this page does not do those things. A model or a spreadsheet can round differently, drop a constraint, or double-count a cost. If this page and the engine disagree, the engine in the full plugin is the reference.

Engine-validated figures require the full Venturine plugin, installed from the repository root at https://github.com/maddyzohadi/venturine. This directory edition does not include those programs. When a full-plugin result is available, report it as printed. Do not recompute it and call the recomputation the engine result. When it is not available, show the formula, the inputs, and the steps, and use the manual label. In a handoff, set `engine_validated` to false, set `method` to "manual calculation, not engine-validated", and leave out `engine_version` and `receipt`. Do not invent a receipt fingerprint.

## Inputs the engine accepts

Each numeric input is a plain number written with ASCII digits, with an optional sign, decimal point, and exponent. No thousands separators and no spaces. At most 64 characters. Absolute value at most 1,000,000,000,000. A nonzero input must be at least 0.000000001 in absolute value. Boolean values, blank text, and non-finite values are rejected.

Say that an input is outside the engine's supported range instead of printing a huge number as if the engine had accepted it.

## Display

The engine calculates in exact decimals and rounds only for display.

- Zero is shown as 0.00.
- A magnitude below 1 is rounded half-up to 4 significant digits, then trailing zeros are removed.
- Any other value is rounded half-up to two decimal places (the nearest hundredth, ties away from zero).
- A whole-unit break-even count is an exact integer, not a rounded decimal.

Do not feed a displayed value back into another step when an unrounded value was printed. Rounding can change a whole-unit answer by one. This edition cannot print the engine's unrounded field. Say so when a later step needs it.

## Cost categories

Each cost is counted once.

- **COGS:** the direct cost of the goods or services sold.
- **Variable operating costs:** other costs that scale with volume, such as payment fees, support, and fulfilment, and that are not already in COGS.
- **Acquisition:** the total customer-acquisition spend for the period, whether it is a budget or a per-customer cost times new customers.
- **Fixed operating costs:** recurring costs that do not scale with volume, excluding acquisition.

A fixed acquisition budget is either an acquisition cost or a per-customer acquisition cost, never both, and it is never also inside fixed operating costs.

## Unit-economics operations

### Revenue

Revenue = units × price per unit. Units and price are zero or positive.

Illustration produced by the full plugin's calculator, engine 0.2.1, and copied here for comparison. This folder cannot regenerate it. Inputs 100 and 29.99. Displayed result 2999.00.

### Gross margin

Only when revenue is positive. COGS is zero or positive.

Gross profit = revenue − COGS.

Gross margin percent = gross profit / revenue × 100.

### Contribution margin

Contribution per unit = price − variable cost per unit. Both inputs are zero or positive. Variable cost per unit includes COGS and variable operating cost per unit, and does not include acquisition.

Illustration from the same engine and version. Inputs 75 and 25. Displayed result 50.00.

### Customer acquisition cost

CAC = eligible acquisition spend / new customers. Spend is zero or positive. New customers must be positive. State the period and which costs were included.

### Operating break-even

Excludes acquisition. Contribution per unit must be positive. Otherwise break-even is not reachable at those inputs.

Break-even units = the smallest whole number greater than or equal to fixed costs / contribution per unit.

The engine rejects a result above 1,000,000,000,000,000,000 units.

Illustration from the same engine and version. Fixed costs 1000, price 75, variable cost 25. Result 20. Acquisition is not included. The engine warns that this is operating break-even only.

### Loaded break-even

Includes a per-customer acquisition cost. Assumes each customer buys exactly one unit. Fixed costs must exclude acquisition.

Loaded contribution per unit = price − variable cost per unit − CAC per customer.

Loaded break-even units = the smallest whole number greater than or equal to fixed costs / loaded contribution, and only when loaded contribution is positive.

If loaded contribution is zero or negative, say that break-even is not reachable on a single purchase and that viability depends on repeat purchases or retention. Do not invent repeat or churn data.

### Operating profit

Operating profit = revenue − COGS − variable operating costs − acquisition − fixed operating costs.

All five inputs are required and are zero or positive. Pass zero for an empty category. The categories are mutually exclusive.

Operating margin percent = operating profit / revenue × 100, only when revenue is positive. When revenue is zero, the margin is not defined.

This profit excludes taxes, interest, capital expenditures, and owner compensation unless owner compensation was entered as a fixed operating cost. Do not call it profit after tax.

### Cash runway

Static runway in months = available unrestricted cash / monthly net cash burn. Cash is zero or positive. Burn must be positive. Zero cash is zero months. This is not a monthly cash-flow forecast.

### Subscription lifetime value

LTV = monthly contribution per customer / monthly churn rate.

Churn is a fraction greater than 0 and at most 1, for example 0.05 for 5 percent. Contribution is zero or positive. The formula assumes stable contribution and churn. Do not calculate LTV from invented churn.

## Monthly forecast

Eight inputs, in this order: starting cash, months, starting units, monthly unit growth, price, variable cost, fixed costs, acquisition spend.

Starting cash, starting units, price, variable cost, fixed costs, and acquisition spend are zero or positive. Months is a whole number from 1 to 120. Monthly unit growth is a fraction from −0.99 to 1, for example 0.03 for 3 percent. Fixed costs exclude acquisition. Acquisition spend is the total for the month and is counted once.

Month 1 sells the starting units. Each later month multiplies units by one plus the growth rate. For every month:

- Revenue = units × price.
- Variable costs = units × variable cost.
- Operating profit = revenue − variable costs − acquisition spend − fixed costs.
- Ending cash = opening cash + operating profit. Month 1 opens at starting cash.

The summary is total revenue, total operating profit, ending cash, the lowest ending cash and its month, the first month ending cash goes below zero, runway, and the first month whose operating profit is zero or positive.

Runway, only in the month cash first goes below zero, is the number of whole months before that month plus the share of the month the cash lasts. That share is the month's opening cash divided by the month's outflow (the operating loss, as a positive amount). If cash never goes below zero inside the horizon, runway is blank.

The engine rejects a forecast result whose absolute value is above 1,000,000,000,000,000,000,000,000.

Assumptions the engine attaches to every forecast receipt:

- Revenue is received as cash in the month it is earned.
- Units start at the first-month figure and then change by the growth rate. Growth is an input. It is not a result of acquisition spending.
- Price, variable cost, fixed costs, and acquisition spending are the same every month.
- Net cash flow in a month equals operating profit.
- Cash may go below zero so a funding gap is visible. No new funding is assumed.

Left out: taxes, interest and other financing, capital expenditures, working capital and payment timing, seasonality, refunds and chargebacks, and owner pay unless it is inside fixed costs.

A manual forecast uses the same steps and states these assumptions. It has no receipt.

### Scenario comparison

Two to five scenarios. Each has the eight inputs. Every scenario uses the same number of months. A scenario name is lowercase letters, digits, hyphens, or underscores, starts with a letter, and is at most 30 characters. Names are unique.

Report which inputs differ, each scenario's summary, the difference in ending cash and total operating profit from the first scenario, and the scenarios ordered by ending cash from highest to lowest, with the name as a tiebreak. Do not assign probabilities and do not call a scenario expected.

### Sensitivity

Move one input at a time down and up by each chosen percentage. Every other input stays at its base value. The horizon is not varied. Each percentage is greater than 0 and at most 100, and the percentages differ. One to five percentages.

A new value is the base value times one plus or minus the percentage divided by 100. An input whose base value is 0 does not move, and the note should say so. A change that would make an input invalid is not a result. Say it is invalid.

For each move, report ending cash, total operating profit, minimum cash, the cash-out month, runway, and the break-even month, plus the change in ending cash and total operating profit from the base. Rank inputs by the largest absolute change in ending cash.

### Price comparison

Inputs, in order: variable cost, fixed costs, CAC per customer, expected units, then one to eight candidate prices. Amounts are zero or positive.

Expected units are the same at every price. The model does not say how demand responds to price. Each customer buys one unit, so CAC is charged once per unit. Fixed costs exclude acquisition.

For a price P, variable cost V, and CAC C:

- Contribution per unit = P − V.
- Contribution margin percent = contribution / P × 100 when P is positive.
- Loaded contribution per unit = P − V − C.
- Break-even units excluding acquisition use contribution, and only when contribution is positive.
- Break-even units including acquisition use loaded contribution, and only when loaded contribution is positive.
- Revenue at the expected volume = expected units × P.
- Operating profit at the expected volume = expected units × loaded contribution − fixed costs.
- Units needed to match the first price's profit: take the first price's expected-volume contribution (expected units × its loaded contribution). If that amount is negative, use zero. Divide by this price's loaded contribution and round up to whole units, and only when loaded contribution is positive. Otherwise the volume is not defined. This is a volume tradeoff, not a demand forecast.

### Channel comparison

Inputs: a monthly budget, a contribution per customer, and one to six channels. Each channel has a name, a test spend, and a test customer count. The customer count is a whole number the founder reports, zero or positive. Spend and the budget and contribution are zero or positive. Names follow the scenario-name rule and are unique.

For each channel, CAC = test spend / test customers when the customer count is positive. When the count is zero, CAC is undefined. When CAC is positive, customers at the full budget = budget / CAC, and net contribution if the whole budget went to that channel = those customers × contribution per customer − budget. When CAC is zero, the budget does not limit the customer count, and the real cost is time or tools that were not in the test spend.

First-purchase margin = contribution per customer − CAC. The first purchase recovers CAC when that margin is zero or positive.

Order channels that have a CAC by CAC, lowest first, then by name. Do not recommend a channel and do not split the budget. A CAC from a small test may not hold at a larger budget. Attribution is whatever the founder assigned, and it is not checked.

Left out: time, tools, and creative beyond the test spend; attribution error and overlap; CAC changing as spend grows; repeat purchases; taxes and payment fees.

## Receipts

A forecast receipt from the full plugin has a fingerprint, the operation, the model name `venturine-forecast/v1`, engine version 0.2.1, the inputs exactly as given, and the assumptions and exclusions. The fingerprint is the SHA-256 of a canonical record of the operation, model, engine version, and inputs. The same inputs always produce the same fingerprint. A receipt shows that a result can be reproduced from stated inputs. It does not show that the inputs are true.

This edition must not invent a fingerprint, a model stamp, or an engine version. Those fields are present only when the full plugin printed them.

## What a manual figure must say

1. The formula from this page.
2. Every input, with its evidence label from [the shared vocabulary](evidence-terminology.md).
3. The arithmetic, including any rounding, and that the rounding may differ from the engine.
4. The label **manual calculation, not engine-validated**.
5. One sentence that installing the full plugin and re-running would replace the figure with an engine result.

A correct manual calculation does not verify its inputs. Founder-provided numbers stay founder-provided. Missing numbers stay unknown. Do not invent a churn rate, a conversion rate, a CAC, or a benchmark to fill a blank.
