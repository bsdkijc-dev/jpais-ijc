#!/usr/bin/env bash
set -euo pipefail

# Local-to-Remote Publish Script for JPAIS-IJC 04-legal-taxonomy
# Run on authenticated Dell Precision 7540 Ubuntu workstation (bsdkijc-dev / judicialcollege).

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
MOD_DIR="${REPO_ROOT}/04-legal-taxonomy"
KAGGLE_STAGE="/tmp/jpais-04-kaggle-stage"
VERSION="$(cat "${MOD_DIR}/VERSION")"

echo "==> 1. Running offline validation & tests before publish..."
cd "${MOD_DIR}"
python3 scripts/initialise_taxonomy.py
python3 scripts/validate_taxonomy.py
python3 scripts/export_taxonomy.py --format all
python3 scripts/generate_reports.py
pytest -q

echo "==> 2. Pushing 04-legal-taxonomy to GitHub (bsdkijc-dev/jpais-ijc main)..."
cd "${REPO_ROOT}"
if [ ! -d ".git" ]; then
  git init
  git remote add origin https://github.com/bsdkijc-dev/jpais-ijc.git
fi
git config user.name "Cecep Mustafa"
git config user.email "cecepmustafa97@gmail.com"
git add 04-legal-taxonomy/
git commit -m "feat(04-legal-taxonomy): add Indonesian legal taxonomy MVP v${VERSION}" || echo "No changes to commit on main."
git push -u origin main

echo "==> 3. Publishing reports to GitHub Pages (gh-pages -> docs/04-legal-taxonomy-reports/)..."
TMP_GHPAGES="/tmp/jpais-gh-pages"
rm -rf "${TMP_GHPAGES}"
git clone --branch gh-pages --single-branch https://github.com/bsdkijc-dev/jpais-ijc.git "${TMP_GHPAGES}" || {
  mkdir -p "${TMP_GHPAGES}"
  cd "${TMP_GHPAGES}"
  git init
  git checkout -b gh-pages
  git remote add origin https://github.com/bsdkijc-dev/jpais-ijc.git
}
mkdir -p "${TMP_GHPAGES}/docs/04-legal-taxonomy-reports"
cp "${MOD_DIR}"/reports/*.md "${TMP_GHPAGES}/docs/04-legal-taxonomy-reports/"
cd "${TMP_GHPAGES}"
git config user.name "Cecep Mustafa"
git config user.email "cecepmustafa97@gmail.com"
git add docs/04-legal-taxonomy-reports/
git commit -m "docs(04-legal-taxonomy): publish validation and inventory reports" || echo "No changes on gh-pages."
git push -u origin gh-pages

echo "==> 4. Pushing public Kaggle dataset (judicialcollege/jpais-ijc-04-legal-taxonomy)..."
rm -rf "${KAGGLE_STAGE}"
mkdir -p "${KAGGLE_STAGE}"
cp "${MOD_DIR}/kaggle/dataset-metadata.json" "${KAGGLE_STAGE}/"
cp -r "${MOD_DIR}/data/exports" "${KAGGLE_STAGE}/exports"
cp -r "${MOD_DIR}/reports" "${KAGGLE_STAGE}/reports"
cp "${MOD_DIR}/README.md" "${MOD_DIR}/CHANGELOG.md" "${KAGGLE_STAGE}/"

if kaggle datasets status judicialcollege/jpais-ijc-04-legal-taxonomy >/dev/null 2>&1; then
  kaggle datasets version -p "${KAGGLE_STAGE}" -m "v${VERSION} automated update" --dir-mode zip
else
  kaggle datasets create -p "${KAGGLE_STAGE}" --dir-mode zip
fi

echo "==> All publish steps completed."
