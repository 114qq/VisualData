# Algorithms / 算法原理

## Language-neutral pipeline (draft pseudocode)
    encode(source, parameters):
        validate limits
        pack typed payload
        compress losslessly if beneficial
        optionally authenticate and encrypt
        add framing and error correction
        map symbols and add locators/calibration
        return image

    decode(image, parameters):
        validate image limits
        locate and rectify
        classify symbols with confidence
        correct errors and reassemble blocks
        verify integrity or authenticate/decrypt
        decompress with output bound
        parse and return exact bytes, or explicit failure

Actual framing must expose enough protected metadata to select decoding parameters. This is conceptual, not an interoperable format.

## Algorithm families
- Compression: Huffman, arithmetic coding, LZ77; compare actual byte counts and runtime.
- ECC: Reed–Solomon over finite fields; for an (n,k) RS code, 2e+v ≤ n-k permits correction of e errors and v known erasures under the code assumptions. Compare interleaving and block erasure recovery.
- Geometry: detect non-collinear fiducials, estimate homography, rectify and sample; reject degenerate fits.
- Classification: calibrate symbol prototypes, estimate distances/confidence, mark ambiguous cells as erasures.
- Security: use established AEAD and KDF, not custom cryptography.

## Documentation template
Problem; mathematical definitions; assumptions; inputs/outputs; derivation; pseudocode; complexity for the chosen implementation; failure cases; test vectors; measured results; references. Reference implementations are optional and non-normative.
