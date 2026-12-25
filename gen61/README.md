# GEN61 C99 runtime layer
Greenfield vtable-driven controller. The same controller source is intended for a deterministic host mock and an Android JNI/Camera2/Health Connect adapter.

## Layout
- include/: fixed-width ABI contract and controller API
- src/: production state machine
- tests/: synthetic-only fault-injection backend and executable Ghost runner

## Host build
cmake -S gen61 -B build/gen61
cmake --build build/gen61
ctest --test-dir build/gen61 --output-on-failure

The mock generates synthetic optical readings and synthetic records only; it never reads personal health data. Android permission grants and Health Connect writes require explicit on-device authorization. Host test success and Android ARM64 execution are separate acceptance gates.

The controller has an eight-entry bounded FIFO, monotonic plus wall-clock expiry, and one serialized writer operation per step. Callers must serialize controller API calls; concurrent calls are unsupported.


## Session cleanup fault containment
A partially opened platform session is not considered closed merely because the open call returned an error. If cleanup of a partial session also fails, the controller now enters `HSLL_CTRL_FAULTED` and retains the session handle for diagnosis rather than returning to READY and silently losing the handle. GT-025 covers this double-failure path. The runtime caller must stop/reinitialize only through an explicit recovery policy; no automatic retry is allowed while faulted.
