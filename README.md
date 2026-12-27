# Group Expense Settler

Split group expenses equally and produce a compact list of repayment suggestions. The calculator runs locally and uses integer cents. If the total cannot divide evenly, leftover cents are assigned in participant input order. It does not send payments or include fees, tax, or currency exchange.

Create `expenses.json`:

```json
{"participants":["Aki","Bo","Chika"],"expenses":[{"paid_by":"Aki","amount":"45.00"},{"paid_by":"Bo","amount":"15.00"}]}
```

```powershell
py -3.12 .\group_expense_settler.py .\expenses.json
py -3.12 -m unittest discover -s tests -v
```

`participants` must be a list of names, and `expenses` a list of expense objects. Invalid collection shapes return a JSON error with exit code 2. Participant names must be unique. Amounts must be non-negative with up to two decimal places. The result reports each assigned share, net balance, and suggested transfers.
