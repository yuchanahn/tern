# Exact method examples

`ti example` lists the available method names without starting a compiler or opening a project database. `ti help example` shows usage.

```text
ti example list.sort str.split str.join
```

List exact labels in the order you want. Duplicate labels are selected once. An unknown label rejects the whole request before compilation. The local command accepts no files, user code, remote, or project options.

On success, one JSON line (`ti.example.proof.v1`) includes each snippet and its input, observed stdout, stdout/stderr bytes and hex, invocation mode, and child exit. The list-sort examples distinguish an expression's returned copy from a bare statement's mutation and demonstrate tuple-key ASCII ties.

The command compiles only its built-in probe using fresh scratch copies of the installed compiler and runtime. It reports their SHA-256 values and uses the same expected-byte comparison as `ti check`; compilation, timeout, and mismatch failures emit no success receipt. No project database is opened or changed. The command does not bootstrap a missing compiler.
