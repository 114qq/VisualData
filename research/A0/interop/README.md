# M001 cross-language interoperability pilots

This directory holds independent implementations and fixtures for checking that the same M001 revision-0 payload produces the same intermediate bytes and canonical matrix in different languages.

## JavaScript encoder pilot

See [javascript/README.md](javascript/README.md). It is a dependency-free JavaScript encoder using Web Crypto SHA-256, with no imports from the Python implementation.

The Python reference generator [generate_python_boundary_vectors.py](generate_python_boundary_vectors.py) imports the pinned A0.1 `verify.py` and emits 32 boundary fixtures for JavaScript comparison. The generated JSON records the exact source commit and stage digests. It is a fixture generator, not an alternative encoder.

The first pilot is encoder-only. It does not establish decoder interoperability, image decoding, print/camera reliability, encryption, or a frozen public standard. A second independent reviewer should inspect the code and reproduce the tests from a clean checkout before any stronger interoperability claim is made.
