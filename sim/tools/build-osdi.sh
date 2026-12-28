#!/usr/bin/env bash
# Build the OSDI device models of the pinned PDK.
#
#   export PDK_ROOT=$PWD/sim/build/IHP-Open-PDK   # a checkout of sim/pdk.json's commit
#   sim/tools/build-osdi.sh
#
# Fetches a checksum-pinned OpenVAF-Reloaded compiler into sim/build/cache and
# runs the PDK's OWN libs.tech/verilog-a/openvaf-compile-va.sh with it, so the
# compiled model list and flags are the PDK's. Output:
# $PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice/osdi/*.osdi. Linux x86_64 only.
#
# Compiler and libLLVM pins (and the reason for the libLLVM fetch: the release
# ships lib/libLLVM.so.21.1 as a dangling symlink) are adopted from
# 2AMLogic/sg13g2-bandgap@66f9d846130fc6f06ecaa24b1021c3304496f6b9,
# sim/tools/build-osdi.sh.
set -euo pipefail

[[ "$(uname -s)/$(uname -m)" == "Linux/x86_64" ]] || { echo "build-osdi.sh: only Linux x86_64 is pinned" >&2; exit 3; }
: "${PDK_ROOT:?set PDK_ROOT to a private checkout at sim/build/IHP-Open-PDK}"
root="$(realpath -e "${PDK_ROOT}")"
variant="${root}/ihp-sg13cmos5l"
osdi_dir="${variant}/libs.tech/ngspice/osdi"
if [[ -e "${variant}/.pdk-store.json" ||
      "$(git -C "${root}" rev-parse --show-toplevel 2>/dev/null)" != "${root}" ||
      "$(realpath -m "${osdi_dir}")" != "${osdi_dir}" ]]; then
  echo "build-osdi.sh: use a private Git checkout at sim/build/IHP-Open-PDK (see sim/README.md)" >&2
  echo "Refusing a shared PDK store, a non-checkout, or a redirected OSDI directory." >&2
  exit 3
fi
va_dir="$(cd "${variant}/libs.tech/verilog-a" && pwd -P)"
sim_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cache="${sim_dir}/build/cache"
mkdir -p "${cache}"

openvaf="openvaf-r-v24.0.1mob-linux-x86_64"
openvaf_url="https://github.com/OpenVAF/OpenVAF-Reloaded/releases/download/v24.0.1mob/${openvaf}.tar.gz"
openvaf_sha="3297e32f68becf5e0d4709d7f731d7d26f87f88dc136041334677d3ab36279e3"
llvm_url="https://apt.llvm.org/noble/pool/main/l/llvm-toolchain-21/libllvm21_21.1.8~++20251221032922+2078da43e25a-1~exp1~20251221153059.70_amd64.deb"
llvm_sha="f1f058fff19f9d711c32b9efe5cd473dd2f0e7d5338d082fa5a25858322048cd"

fetch() {  # url sha256 destination
  [[ -f "$3" ]] || { curl -fsSL -o "$3.part" "$1" && mv "$3.part" "$3"; }
  echo "$2  $3" | sha256sum -c --quiet - || { rm -f "$3"; echo "build-osdi.sh: checksum mismatch: $1" >&2; exit 4; }
}
fetch "${openvaf_url}" "${openvaf_sha}" "${cache}/${openvaf}.tar.gz"
fetch "${llvm_url}" "${llvm_sha}" "${cache}/libllvm21.deb"
[[ -x "${cache}/${openvaf}/bin/openvaf-r" ]] || tar -xzf "${cache}/${openvaf}.tar.gz" -C "${cache}"
[[ -d "${cache}/libllvm21" ]] || dpkg-deb -x "${cache}/libllvm21.deb" "${cache}/libllvm21"

export PATH="${cache}/${openvaf}/bin:${PATH}"
export LD_LIBRARY_PATH="${cache}/libllvm21/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"
openvaf-r --version
# The PDK script writes to ../ngspice/osdi. Give it a fresh output directory
# so a failed compile cannot erase a working build or pass on stale objects.
stage="$(mktemp -d "${variant}/libs.tech/ngspice/.osdi.XXXXXX")"
trap 'rm -rf -- "${stage}"' EXIT
mkdir "${stage}/verilog-a"
ln -s "${va_dir}"/* "${stage}/verilog-a/"
( cd "${stage}/verilog-a" && bash -e openvaf-compile-va.sh )
objects="${stage}/ngspice/osdi"
for name in psp103 psp103_nqs cap_cmomi cap_cmomf; do
  [[ -s "${objects}/${name}.osdi" ]] || { echo "build-osdi.sh: ${name}.osdi was not built" >&2; exit 4; }
done
mkdir -p "${osdi_dir}"
mv "${objects}"/*.osdi "${osdi_dir}/"
sha256sum "${osdi_dir}"/*.osdi
