import json
import numpy as np
from fixed_preflight import fixed_bits

image=np.zeros((100,100,3),np.uint8)
cases=[
    ('singular-homography',image,np.zeros((3,3)),64,0),
    ('nonfinite-homography',image,np.full((3,3),np.nan),64,0),
    ('unsupported-grid',image,np.eye(3),65,0),
    ('unsupported-rotation',image,np.eye(3),64,4),
    ('invalid-image-shape',np.zeros((100,100),np.uint8),np.eye(3),64,0),
]
for name,im,H,g,rot in cases:
    try:
        fixed_bits(im,H,g,rot)
        row=dict(case=name,accepted=True,pass_=False)
    except ValueError as exc:
        row=dict(case=name,accepted=False,reason=str(exc),pass_=True)
    print(json.dumps(row),flush=True)
    assert row['pass_'],name
