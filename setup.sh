#!/usr/bin/env bash
set -euo pipefail

# sv-rtl-lab Isolated Zero-Sudo Toolchain Installer
# Installs YosysHQ oss-cad-suite into ./.toolchain/oss-cad-suite and Python into ./.venv

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLCHAIN_DIR="${LAB_DIR}/.toolchain"
SUITE_DIR="${TOOLCHAIN_DIR}/oss-cad-suite"
VENV_DIR="${LAB_DIR}/.venv"

OSS_TAG="${OSS_CAD_SUITE_TAG:-2026-12-09}"
OSS_DATE="${OSS_TAG//-/}"
ARCH="$(uname -m)"

case "${ARCH}" in
  x86_64|amd64) OSS_ARCH="linux-x64" ;;
  aarch64|arm64) OSS_ARCH="linux-arm64" ;;
  *)
    echo "[ERROR] Unsupported architecture: ${ARCH}. Please use Docker or Standalone Mode." >&2
    exit 1
    ;;
esac

TARBALL="oss-cad-suite-${OSS_ARCH}-${OSS_DATE}.tgz"
URL="https://github.com/YosysHQ/oss-cad-suite-build/releases/download/${OSS_TAG}/${TARBALL}"

AUTO_YES=0
for arg in "$@"; do
  case "$arg" in
    -y|--yes) AUTO_YES=1 ;;
    -h|--help)
      echo "Usage: ./setup.sh [--yes]"
      echo "Installs isolated YosysHQ oss-cad-suite (verilator, iverilog, vvp, yosys) into ./.toolchain/ and Python ./.venv/."
      exit 0
      ;;
  esac
done

echo "============================================================================"
echo " sv-rtl-lab — Isolated Zero-Sudo EDA Toolchain Setup"
echo "============================================================================"
echo " Target lab dir : ${LAB_DIR}"
echo " EDA bundle     : YosysHQ oss-cad-suite (${OSS_TAG}, ${OSS_ARCH})"
echo " Included tools : verilator, iverilog, vvp, yosys"
echo " Install paths  : ${SUITE_DIR}"
echo "                  ${VENV_DIR}"
echo " Download size  : ~705 MB archive (~2.3 GB extracted; archive removed after)"
echo " System impact  : ZERO (no sudo, no apt, no global pip)"
echo "============================================================================"

if [[ "${AUTO_YES}" -ne 1 ]]; then
  read -r -p "Proceed with isolated installation? [y/N] " reply
  case "${reply}" in
    [yY]|[yY][eE][sS]) ;;
    *)
      echo "Aborted. You can still run Standalone Mode immediately via: python3 web_server.py"
      exit 0
      ;;
  esac
fi

# 1. Isolated Python venv (best-effort; stdlib works even if python3-venv isn't installed)
if [[ ! -d "${VENV_DIR}" ]]; then
  echo "[1/3] Creating isolated Python virtual environment at ${VENV_DIR} ..."
  if python3 -m venv "${VENV_DIR}" 2>/dev/null; then
    echo "      Created ${VENV_DIR} successfully."
  else
    echo "      [NOTE] python3-venv module unavailable; server uses Python 3 stdlib directly."
    rm -rf "${VENV_DIR}"
  fi
else
  echo "[1/3] Python .venv already exists at ${VENV_DIR}."
fi

# 2. Download & extract YosysHQ oss-cad-suite
mkdir -p "${TOOLCHAIN_DIR}"
if [[ -x "${SUITE_DIR}/bin/verilator" && -x "${SUITE_DIR}/bin/iverilog" && -x "${SUITE_DIR}/bin/yosys" ]]; then
  echo "[2/3] oss-cad-suite already installed at ${SUITE_DIR}."
else
  TMP_TGZ="${TOOLCHAIN_DIR}/${TARBALL}"
  echo "[2/3] Downloading ${URL} ..."
  curl -fL --retry 3 --progress-bar -o "${TMP_TGZ}" "${URL}"
  echo "      Extracting ${TARBALL} into ${TOOLCHAIN_DIR} ..."
  rm -rf "${SUITE_DIR}"
  tar -xzf "${TMP_TGZ}" -C "${TOOLCHAIN_DIR}"
  rm -f "${TMP_TGZ}"
  echo "      Extraction complete and archive cleaned up."
fi

# 3. Smoke-test tools
echo "[3/3] Verifying isolated EDA binaries ..."
export PATH="${SUITE_DIR}/bin:${PATH}"
echo "  - verilator : $(verilator --version | head -n 1)"
echo "  - iverilog  : $(iverilog -V | head -n 1)"
echo "  - yosys     : $(yosys -V | head -n 1)"

echo ""
echo "✅ Isolated setup complete! Start the workbench with:"
if [[ -x "${VENV_DIR}/bin/python" ]]; then
  echo "   ${VENV_DIR}/bin/python ${LAB_DIR}/web_server.py"
else
  echo "   python3 ${LAB_DIR}/web_server.py"
fi
echo "   Then open: http://localhost:8095"
