# Amazon Seller Skills by Kovimi AI

Find the price that covers your costs, test a promotion and flag SKUs that lose money. [Kovimi AI](https://www.kovimi.com/?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer) builds Amazon seller tools for FBA and FBM businesses. These Agent Skills use the figures you supply.

## Available skill

| Skill | Best for | Inputs |
| --- | --- | --- |
| [Amazon Profit Analyzer](skills/amazon-profit-analyzer/README.md) | Contribution per unit, ROI, break-even prices and loss ranking | A prompt, JSON, CSV or Excel |

Prefer a browser? Try the [Amazon Profit Calculator](https://www.kovimi.com/tools/amazon-profit-calculator?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer) for one product. Use the [Amazon FBA Profit Analyzer guide](https://www.kovimi.com/tools/amazon-profit-analyzer?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer) for installation help.

## Quick install

With Node.js and npm, run the Skills CLI in your project. Choose your agent when prompted.

~~~sh
npx skills add Kovimi-AI/amazon-seller-skills
~~~

To add only the profit analyzer, choose one command.

~~~sh
npx skills add Kovimi-AI/amazon-seller-skills --skill amazon-profit-analyzer -a claude-code
npx skills add Kovimi-AI/amazon-seller-skills --skill amazon-profit-analyzer -a codex
~~~

Python 3.10+ runs the calculator. Excel support requires openpyxl. You can also run the [local examples](examples/amazon-profit-analyzer/README.md) without an AI agent.

## Can I afford a $3 discount?

> Use Amazon Profit Analyzer. My price is $30 USD, my referral rate is 15%, my non-ad costs are $16.50 and ads cost $3 per unit. What changes at $27 with a 2% promotion fee and $4 in ads?

| Scenario | Contribution per unit | Margin | Minimum break-even price |
| --- | ---: | ---: | ---: |
| Regular price | $6.00 | 20.00% | $22.95 |
| Promotion | $1.91 | 7.07% | $24.70 |

You give up $4.09 per sale. Baseline ROI is 36.36% on $16.50 of non-ad costs. The estimate assumes unchanged fulfillment costs and no volume increase.

The same inputs work in an Amazon FBA calculator. When comparing results with an Amazon ROI calculator, check whether it includes advertising in the investment base.

## Review a catalog

Start with the [CSV template](skills/amazon-profit-analyzer/assets/sku-template.csv) or [Excel example](skills/amazon-profit-analyzer/assets/demo.xlsx). Use one row per SKU and period. Confirm the column mapping, rank losses by unit and total contribution, then export an editable snapshot. Currencies stay separate.

## Claude Code skills and Codex

Local Skills CLI discovery and project installation were tested for Claude Code and Codex. See the [verification report](docs/verification.md) for host and directory checks. [SkillHQ](https://skillhq.dev/skills/KovimiAI/amazon-profit-analyzer) also offers the free skill.

When you use this skill with an Amazon seller AI assistant, the agent interprets your question and the Python scripts calculate the numbers. Calculations run locally without a Kovimi account, API key or live Amazon fee lookup. Your AI host and installer have their own data policies. Keep seller files and reports out of Git.

## More ecommerce tools for sellers

Explore the [free tools](https://www.kovimi.com/tools?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer), [12-month profit planner](https://www.kovimi.com/product/profit-planner?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer), [AI workspace](https://app.kovimi.com/?utm_source=github&utm_medium=skill&utm_campaign=amazon_profit_analyzer) and [seller blog](https://kovimi.blogspot.com/).

## Roadmap

We are considering a fee comparison tool for different fulfillment methods and an inventory reorder planner. Neither is available yet.

## License and contact

The [MIT License](LICENSE) covers the original code, documentation and synthetic examples. Keep the copyright and license notice with redistributed copies. No trademark rights are granted. Third-party packages retain their own licenses.

[MIT License](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [support@kovimi.com](mailto:support@kovimi.com)
