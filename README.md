# value

A free Claude skill that values a stock in about two minutes.

## What it does

Type "value" and a ticker. Claude pulls the company's real financials from your data connector and works out what it actually earns as free cash flow (operating cash flow minus capital spending over the last four quarters). It then runs a three-scenario discounted cash flow (DCF) model, worst case, target and best case, to get a value per share and compare it with today's price. Last, it checks the business behind the numbers: the moat (gross margins and other signs), what analysts think, the biggest risks to the growth rate, and a historical company that was in a similar spot.

## What you need

- Claude with plugins/skills enabled.
- A financial data connector. The skill was built with HelloQuant (https://helloquant.ai), but it works with any data provider that gives you company financials, analyst estimates and prices.

The skill will not make up numbers. If no data connector is available, it stops and asks you to add one.

## Install

1. Download `value.zip` from the [latest release](../../releases/latest).
2. In Claude, go to Settings, then Plugins, and upload `value.zip`.
3. Connect a data source under Connectors.

## Use

Type `value` and a ticker, for example:

```
value NVDA
```

You get what the company earns, a small table with the three scenarios, the business check and a two-sentence bottom line. Then ask follow-ups, like "use a more cautious growth rate", "use a 12% discount rate", or "dig into the risks".

## How the DCF works

The math runs in a small Python script (`value/scripts/dcf.py`, standard library only) so it is done the same way every time.

- Inputs: trailing twelve month (TTM) revenue and free cash flow, analyst consensus revenue for up to five fiscal years starting with the current one, cash and short-term investments, total debt, diluted shares and the current price.
- It forecasts 10 years. Free cash flow each year is revenue times the FCF margin, and the margin is held at the TTM FCF margin.
- **Best case (analyst forecasts):** revenue follows the consensus estimates. After the last estimate, growth fades in a straight line to 3% by year 10.
- **Target (half of analyst growth):** this fiscal year uses the consensus, and every consensus growth rate after that is cut in half, then fades to 3% the same way.
- **Worst case (sales stop growing):** revenue reaches this fiscal year's consensus and then stays flat, with 0% terminal growth.
- Cash flows are discounted at 10% a year.
- Terminal value uses the Gordon growth formula on year-10 free cash flow (3% growth, or 0% in the worst case).
- Value per share = (present value of the 10 years of FCF + terminal value + cash - debt) / diluted shares.
- It also solves for the steady growth rate that today's price implies.

You can run the script on its own:

```bash
python3 value/scripts/dcf.py --revenue 361.7 --fcf 148.7 --consensus 423 727 933 1080 1150 \
  --cash 97.7 --debt 32.4 --shares 24.19 --price 120.35
```

Optional flags: `--discount`, `--terminal`, `--margin` and `--years`.

## Not investment advice

This skill produces estimates for research and education. It is not financial or investment advice, and it is not a recommendation to buy or sell anything. A DCF depends heavily on its assumptions, and data from any provider can be wrong or out of date. Do your own research before making decisions.

## License

MIT. See [LICENSE](LICENSE).
