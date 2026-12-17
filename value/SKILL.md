---
name: value
description: Value any stock like a Wall Street analyst. Use whenever the user types "value" followed by a ticker (for example "value NVDA"), or asks what a stock is worth, for a DCF, an intrinsic value, or whether a stock is cheap or expensive. Pulls real financials from the connected data source, checks free cash flow, runs a three-scenario DCF, then reviews the moat, analyst views, risks and a historical example.
---

# Value a stock

Turn "value <TICKER>" into a full valuation in two parts: the numbers (free cash flow and a DCF), then the business check
(moat, analysts, risks, history). Work in this order and keep the answer short enough to read in two minutes.

## Rule zero: real data only

Every figure must come from a connected financial data source (a connector such as HelloQuant, Financial Modeling Prep,
or the SEC's EDGAR API). Never fill a number from memory or a web snippet. If no data connector is available, stop and
tell the user to add one under Connectors, then try again. Say which filing each key figure came from (10-Q or 10-K, and
the quarter).

If the connector is HelloQuant, use: `get_ticker_overview` (price, shares, P/E, analyst consensus), `run_sql` (quarterly
financials and analyst estimates; call `list_datasets` / `describe_datasets` first to find the views), and
`get_price_history`. Don't use `ask_helloquant`; do the analysis yourself.

## Step 1: What the company actually earns

Use free cash flow, not reported earnings.

- Free cash flow (FCF) = operating cash flow - capital expenditures, summed over the last four reported quarters (TTM).
- Also get TTM revenue, so you have the FCF margin (FCF / revenue).
- Compare TTM FCF with TTM net income in one line. If they differ by more than 20%, say why in plain words (big
  investment gains, one-time charges, heavy spending on buildings and equipment, stock pay).

## Step 2: What it's worth (DCF, three scenarios)

Gather these inputs from the data source:

- TTM revenue and TTM FCF
- Analyst consensus revenue for each of the next fiscal years available (up to 5), starting with the current fiscal year
- Cash and short-term investments, total debt, diluted shares outstanding, current share price

Then run the bundled calculator, which applies the method below the same way every time:

```bash
python3 scripts/dcf.py --revenue <TTM rev> --fcf <TTM FCF> --consensus <FY1 rev> <FY2 rev> ... \
  --cash <cash + ST investments> --debt <total debt> --shares <diluted shares> --price <price>
```

(All money in the same unit, for example billions; shares in the same unit, for example billions of shares.)

Method (only change it if the user asks, for example "use a more cautious growth rate" or "use a 12% discount rate";
the calculator takes `--discount`, `--terminal` and `--margin` flags):

- 10-year forecast. Free cash flow = revenue x FCF margin, with the margin held at the TTM FCF margin.
- **Best case: analysts' forecasts.** Revenue follows the consensus estimates; after the last estimate, growth fades
  in a straight line to 3% by year 10.
- **Target: half as fast as analysts expect.** Every consensus growth rate after this fiscal year is halved, then fades
  the same way.
- **Worst case: sales stop growing after this year.** Revenue reaches this fiscal year's consensus and stays flat
  forever (0% terminal growth).
- Discount rate 10%. Terminal value = Gordon growth on year-10 FCF (3%, or 0% in the worst case).
- Value per share = (present value of FCF + terminal value + cash - debt) / diluted shares.
- The calculator also solves for the steady growth rate the current price implies.

Show a small table: scenario, the growth it assumes, value per share, upside or downside vs today's price.

## Step 3: The business check

The DCF only knows growth rates. Check the business behind them:

1. **Moat.** Gross margin for each of the last three fiscal years (and the latest quarter). Sustained gross margins
   above about 60% usually mean customers have no real alternative. Note any quarter that broke the trend and why.
   Add one more sign of the moat if the data shows it (market share, return on capital, switching costs).
2. **What analysts think.** Rating split (buy / hold / sell), number of analysts, and the average price target vs today.
3. **Risks to the growth rate.** The two or three biggest, from the latest earnings call, filing risk factors, or news
   the connector provides. Each one: what happens and which scenario it pushes toward.
4. **A historical example.** One company that was in a similar spot (leader of a boom, similar run-up, similar margins)
   and how it played out. Compare the valuation then and now (P/E) so the user sees whether the setup really matches.

## Answer format

```
## <Company> (<TICKER>): $<price>, <date>

**1. What it earns**: TTM free cash flow $X (from the <quarter> 10-Q), FCF margin X%. <one line vs net income>

**2. What it's worth**
| Scenario | Growth assumed | Value / share | vs today |
| Worst: sales stop growing | ... | ... | ... |
| Target: half of analyst growth | ... | ... | ... |
| Best: analyst forecasts | ... | ... | ... |
The price implies about X% a year of growth.

**3. The business**
- Moat: ...
- Analysts: ...
- Risks: ...
- History: ...

**Bottom line**: two sentences on where the price sits between the scenarios and what has to go right or wrong.
```

End with: "Ask me to change any assumption (growth, margin, discount rate) or dig into any part." Add one line saying this
is an estimate for research, not financial advice.
