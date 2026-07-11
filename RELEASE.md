# Releasing `plaidly-python`

Publishing is automated by `.github/workflows/publish.yml`, which runs when a
`v*` tag is pushed: it installs the package with dev extras, runs the test
suite, verifies the tag matches the `pyproject.toml` version, builds the
sdist + wheel, and uploads to PyPI via `pypa/gh-action-pypi-publish`.

## One-time setup

The workflow uses **PyPI Trusted Publishing** (OIDC) — no long-lived token is
stored in GitHub. Configure it once:

1. On <https://pypi.org>, register the project `plaidly-python` (a first manual
   upload may be required to claim the name; see the manual fallback below).
2. Add a **trusted publisher** under the project's *Publishing* settings:
   - Owner: `plaidly` · Repository: `plaidly-python`
   - Workflow: `publish.yml` · Environment: *(leave blank)*
3. The workflow already requests `id-token: write`, which OIDC needs.

If you prefer an API token instead of OIDC, set `PYPI_API_TOKEN` as a secret
and switch the publish step to `twine upload` (see `plaidly-sdk-tg`'s workflow
for that pattern).

Until the trusted publisher above is registered, the workflow's PyPI upload
step is gated on the repository variable `PYPI_TRUSTED_PUBLISHING == 'true'`
and is skipped (green, not red) on every tag push. Registering the PyPI
trusted publisher for plaidly-python and setting repo variable
`PYPI_TRUSTED_PUBLISHING=true` enables the upload step.

## Cutting a release

1. Bump `version` in `pyproject.toml` **and** `__version__` in
   `src/plaidly/__init__.py`. The workflow fails if the tag and
   `pyproject.toml` version differ.
2. Commit on `main`, then tag and push:
   ```bash
   git commit -am "release: v0.2.1"
   git tag v0.2.1
   git push origin main --tags
   ```
3. Watch **Publish to PyPI**. On success: <https://pypi.org/project/plaidly-python/>.

## Manual fallback (only if CI is unavailable)

```bash
make test
pip install build twine
python -m build
twine upload dist/*       # needs a PyPI token in ~/.pypirc or TWINE_PASSWORD
```

PyPI files are immutable — never re-upload the same version; bump the patch.
