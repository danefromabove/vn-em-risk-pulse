#!/usr/bin/env bash
set -euo pipefail

REPO="danefromabove/vn-em-risk-pulse"
PAGES_URL="https://danefromabove.github.io/vn-em-risk-pulse/"
DESCRIPTION="Vietnam Emerging-Market Quant Audit, HOSE ±7% Liquidity Stress & Deflated Sharpe Gate Engine (Post-FTSE 2026–2030)"

echo "==> Updating About description, homepage URL, and 8 topics on ${REPO}..."
gh repo edit "${REPO}" \
  --description "${DESCRIPTION}" \
  --homepage "${PAGES_URL}" \
  --add-topic "vietnam-equities" \
  --add-topic "ftse-emerging-market" \
  --add-topic "quantitative-finance" \
  --add-topic "deflated-sharpe-ratio" \
  --add-topic "hose" \
  --add-topic "risk-management" \
  --add-topic "fastapi" \
  --add-topic "python"

echo "==> Enabling GitHub Pages (GitHub Actions workflow build) on ${REPO}..."
if ! gh api -X POST "/repos/${REPO}/pages" -f build_type=workflow >/dev/null 2>&1; then
  gh api -X PUT "/repos/${REPO}/pages" -f build_type=workflow >/dev/null
fi

echo "==> Triggering GitHub Pages workflow deployment..."
gh workflow run pages.yml --repo "${REPO}" || true

echo "==> Done! Live showcase will publish via .github/workflows/pages.yml at: ${PAGES_URL}"
echo ""
echo "Optional: Publish your GitHub Profile README to danefromabove/danefromabove:"
echo "  gh repo create danefromabove/danefromabove --public --clone || gh repo clone danefromabove/danefromabove /tmp/danefromabove-profile"
echo "  cp docs/profile/danefromabove-profile-README.md /tmp/danefromabove-profile/README.md"
echo "  cd /tmp/danefromabove-profile && git add README.md && git commit -m 'docs: add Quant & Vietnam EM Risk Engineering profile README' && git push -u origin HEAD"
