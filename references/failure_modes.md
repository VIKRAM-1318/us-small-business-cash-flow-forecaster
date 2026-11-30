# Failure modes — cash-flow forecast

## Trap 1: The CSV mixes cash and invoices

Symptom: cash_in includes invoices sent but not yet paid. The forecast then says the business is fine while the bank is empty.
Recovery: cash_in means money received that month, not invoiced. Rebuild the CSV from bank deposits, not the invoice list, and re-run.

## Trap 2: Opening balance on every row

Symptom: every row carries an opening_balance, and the script uses the first row's value — but the user expected each row to reset the balance.
Recovery: opening_balance belongs on the first data row only. Leave it blank on later rows; the closing balance carries forward automatically.

## Trap 3: One huge month skews the average

Symptom: a single month with a $20,000 equipment purchase (or a $20,000 grant) dominates the last-3-months average, and the runway looks far worse (or better) than normal.
Recovery: flag the one-off in the report, and re-run with the one-off month excluded or noted as a scenario. The average is only as honest as its 3 months.

## Trap 4: Seasonal business, flat projection

Symptom: a landscaping or holiday-retail business shows a terrifying January projection because November was a slow month.
Recovery: the projection assumes the last 3 months repeat. For seasonal businesses, run the forecast on the same 3 months last year as a second scenario and present both.

## Trap 5: Treating the forecast as a promise

Symptom: the owner tells a landlord or lender "my forecast says I'll have $10,000 in March".
Recovery: the report is a straight-line extrapolation, not a guarantee. It says what happens if nothing changes — and the whole point is to change something.
