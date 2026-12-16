"""Compare frozen validation records; ignore only timing fields."""
import argparse,json
from pathlib import Path

def load(path):
    rows={}
    for line in Path(path).read_text().splitlines():
        row=json.loads(line)
        key=tuple(row[k] for k in ('seed','y','x'))
        if key in rows: raise ValueError(f'duplicate: {key}')
        rows[key]={k:v for k,v in row.items() if k not in ('seconds','base_seconds')}
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument('expected'); p.add_argument('actual')
    a=p.parse_args()
    expected,actual=load(a.expected),load(a.actual)
    if len(expected)!=48 or len(actual)!=48: raise SystemExit('expected 48 unique rows in each file')
    if expected.keys()!=actual.keys(): raise SystemExit('case keys differ')
    bad=[k for k in expected if expected[k]!=actual[k]]
    if bad: raise SystemExit(f'non-timing mismatches: {bad}')
    print('PASS: 48 unique cases, all non-timing fields equal')
if __name__=='__main__':main()
