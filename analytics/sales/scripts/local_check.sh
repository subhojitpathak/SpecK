#!/usr/bin/env bash
# Local environment check script for analytics/sales
# Usage: bash analytics/sales/scripts/local_check.sh

set -euo pipefail

echo "Running local checks for analytics/sales"

# Check databricks CLI presence and version (non-fatal warning)
if command -v databricks >/dev/null 2>&1; then
  echo "databricks CLI found:" $(databricks --version 2>&1 | head -n1)
else
  echo "WARNING: databricks CLI not found in PATH. Install or skip if you only run tests locally."
fi

# Check python
if command -v python >/dev/null 2>&1; then
  echo "python:" $(python --version 2>&1)
else
  echo "ERROR: python not found"
  exit 1
fi

# Check pytest or unittest available
if python -c "import unittest" >/dev/null 2>&1; then
  echo "python unittest available"
else
  echo "ERROR: unittest module missing"
  exit 1
fi

if [ -n "${PROFILE-}" ]; then
  echo "Checking databricks profile: $PROFILE"
  if databricks auth describe --profile "$PROFILE" >/dev/null 2>&1; then
    echo "databricks profile $PROFILE ok"
  else
    echo "WARNING: databricks profile $PROFILE could not be described. Check your credentials or PROFILE name."
  fi
fi

echo "Running unit tests in local/mock mode (SALES_TEST_MODE=local)"
SALES_TEST_MODE=local python -m unittest discover -s tests || exit $?

echo "Local checks complete"
