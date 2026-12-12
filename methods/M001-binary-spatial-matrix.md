# M001 — Binary spatial matrix / 二进制空间矩阵编码

Status: candidate research design, not a standard or validated invention. Dependencies: T004–T010. Compare against standard QR and tiled QR, not just theoretical QR capacity.

## 1. Prior art / 已有技术
DENSO WAVE QR uses binary square modules, version-dependent structure and ECC. PaperBack stores files on printed dot matrices and targets scanner recovery; its author reports density dependent on printer/scanner resolution. These are relevant precedents, not proof of mobile-camera performance. Data Matrix and Aztec are additional baseline candidates; their normative specifications were not inspected. Do not copy third-party code or claim novelty. See references/README.md for audit.

## 2. Physical and mathematical model / 数学模型
A square cell of pitch s mm represents bit b∈{0,1}, with nominal linear reflectance targets μ0 (dark), μ1 (light). Render constant cell interiors. Observation y_i=a_i Σ_j h_ij μ_bj + c_i + ε_i, where h models blur and sampling, a illumination gain, c offset, ε noise. In the simplified independent Gaussian model with equal priors and common σ, threshold t=(μ0+μ1)/2 follows from equality of likelihoods; error Q((μ1−μ0)/(2σ)), Q(x)=Pr(Z>x), Z standard normal. Example μ0=.1, μ1=.9, σ=.1 yields Q(4)≈0.0000317, not a physical measurement. Blur and local illumination violate independence; measure spatial error maps. For unequal priors threshold shifts by σ² ln(P0/P1)/(μ1−μ0). Erase if |y−t|<δ; estimate error and erasure jointly.

## 3. Layout L0 / 空间布局
Define total square N×N modules including four-module white quiet zone on all sides; inner grid G=N−8, coordinates zero-based. Require G≥32. Reserve outer eight-cell ring of inner grid: data region rows/cols 8..G−9, D=(G−16)². Four 7×7 markers in inner-grid corners, each outer black border, white ring, black 3×3 center. Bottom-right center has white central cell to break rotational symmetry; test whether this survives blur. Ring remainder is white except timing and calibration/header cells. Timing: row 7 and col 7, indices 8..G−9, alternating dark/light starting dark; these do not intersect data. Calibration: row G−8, indices 8..G−9, alternating black/white. Header slots: all remaining ring cells excluding marker squares, timing, calibration, and a one-cell white separator around each marker (within ring); enumerate row-major. Require enough slots, otherwise reject. Header is always binary, even for M002. Markers and timing use fixed dark/light contrast; no reliance on image metadata.

Header proposal H0: 16-bit magic 0x5644, 8-bit layout revision=0, 8-bit method ID (1 or 2), 16-bit G, 8-bit alphabet bits, 8-bit ECC profile, 32-bit payload length in bytes, 16-bit header CRC (CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, xorout 0). Big endian, MSB first; 112 bits total, each repeated three times in three consecutive 112-slot groups. Majority vote then CRC; reject invalid, ambiguous, out-of-bounds or inconsistent fields. Remaining header slots white. Header CRC detects accidental corruption, not authenticity. Geometry must estimate G before header read; enumerate bounded candidate dimensions from timing and reject ambiguous valid hypotheses. Header repetition is a provisional baseline, not optimized. Require ≥336 slots. Fix allowed G=64,96,128,192 for first digital pilot (other sizes need explicit revision). Four corners determine H using marker centers at (3.5,3.5) etc in cell-edge coordinates; refine using timing and marker edges. Reject mirrored/rotated hypotheses unless unique valid header and integrity. No single-marker-loss guarantee.

## 4. Payload mapping / 编码算法
Profile 1: RS(255,223), GF(256), polynomial 0x11D, α=2, generator roots α^0..α^31, systematic parity as T005. Frame = payload bytes || SHA-256(payload) || zero padding to J×223; J=floor(D/2040). Payload length ≤J×223−32; require J≥1. No compression/encryption in this baseline; upstream codecs later explicitly identified by protocol. Interleave J blocks by byte position: for byte index 0..254, for block 0..J−1, emit byte. Serialize MSB first, place row-major in data region. Unused cells white. Optional mask/alternative permutation is a separate experiment, not silently applied. SHA-256 is integrity only, not authentication.

    ENCODE(payload,G):
        validate size and profile; construct header and frame
        split frame into 223-byte blocks; RS encode each
        interleave bytes; serialize bits MSB first
        draw fixed layout; write repeated header; fill data row-major
        return raster/vector with quiet zone
    DECODE(image):
        find marker candidates; estimate orientation, G and homography
        sample timing/calibration; reject insufficient contrast or ambiguity
        decode binary header majority and CRC; enforce bounds
        sample cell interiors; classify or erase
        group bits into bytes; any erased bit marks byte erasure
        inverse interleave; RS correct each block or fail
        extract payload by header length; verify SHA-256 and zero padding
        return exact bytes or explicit failure

Threshold candidates: global midpoint from pilots; local interpolated midpoint from calibration; adaptive threshold using neighborhood (risk biased by data pattern). Use robust median of central 50% of cell width, compare to full-cell mean. No invented detector success: locator implementation and tolerance remain experimental. Complexity O(G²) mapping/sampling plus image search and RS; memory bounded by image and allowed grid sizes.

## 5. Capacity / 容量
For total 100 mm square and G=192, N=200, s=.5 mm, D=176²=30976 bits. J=floor(30976/2040)=15, net payload=15×223−32=3313 bytes, 33.13 B/cm². 376 unused data bits. Includes quiet zone, ring, parity and hash; excludes optional compression. QR v40-L nominal 2953 byte capacity (different ECC and geometry); do not infer superiority. At G=64, D=2304, J=1, capacity191 bytes. Theoretical raw grid bound is not net payload.

Hand vector: byte 0xA6→10100110, dark/light mapping 0=dark,1=light; first eight data cells light,dark,light,dark,dark,light,light,dark. This is a mapping vector, not a complete RS codeword. CRC check vector ASCII 123456789→0x29B1. Empty payload SHA-256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. Full matrix vectors pending independent implementation.

## 6. Experiments / 可重复实验
Compare QR single/tiled, L0 global/local threshold, row-major vs interleaving, with identical payload bytes, area and capture conditions. Sweep G=64,96,128,192 at 100 mm; record actual pitch. Test all-zero, all-one, alternating, seeded uniform bytes and licensed multilingual prompts; report compression separately. Digital tests: exact roundtrip, rotations, perspective, blur, JPEG, crop, false marker, header corruption, malformed length. Physical: print ruler and calibration, randomize capture order, 0/30/60° tilt, two illumination conditions, multiple independent print/capture repeats. Record exact bytes, locator/header/ECC/integrity failures, bit/byte error, erasures, local sampling, latency. See shared pilot plan. Hypotheses: local threshold improves uneven light; interleaving mitigates bursts; larger markers trade area for recovery. No experiments executed.
