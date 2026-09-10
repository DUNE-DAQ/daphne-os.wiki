# Building the server and clients

The short version: **build the server for ARM64; run the client on your control
computer.** ONL can relay the files. Neither needs Vivado Lab for this work.

For the current tested binary, source snapshot and ONL handoff, see
[DAPHNE-015 qualified runtime](DAPHNE-015-qualified-server-runtime).

| Component | Runs on | What you build |
| --- | --- | --- |
| `daphneServer` | Kria, Linux AArch64 | C++ executable + compatible ARM64 libraries |
| Python client | Workstation or ONL | Python environment + generated protobuf modules |
| DUNE-DAQ client (`daphnemodules`) | DAQ computer | Separate C++ package in its DAQ release environment |

Source: [daphne-os](https://github.com/DUNE-DAQ/daphne-os), directory
`daphne-server/`. Record the OS Git commit used. It is **not** the FPGA build ID.
Use matching protobuf schemas for both ends; do not mix generated files from
different checkouts. Some commands below concern the local
`fix/server-v05-register-coverage` development branch; they are not claims of a
published or production-qualified release.

## 1. Server: cross-compile on the workstation

This is the route used for the DAPHNE-015 application fixes. An x86 compiler
cannot produce the deployment executable: use `aarch64-linux-gnu-g++`.
The full server includes ARM NEON code; an ordinary x86 full-server build is
not the host unit-test route.

On a Debian-like build workstation, prerequisites include:

```bash
sudo apt-get install cmake make g++-aarch64-linux-gnu libi2c-dev libsystemd-dev python3-venv
```

Obtain the **verified ARM64 dependency directory from the matching runtime
build**, retaining its checksum manifest. This recipe reuses those libraries;
it does not rebuild the entire dependency stack from source. Required layout:

```text
deps/
  protobuf-30.1/src/
  protobuf-30.1/third_party/utf8_range/
  protobuf-30.1-host/bin/protoc       # executable for the BUILD computer
  abseil-cpp-20250127.0/
  target/lib/                        # libraries for the KRIA
    libprotobuf.so -> libprotobuf.so.30.1.0
    libprotobuf.so.30.1.0
    libutf8_validity.so.30.1.0
    libzmq.so -> libzmq.so.5.2.4
    libzmq.so.5.2.4
    libi2c.so -> libi2c.so.0.1.1
    libi2c.so.0.1.1
```

The dependency directory must contain real ARM64 libraries, not copies from
the workstation's `/usr/lib`. Retain normal SONAME links too. The build used
GCC 12.2, protobuf/protoc 30.1, Abseil 20250127.0 and the pinned deployed runtime
libraries. CMake may call the C++ protobuf version `6.30.1` while `protoc`
reports `30.1`; check the actual release pairing before treating the warning
as a mismatch. For another PetaLinux release, recheck toolchain/sysroot and
runtime compatibility rather than assuming these binaries are portable.

The current server also needs `systemd/sd-bus.h` and **ARM64** `libsystemd.so.0`
plus its transitive link dependencies. Supply them from the matching SDK or
verified cross-build inputs. The workstation's `libsystemd-dev` does not supply
an ARM64 runtime library. Do not copy these OS libraries onto the board.

From the root of the selected checkout, edit all dependency paths:

```bash
SRC="$PWD/daphne-server"
OUT="$PWD/build/server-arm64"
DEPS="/path/to/verified/deps"
PB="$DEPS/protobuf-30.1"
ABSL="$DEPS/abseil-cpp-20250127.0"
TLIB="$DEPS/target/lib"
SYSTEMD_HEADERS="/path/to/verified/systemd-headers/usr/include"
SYSTEMD_LIB="/path/to/verified/arm-systemd/usr/lib/aarch64-linux-gnu"
SYSTEMD_EXTRA_LIB="/path/to/verified/arm-systemd/lib/aarch64-linux-gnu"

git rev-parse HEAD
aarch64-linux-gnu-g++ -dumpmachine
"$DEPS/protobuf-30.1-host/bin/protoc" --version
test ! -e "$OUT"                         # choose a fresh build directory
test -r "$SYSTEMD_HEADERS/systemd/sd-bus.h"
readelf -h "$SYSTEMD_LIB/libsystemd.so.0" | grep -E 'Class|Machine'

cmake -S "$SRC" -B "$OUT" \
  -DCMAKE_TOOLCHAIN_FILE="$SRC/toolchains/aarch64-petalinux.cmake" \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_TESTING=ON -DDAPHNE_ENABLE_HARDWARE_TESTS=OFF \
  -DDAPHNE_BUILD_PY_PROTO=ON \
  -DCMAKE_DISABLE_FIND_PACKAGE_cppzmq=TRUE \
  -DProtobuf_INCLUDE_DIR="$PB/src" \
  -DProtobuf_LIBRARY="$TLIB/libprotobuf.so" \
  -DProtobuf_PROTOC_EXECUTABLE="$DEPS/protobuf-30.1-host/bin/protoc" \
  -DCPPZMQ_INCLUDE_DIR="$SRC/third_party/cppzmq" \
  -DZMQ_LIB="$TLIB/libzmq.so" -DI2C_LIB="$TLIB/libi2c.so" \
  -DDAPHNE_SYSTEMD_INCLUDE_DIR="$SYSTEMD_HEADERS" \
  -DDAPHNE_SYSTEMD_LIBRARY="$SYSTEMD_LIB/libsystemd.so.0" \
  -DCMAKE_CXX_FLAGS="-I$ABSL -I$PB/third_party/utf8_range" \
  -DCMAKE_EXE_LINKER_FLAGS="-Wl,-rpath-link,$TLIB:$SYSTEMD_LIB:$SYSTEMD_EXTRA_LIB" \
  -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
  -DCMAKE_INSTALL_RPATH=/usr/lib/daphne-server

# Continue only after successful CMake configuration.
cmake --build "$OUT" --parallel 6
readelf -h "$OUT/daphneServer" | grep -E 'Class|Machine'
readelf -d "$OUT/daphneServer" | grep -E 'NEEDED|RUNPATH'
sha256sum "$OUT/daphneServer"
```

Expect `ELF64`, `AArch64`, and runtime path `/usr/lib/daphne-server`, without
workstation paths. `-rpath-link` lets the **linker** find protobuf's transitive
UTF-8 library; it does not put the build directory into the deployed runtime
search path. Missing `utf8_range` symbols usually indicate this missing link
dependency, not a need to change the FPGA firmware. The added paths also supply
systemd's transitive link dependencies in this extracted-dependency layout.

The qualified `702155b` build used systemd 252.39 headers/link library and passed
native loader/API checks with DAPHNE-015's existing 255.21 library. That exact
combination is tested; arbitrary distro/SDK combinations are not. The runtime
archive deliberately excludes `libsystemd`; the image recipe requires its OS
package. Python-only clients need no systemd headers or library.

Outputs: `daphneServer`, ARM64 test executables, and Python bindings under
`srcs/protobuf/` in the build directory. ARM64 tests must run on AArch64 or a
properly configured emulator, not directly on x86. A successful compile is
not a hardware test.

## 2. Alternative: compile inside the board

Only the PetaLinux **developer** image includes the native development tools.
The small runtime image is not a build environment. Check free disk space;
do not install a compiler into a nearly full production root filesystem.
The developer environment must also supply the systemd header and link library;
having only the runtime `libsystemd.so.0` is not sufficient to compile.

From a checkout on an AArch64 developer system:

```bash
df -h .
./scripts/server/build_native.sh ./daphne-server ./build/server-native
```

The helper builds, runs hardware-free tests and checks Python imports. It
does **not** install the result or restart services. Later rebuilds:

```bash
cmake --build build/server-native --parallel 2
ctest --test-dir build/server-native --output-on-failure -L unit
```

## 3. Python client: install, generate, run

Python clients are not cross-compiled. The interpreter and `pyzmq` run on the
control computer; protobuf carries requests to the ARM64 server.

Using the cross-build above, on the control computer:

```bash
python3 -m venv .venv-daphne-client
.venv-daphne-client/bin/python -m pip install pyzmq==26.4.0 protobuf==6.30.1

PROTO_OUT="$PWD/build/server-arm64/srcs/protobuf"
PYTHONPATH="$PROTO_OUT" .venv-daphne-client/bin/python -c \
  'import zmq, daphneV3_high_level_confs_pb2, daphneV3_low_level_confs_pb2; print("imports OK")'
```

Copy the generated `*_pb2.py` files with the client when moving to ONL. No
compiler or Vivado is required there. These versions document this development
setup, not a blanket recommendation for every existing DAQ environment.

If generating bindings independently, use the matching schema checkout and
the same compatible `protoc` release:

```bash
mkdir -p build/client-protobuf
"$DEPS/protobuf-30.1-host/bin/protoc" \
  -I daphne-server/srcs/protobuf --python_out=build/client-protobuf \
  daphne-server/srcs/protobuf/daphneV3_high_level_confs.proto \
  daphne-server/srcs/protobuf/daphneV3_low_level_confs.proto
```

The v0.5 verification client on the development branch accepts an explicit
protobuf directory. With a verified SSH tunnel listening locally:

```bash
.venv-daphne-client/bin/python daphne-server/scripts/verify_server_v05.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir "$PROTO_OUT" \
  --mode self-trigger --expected-build-id 0x03F17F1B
```

That example expects the self-trigger firmware and the **updated** server.
An old server does not implement the new system-status request. Full-stream
uses mode `full-stream` and build `0x0B24E416`; do not change mode merely to
make a check pass. Optional `--check-rejections` sends deliberately invalid
requests. `--afe-readback` reads AFE registers using SPI controller operations.
Neither option is part of the default read-only register check.

Legacy scripts have different import conventions; some import
`srcs.protobuf` directly. Do not assume setting `PYTHONPATH` replaces those
source-tree modules. Use their documented generation path or the explicit
`--proto-dir` client above.

## 4. DUNE-DAQ C++ client is a separate build

The client package is [DUNE-DAQ/daphnemodules](https://github.com/DUNE-DAQ/daphnemodules),
not an ARM64 executable to copy onto the Kria. Build it on the DAQ computer
inside the matching DUNE-DAQ release/work area. Its CMake requires `daq-cmake`,
`appmodel`, `appfwk` and the other release dependencies; plain workstation
CMake without that environment is insufficient.

The dual-gateware RC1 baseline was `daphnemodules` 3.0.4 at `9d80784`, built
with `fddaq-v5.6.2-a9-1`. For an already configured package build tree:

```bash
cmake --build /path/to/daq-workarea/build/daphnemodules --parallel 4
ctest --test-dir /path/to/daq-workarea/build/daphnemodules \
  --output-on-failure -R 'DaphneInterface|DaphneV3Interface|DaphneV3FullStream'
```

Use the release's work-area tooling to create/configure that tree first.
DAQ schema changes must also regenerate its C++ protobuf bindings. Building
the Python client does not update `daphnemodules`.

Offset-gain follow-up `b631271` fixes the server, without changing the wire
schema: `ChannelConfig.gain=1/2` means offset DAC x1/x2, not PGA gain.
It maps to AD5327 bit 13 = 0/1, as specified in the
[datasheet, p. 17](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5307_5317_5327.pdf).
The existing DAQ client already sends 1/2; do not erase that field or cast it
directly to bool. Explicit x1/x2 retains the client's offset limits 2700/1500;
0/omitted preserves legacy x1 behavior. This follow-up is now installed on
DAPHNE-015; six C++ tests pass on host and board. Full zero-bias Configure
works on all 40 channels, and all five AFEs align after full initialization.
The final initialized [analog comparison](DAPHNE-015-offset-gain-verification)
passes the 164-count criterion on 37/40 channels (maximum difference 236;
repeat drift at most 5.5). The earlier uninitialized 32-channel result is
superseded. Test client `8da57ac` brackets A/B/A before the clipping control.
The later [nearby-code sweep](DAPHNE-015-offset-gain-sweep), client `877caa7`,
confirms x2/x1 slopes of 1.934–2.062 on all 40 channels; 36/40 meet the same
baseline criterion across five points. It requires prior full initialization
and makes no server, bias or AFE-configuration changes.

The earlier `53b6566` server additionally fixed
[aggregate zero-BIAS writes](DAPHNE-015-aggregate-zero-bias). Every present
AFE entry applies its BIAS code, including a default/omitted scalar zero;
no field numbers/types or generator-enable policy changed. The zero-only
hardware verifier is `df7d441`. Six ARM tests and both direct aggregate
zero-BIAS configurations pass; nonzero hardware bias was not tested.

Use the verification client from the same corrected source: its invalid-gain
probe is now **3**, not 1. An old gain=1 rejection probe becomes a valid
Configure request on the fixed server and asserts the generator-enable bit.
This is separate from requesting a nonzero BIASCTRL value. The DAC has no
hardware readback, so software tests do not prove the analog offset response.

## 5. Installing is a separate, controlled step

1. Stop acquisition and verify the exact target, firmware mode and build ID.
2. Transfer the candidate and checksums through the approved SSH route.
3. On the board, verify checksums, library resolution and `daphneServer --help`.
4. Preserve the previous application binary; stop `daphne.service` and verify
   it stopped. Never overwrite the running executable or launch a second
   hardware-owning server.
5. Install the candidate as `/usr/bin/daphneServer`; retain the existing service
   arguments and libraries unless their replacement was explicitly qualified.
6. Start `daphne-runtime.target`, inspect status/journal, and run the
   protocol/register checks. Starting only `daphne.service` does not restore
   the target's active state.

Important: the current systemd dependencies propagate an explicit server stop
to the runtime target and its other services. The next start can reload the
**same installed FPGA application**. Treat the update as a runtime maintenance
window, not a process-only restart preserving acquisition state. This was
observed on DAPHNE-015; no replacement firmware file was flashed.

This does not change MAC/IP settings, DHCP, SSH keys, U-Boot or partitions.
For a later OS image release, the current PetaLinux recipe packages a
**prebuilt, qualified runtime bundle**. A locally modified server must not
be labelled as the unchanged `77b39b7` RC1 binary to bypass that contract.
