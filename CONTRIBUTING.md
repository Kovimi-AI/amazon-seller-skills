# Contributing

For now, please report reproducible problems and suggest use cases. Please discuss proposed changes in an issue before sending a pull request. Contributions must be suitable for distribution under the MIT License.

Include the skill name, version, Python version, a minimal synthetic input, expected result and actual result. Never attach real seller reports or credentials. For security problems, follow [the private reporting process](SECURITY.md).

## Run the suite

From the repository root, use Python 3.10 or later in a clean virtual environment.

~~~sh
python -m pip install -r tests/requirements.txt
python -m unittest discover -s tests -v
python tests/package_skill.py
~~~

Keep skill resources self-contained. Keep developer tests, installer state, private reports and release archives outside the installable folder. Use explicit paths when staging files. Check the staged diff, the workbook contents and every release archive before distribution.
