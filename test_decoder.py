import tempfile
from pathlib import Path
from decoder import decode_image, E, np, cv2
from make_vdcode import make_card

def main():
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"sample.png"
        for d in (b"", "VD码测试".encode(), bytes(range(256))*5, b"x"*3313):
            make_card(d,p)
            assert decode_image(p)==d
        for g in (64,96,128,192):
            for profile in (1,3):
                d=b"VisualData"
                m=np.array([list(map(int,r)) for r in E.V.encode(g,profile,d)["matrix"]],np.int8)
                cv2.imwrite(str(p),E.render(m))
                assert decode_image(p)==d
        cv2.imwrite(str(p),np.full((432,432),255,np.uint8))
        try:
            decode_image(p)
        except ValueError:
            pass
        else:
            raise AssertionError("blank accepted")
    print("12 round trips and one rejection passed")

if __name__=="__main__":
    main()
