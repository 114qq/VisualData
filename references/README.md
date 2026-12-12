# References / 参考资料

Starting bibliography; not a completed or independently verified prior-art review.

- C. E. Shannon, A Mathematical Theory of Communication (1948).
- D. A. Huffman, A Method for the Construction of Minimum-Redundancy Codes (1952).
- I. S. Reed and G. Solomon, Polynomial Codes over Certain Finite Fields (1960).
- ISO/IEC 18004: QR Code; consult applicable edition.
- ISO/IEC 23634: JAB Code; consult applicable edition.
- Hartley and Zisserman, Multiple View Geometry in Computer Vision, 2nd ed. (2004).
- RFC 1952 (GZIP), RFC 8878 (Zstandard), RFC 9106 (Argon2): https://www.rfc-editor.org/
- Existing implementations to investigate: https://github.com/zxing/zxing ; https://github.com/jabcode/jabcode ; https://www.ollydbg.de/Paperbak/

Record edition, source, access date, claims, limitations, license and patent questions. No novelty or freedom-to-operate claim is made.

## Information theory reading list

- [T001 bibliography and derivations](../foundations/T001-information-bits-entropy.md)
- [T002 bibliography and derivations](../foundations/T002-shannon-channel-capacity.md)
- Cover and Thomas, Elements of Information Theory, 2nd ed., Wiley, 2006.
- Polyanskiy, Poor and Verdú, Channel Coding Rate in the Finite Blocklength Regime (2010), https://doi.org/10.1109/TIT.2010.2043769

These bibliographic pointers are not a completed source audit.

## T003–T004 source audit (2026-12-12)

Opened and inspected: [RFC 1951](https://www.rfc-editor.org/rfc/rfc1951), [RFC 8878](https://www.rfc-editor.org/rfc/rfc8878), [RFC 7932](https://www.rfc-editor.org/rfc/rfc7932), [DENSO WAVE QR capacity](https://www.qrcode.com/en/about/version.html), [JAB Code repository](https://github.com/jabcode/jabcode). RFC update notices recorded in T003; full ISO standards and original Huffman/Ziv–Lempel papers not inspected (DOI access failed). See [T003](../foundations/T003-lossless-compression.md) and [T004](../foundations/T004-spatial-visual-information.md) for scope and limitations.

## T006–T007 source audit (2026-12-12)

Opened [RFC 5510](https://www.rfc-editor.org/rfc/rfc5510) (RS erasure-channel scheme), [NIST FIPS 197 landing page](https://csrc.nist.gov/pubs/fips/197/final) (AES publication metadata, not full PDF), and [Reed and Solomon 1960 publisher record](https://doi.org/10.1137/0108018) (full text access restricted). Textbook and Massey references are bibliographic pointers only. See [T006](../foundations/T006-finite-fields-polynomials.md) and [T007](../foundations/T007-reed-solomon.md) for independent derivations and limitations.

## T005–T008 source audit (2026-12-12)

Opened [DENSO WAVE capacity](https://www.qrcode.com/en/about/version.html), [Thonky tutorial index](https://www.thonky.com/qr-code-tutorial/), [Smith sampling theorem](https://www.dspguide.com/ch3/2.htm), and [Edmund Optics MTF](https://www.edmundoptics.com/knowledge-center/application-notes/optics/introduction-to-modulation-transfer-function/). Full ISO/IEC 18004 and ISO 12233 texts, individual Thonky subpages and Goodman textbook were not inspected. See [T005](../foundations/T005-qr-encoding-decoding.md) and [T008](../foundations/T008-image-sampling-optical-resolution.md). No conformance or physical measurement claim.

## T009–T010 source audit (2026-12-12)

Opened [OpenCV calibration documentation](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html), [Hartley–Zisserman book page](https://www.robots.ox.ac.uk/~vgg/hzbook/), [Boyd–Vandenberghe book page](https://web.stanford.edu/~boyd/cvxbook/) and [NIST confidence intervals](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm). RANSAC original DOI access failed; full textbook chapters and Deb book not inspected. See T009 and T010 for scope.

## M001–M002 source audit (2026-12-12)

Opened [DENSO QR capacity](https://www.qrcode.com/en/about/version.html), [PaperBack author page](https://www.ollydbg.de/Paperbak/) (scanner-oriented, author-reported performance, GPLv3; no code copied), [JAB Code repository](https://github.com/jabcode/jabcode) (color matrix and finder description). Retrieved [2006 multilevel barcode manuscript excerpt](https://cvml.unige.ch/publications/postscript/2006/TIFS-multilevel-2D-barcodes.pdf#page=10) showing print/scan example, and [2005 SPIE abstract mirror](https://www.academia.edu/112638456/Multilevel_2D_bar_codes_toward_high_capacity_storage_modules_for_multimedia_security_and_management), DOI 10.1117/12.586274. Full papers, standards, patents and implementation licenses beyond PaperBack author statement not audited. No novelty or freedom-to-operate claim.

## M003–M004 source audit (2026-12-12)

Retrieved [IEC ISO/IEC 23634 catalog](https://webstore.iec.ch/en/publication/75648), [BSI TR-03137 Part 2 Annex F excerpt](https://www.bsi.bund.de/SharedDocs/Downloads/EN/BSI/Publications/TechGuidelines/TR03137/BSI-TR-03137_Part2.pdf?__blob=publicationFile&v=1#page=63), [Bugert et al. 2024 abstract](https://library.imaging.org/ei/articles/36/3/MOBMU-312), [W3C CSS Color 4 conversion excerpt](https://www.w3.org/TR/2026/CRD-css-color-4-20261207/), [historical OpenCV Hu moments documentation](https://github.com/opencv/opencv_attic/blob/master/opencv/modules/imgproc/doc/structural_analysis_and_shape_descriptors.rst). Full standards and papers not inspected. Hu 1962 and Sharma 2005 DOI pointers, glyph codes and HCCB are unverified bibliographic leads. No patent or freedom-to-operate audit. Candidate derivations and examples are independent.

## M005–M006 source audit (2026-12-12)

Retrieved [Xerox US5449896A patent description](https://patents.google.com/patent/US5449896A/en), [BMVC 2002 camera reader excerpt](https://bmva-archive.org.uk/bmvc/2002/papers/60/full_60.pdf#page=2), [Dalal–Triggs CVPR 2005 excerpt](https://sites.cc.gatech.edu/classes/AY2016/cs4476_fall/proj5/papers/dalal_triggs_cvpr_2005.pdf#page=5), [VLFeat HOG conventions](https://www.vlfeat.org/api/hog.html), [Daugman 1985 publisher record](https://opg.optica.org/josaa/abstract.cfm?uri=josaa-2-7-1160) and [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/4020513/), [Turner 1986 abstract](https://pubmed.ncbi.nlm.nih.gov/3801538/). Full papers and patent claims/legal status not comprehensively reviewed. No freedom-to-operate or novelty conclusion. Mathematical examples are independent derivations, not reported measurements.

## M007–M008 source audit (2026-12-12)

Retrieved [Parikh and Jancke 2008 abstract and DOI metadata](https://www.scilit.com/publications/eb5b2a5ec75c5615614dc111e7f415b8), [Advances in Computers 2010 HCCB excerpt](https://www.sciencedirect.com/topics/computer-science/dimensional-barcodes), [Burt and Adelson 1983 original first-page excerpt](https://cs.nyu.edu/~fergus/teaching/comp_photo/readings/BurtAdelson1983-LaplacianPyramid.pdf#page=1), DOI 10.1109/TCOM.1983.1095851, [Mallat 1989 original first-page excerpt](https://pages.stern.nyu.edu/~dbackus/BCZ/time_series/Mallat_multiresolution_89.PDF#page=1), DOI 10.1109/34.192463, and [IEEE 2021 barcode localization abstract](https://ieeexplore.ieee.org/abstract/document/9434401). Full papers, HCCB specification, hierarchical barcode prior art and patent/legal status not comprehensively reviewed. H16/L2 are independent candidate designs, not results from these sources.

## M009–M010 source audit (2026-12-12)

Opened RFC Editor [RFC5510](https://www.rfc-editor.org/rfc/rfc5510) abstract (RS packet erasure, MDS) and [RFC6330](https://www.rfc-editor.org/rfc/rfc6330) abstract (RaptorQ fountain codes). Retrieved [Masnick/Wolf bibliographic record](https://dblp.org/rec/journals/tit/MasnickW67), DOI 10.1109/TIT.1967.1054054, and [abstract mirror](https://www.academia.edu/51882006/On_linear_unequal_error_protection_codes); [NASA multilevel ECC report excerpt](https://ntrs.nasa.gov/api/citations/19870008025/downloads/19870008025.pdf#page=54) on interleaving; [Imai/Hirakawa 1977 metadata and abstract](https://cir.nii.ac.jp/crid/1364233268344049280), DOI 10.1109/TIT.1977.1055718; [Morelos-Zaragoza et al. 2000 institutional abstract](https://scholarworks.sjsu.edu/ee_pub/30/), DOI 10.1109/26.823553. Full papers and RFC implementation details not comprehensively reviewed; no patent audit. Candidate profiles and capacity examples are independent designs, not published measurements.
