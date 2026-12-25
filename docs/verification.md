# Amazon Profit Analyzer v1.0.0 verification

Release checks performed on Windows with Python 3.14.2, Node.js 24.13.0 and Skills CLI 1.12.2. This file records local evidence and the boundaries of the tests.

## Platforms

| Target | Verified | Pending |
| --- | --- | --- |
| Agent Skills | Name, description, discovery layout, local format validator | Other hosts |
| Skills.sh | CLI found exactly one skill from the local repository | Public repository install and directory listing |
| Claude Code | CLI copied 21 matching files to a clean project under .claude/skills. Python examples ran from that copy. | Native host discovery and conversational invocation |
| Codex | Same checks under .agents/skills | Native host discovery and conversational invocation |
| GitHub | Local source, tests, archive and workflow definition | Hosted build status is shown in the Actions tab |
| SkillsMP and AgentSkills.in | No listing claimed | Indexing and installation |
| ClawHub | Format reviewed | Separate MIT-0 approval, eligibility and runtime checks |
| SkillHQ | Existing free 1.0.0 listing | No update submitted by this project |

## Calculator parity

The [profit example](https://www.kovimi.com/tools/amazon-profit-calculator) uses a $30 price, a 15% fee, $10 product, $1.50 freight, $4 fulfillment, $1 other and $3 advertising. Independent runs returned $6.00, 20.00% margin, 36.36% ROI and a $22.95 minimum price. The [reverse example](https://www.kovimi.com/tools/amazon-break-even-price-calculator) uses $18 combined costs, 15% referral and 25% target margin. Results were $30.00 and $21.18. Both match the published examples. No production forms were submitted. For fractional cents, compare the theoretical rounded value separately from the minimum executable price.

## Reproduction

Run the tests and archive command in [CONTRIBUTING.md](../CONTRIBUTING.md). The archive builder checks all 21 files against the source, extracts into a temporary directory and runs the single-item, CSV and XLSX workflows. Single-item and CSV smoke tests disable third-party packages. The example batch separates USD 550 contribution from EUR 40. The tests reject a modified workbook.

For local discovery, run the following from a new project, replacing the source path with your checkout. Disable CLI usage telemetry by setting DO_NOT_TRACK=1 in the environment.

~~~sh
npx skills@1.12.2 add ../amazon-seller-skills --list
npx skills@1.12.2 add ../amazon-seller-skills --skill amazon-profit-analyzer -a codex claude-code --copy -y
~~~

After publication, repeat from another clean project using the GitHub identifier shown in the root README. Check the installed files and calculator output, then try a pricing prompt in each host separately. Directory visibility is a separate check.

## Local test record · 2026-12-25

- The original distribution suite passed 33 tests. After relocating its fixtures, the collection passed 36 tests in 64.866 seconds in a fresh Python 3.14.2 virtual environment. No failures or skips. The three additional tests cover relative documentation links, campaign parameter isolation and both calculator examples.
- The suite includes 14 golden cases and 120 seeded property checks. Run it with the commands in CONTRIBUTING.md. Initial migration checks caught one obsolete workbook path and one missing verification document. Both were corrected before the clean run.
- The package contains 21 files. Rebuilding on this machine reproduced the 36,581-byte archive with SHA-256 `02c505d78327a90cb10e793057a88dd9c8258d53ba5485627de4475ec298c951`. This edition adds MIT licensing to the skill metadata, README and archive. The Python sources, sample data and references match the original after LF normalization. The workbook is byte-identical.
- The three READMEs use local and external links. Relative paths resolved locally. All 11 distinct HTTPS destinations returned HTTP 200, including the blog via Chromium after a command-line connection failure. Email links were checked for syntax and recipient only.
- pip check found no broken requirements. PyPI version metadata showed no active vulnerability notices for the nine pinned test dependencies, including the conditional typing extension. npm audit reported zero known vulnerabilities for the isolated installer tree. Neither package manager nor the CLI is bundled in the release.
- The workflow has read-only content permissions and pins the checkout and Python setup actions by commit. See the Actions tab for hosted results on Ubuntu and Python 3.10. These checks are point-in-time evidence, not a security guarantee.
