# Reproduce the examples

Run from the repository root with Python 3.10 or later. The sample data is synthetic.

~~~sh
python skills/amazon-profit-analyzer/scripts/main.py run --request examples/amazon-profit-analyzer/one-unit.json --out runs/one
python skills/amazon-profit-analyzer/scripts/main.py run --request examples/amazon-profit-analyzer/target-price.json --out runs/price
~~~

| Input | Expected result |
| --- | --- |
| [One unit](one-unit.json) | $6.00 contribution, 20.00% margin, 36.36% ROI, $22.95 minimum break-even |
| [Target price](target-price.json) | $30.00 for a 25% margin, $21.18 minimum break-even, ROI unavailable because the combined cost includes ads |

The [scenario request](../../skills/amazon-profit-analyzer/assets/base.json) moves $0.50 from other costs to freight without changing the total. Promotion and stress estimates are $1.91 and −$1.25 per unit respectively.

## Sample batch

Use the [batch commands](../../skills/amazon-profit-analyzer/README.md). The [five-row CSV](../../skills/amazon-profit-analyzer/assets/demo.csv) and [workbook](../../skills/amazon-profit-analyzer/assets/demo.xlsx) have the same data. Expect three complete rows, one with no volume and one invalid price. USD totals cover 150 units with $4,000 revenue and $550 contribution. EUR totals cover 10 units with €200 revenue and €40 contribution.
