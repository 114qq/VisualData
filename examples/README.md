# P0 sample

Generate the actual card from prompt.txt: `python make_vdcode.py examples/prompt.txt card.png` from repository root. Decode: `python decoder.py card.png`. Run `python test_decoder.py`. Local execution passed 12 round trips and one blank rejection, and recovered the 736-byte prompt exactly. See P0-results.json. The local PNG is not uploaded by this text-only connector. No physical or external AI test yet.
