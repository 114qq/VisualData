#!/usr/bin/env python3
"""Validate P02.6.6 capture JSONL metadata and referenced image bytes (stdlib only)."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, math, re, struct
from pathlib import Path, PurePosixPath

H64, H40 = re.compile(r"^[0-9a-f]{64}$"), re.compile(r"^[0-9a-f]{40}$")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
CAPACITY = {64: 191, 96: 637, 128: 1306, 192: 3313}
MIMES = {"image/jpeg", "image/png", "image/webp", "image/heic", "image/heif", "image/tiff", "image/x-adobe-dng", "image/avif"}
TOP = {"schema_version", "study_id", "capture_id", "trial_id", "independent_unit_id", "split", "captured_at_utc", "order_index", "target", "print", "capture", "image", "processing"}
ALLOWED = TOP | {"operator_alias", "notes"}
FIELDS = {
 "target": ({"target_id", "payload_sha256", "payload_bytes", "encoder_commit", "grid", "method", "profile", "cell_pitch_mm", "symbol_width_mm", "symbol_height_mm"}, {"target_id", "payload_sha256", "payload_bytes", "encoder_commit", "grid", "method", "profile", "cell_pitch_mm", "symbol_width_mm", "symbol_height_mm"}),
 "print": ({"print_instance_id", "printer_make_model", "technology", "resolution_dpi_x", "resolution_dpi_y", "media_description", "scale_mode", "measured_symbol_width_mm", "measured_symbol_height_mm"}, {"print_instance_id", "printer_make_model", "technology", "resolution_dpi_x", "resolution_dpi_y", "media_description", "scale_mode", "measured_symbol_width_mm", "measured_symbol_height_mm", "paper_weight_gsm", "color_mode", "print_date"}),
 "capture": ({"device_make", "device_model", "camera_module", "capture_app", "capture_app_version", "capture_session_id", "distance_mm", "yaw_deg", "pitch_deg", "roll_deg", "illumination_lux", "lux_meter_model", "focus_mode", "flash_mode"}, {"device_make", "device_model", "camera_module", "capture_app", "capture_app_version", "capture_session_id", "distance_mm", "yaw_deg", "pitch_deg", "roll_deg", "illumination_lux", "lux_meter_model", "focus_mode", "flash_mode", "exposure_time_s", "iso", "focal_length_35mm_mm", "white_balance", "stabilization", "camera_hdr", "temperature_c"}),
 "image": ({"path", "sha256", "bytes", "mime_type", "width_px", "height_px", "is_original"}, {"path", "sha256", "bytes", "mime_type", "width_px", "height_px", "is_original", "source_capture_id"}),
 "processing": ({"applied", "operations"}, {"applied", "operations"})
}

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def _int(x): return isinstance(x, int) and not isinstance(x, bool)
def _err(errors, line, field, msg): errors.append(f"line {line}: {field}: {msg}")
def _keys(obj, required, allowed, name, line, errors):
    if not isinstance(obj, dict): _err(errors, line, name, "must be an object"); return {}
    missing, extra = sorted(required-set(obj)), sorted(set(obj)-allowed)
    if missing: _err(errors, line, name, "missing keys: " + ", ".join(missing))
    if extra: _err(errors, line, name, "unsupported keys: " + ", ".join(extra))
    return obj
def _text(obj, key, name, line, errors):
    if not isinstance(obj.get(key), str) or not obj[key].strip(): _err(errors, line, f"{name}.{key}", "must be a non-empty string")
def _positive(obj, key, name, line, errors, zero=False):
    v=obj.get(key)
    if not _num(v) or (v < 0 if zero else v <= 0): _err(errors, line, f"{name}.{key}", "must be a finite " + ("non-negative" if zero else "positive") + " number")
def _timestamp(v):
    try: d=dt.datetime.fromisoformat(v.replace("Z", "+00:00")) if isinstance(v,str) else None
    except ValueError: return False
    return d is not None and d.tzinfo is not None and d.utcoffset()==dt.timedelta(0)
def _safe_relative(v):
    if not isinstance(v,str) or not v.strip(): return "must be a non-empty relative POSIX path"
    if "\\" in v or "\x00" in v: return "backslashes and NUL bytes are forbidden"
    if v.startswith("/") or re.match(r"^[A-Za-z]:",v): return "absolute paths are forbidden"
    if any(p in ("", ".", "..") for p in v.split("/")): return "empty, '.' and '..' path components are forbidden"
    return None
def _resolve(root, relative):
    bad=_safe_relative(relative)
    if bad: return None,bad
    try: p=(root.joinpath(*PurePosixPath(relative).parts)).resolve(strict=True)
    except FileNotFoundError: return None,"file does not exist"
    except (OSError,RuntimeError) as e: return None,f"cannot resolve file: {e}"
    try: p.relative_to(root.resolve())
    except ValueError: return None,"resolved file escapes the capture root"
    return (p,None) if p.is_file() else (None,"path is not a regular file")
def _hash(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def _dims(path,mime):
    if mime=="image/png":
        with path.open("rb") as f: h=f.read(24)
        if len(h)>=24 and h[:8]==b"\x89PNG\r\n\x1a\n" and h[12:16]==b"IHDR": return struct.unpack(">II",h[16:24])
        return False
    if mime!="image/jpeg": return None
    sof={0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF}
    with path.open("rb") as f:
        if f.read(2)!=b"\xff\xd8": return False
        while True:
            b=f.read(1)
            if not b: return False
            if b!=b"\xff": continue
            m=f.read(1)
            while m==b"\xff": m=f.read(1)
            if not m or m[0]==0xDA: return False
            marker=m[0]
            if marker in (0xD8,0xD9,0x01) or 0xD0<=marker<=0xD7:
                if marker==0xD9: return False
                continue
            raw=f.read(2)
            if len(raw)!=2: return False
            n=struct.unpack(">H",raw)[0]
            if n<2: return False
            if marker in sof:
                q=f.read(min(n-2,6))
                if len(q)<5: return False
                height,width=struct.unpack(">HH",q[1:5]); return width,height
            f.seek(n-2,1)

def validate_records(records, root, verify_images=True):
    errors=[]; warnings=[]; ids={}; paths={}; trials={}; originals={}; derived=[]
    units={}; print_splits={}; session_splits={}; targets={}; splits={}
    n_original=n_derived=n_files=n_dims=0
    for line,r in records:
        if not isinstance(r,dict): _err(errors,line,"record","must be an object"); continue
        _keys(r,TOP,ALLOWED,"record",line,errors)
        for k in ("schema_version","study_id","capture_id","trial_id","independent_unit_id"): _text(r,k,"record",line,errors)
        if r.get("schema_version")!="1.0": _err(errors,line,"schema_version","must be '1.0'")
        if r.get("study_id")!="P02.6.6": _err(errors,line,"study_id","must be 'P02.6.6'")
        if "operator_alias" in r and (not isinstance(r["operator_alias"],str) or not r["operator_alias"].strip()): _err(errors,line,"operator_alias","must be a non-empty pseudonym")
        if "notes" in r and (not isinstance(r["notes"],str) or len(r["notes"])>1000): _err(errors,line,"notes","must be a string of at most 1000 characters")
        for k in ("capture_id","trial_id","independent_unit_id"):
            if isinstance(r.get(k),str) and r[k] and not ID.fullmatch(r[k]): _err(errors,line,k,"contains unsupported characters or is too long")
        cid=r.get("capture_id")
        if isinstance(cid,str):
            if cid in ids: _err(errors,line,"capture_id",f"duplicate capture_id; first at line {ids[cid]}")
            else: ids[cid]=line
        if not _timestamp(r.get("captured_at_utc")): _err(errors,line,"captured_at_utc","must be an ISO-8601 UTC timestamp")
        if not _int(r.get("order_index")) or r["order_index"]<0: _err(errors,line,"order_index","must be a non-negative integer")
        split=r.get("split")
        if not isinstance(split,str) or split not in {"pilot","development","holdout","confirmatory"}: _err(errors,line,"split","must be pilot/development/holdout/confirmatory")
        else: splits[split]=splits.get(split,0)+1
        sub={}
        for name,(req,allowed) in FIELDS.items(): sub[name]=_keys(r.get(name),req,allowed,name,line,errors)
        t,p,c,i,proc=(sub[x] for x in ("target","print","capture","image","processing"))
        _text(t,"target_id","target",line,errors)
        if not isinstance(t.get("payload_sha256"),str) or not H64.fullmatch(t["payload_sha256"]): _err(errors,line,"target.payload_sha256","must be 64 lowercase hex characters")
        if not _int(t.get("payload_bytes")) or t["payload_bytes"]<=0: _err(errors,line,"target.payload_bytes","must be a positive integer")
        if not isinstance(t.get("encoder_commit"),str) or not H40.fullmatch(t["encoder_commit"]): _err(errors,line,"target.encoder_commit","must be a 40-character lowercase Git SHA")
        g=t.get("grid")
        if not _int(g) or g not in CAPACITY: _err(errors,line,"target.grid","must be 64, 96, 128 or 192")
        if not _int(t.get("method")) or t.get("method")!=1: _err(errors,line,"target.method","must be binary method 1")
        if not _int(t.get("profile")) or t.get("profile") not in (1,3): _err(errors,line,"target.profile","must be 1 or 3")
        for k in ("cell_pitch_mm","symbol_width_mm","symbol_height_mm"): _positive(t,k,"target",line,errors)
        if _int(t.get("payload_bytes")) and _int(g) and g in CAPACITY and t["payload_bytes"]>CAPACITY[g]: _err(errors,line,"target.payload_bytes",f"exceeds G{g} A0 capacity")
        if _num(t.get("cell_pitch_mm")) and _int(g):
            expected=(g+8)*t["cell_pitch_mm"]
            for k in ("symbol_width_mm","symbol_height_mm"):
                if _num(t.get(k)) and abs(t[k]-expected)>max(.02,expected*.002): _err(errors,line,f"target.{k}","must equal (grid + 8) * cell_pitch_mm within 0.2%")
        tid=t.get("target_id")
        if isinstance(tid,str) and tid:
            ident=tuple(t.get(k) for k in ("payload_sha256","payload_bytes","encoder_commit","grid","method","profile","cell_pitch_mm","symbol_width_mm","symbol_height_mm"))
            if tid in targets and targets[tid]!=ident: _err(errors,line,"target_id","has inconsistent frozen target metadata")
            targets[tid]=ident
        for k in ("print_instance_id","printer_make_model","media_description"): _text(p,k,"print",line,errors)
        if not isinstance(p.get("technology"),str) or p.get("technology") not in {"laser","inkjet","thermal","other","unknown"}: _err(errors,line,"print.technology","unsupported value")
        if not isinstance(p.get("scale_mode"),str) or p.get("scale_mode") not in {"actual_size","fit_to_page","unknown"}: _err(errors,line,"print.scale_mode","unsupported value")
        for k in ("resolution_dpi_x","resolution_dpi_y"):
            if not _int(p.get(k)) or p[k]<=0: _err(errors,line,f"print.{k}","must be a positive integer")
        for k in ("measured_symbol_width_mm","measured_symbol_height_mm"): _positive(p,k,"print",line,errors)
        if "paper_weight_gsm" in p: _positive(p,"paper_weight_gsm","print",line,errors)
        if "color_mode" in p: _text(p,"color_mode","print",line,errors)
        if "print_date" in p:
            try: dt.date.fromisoformat(p["print_date"])
            except (TypeError,ValueError): _err(errors,line,"print.print_date","must be an ISO-8601 date")
        pid=p.get("print_instance_id")
        if isinstance(pid,str) and isinstance(split,str):
            old=print_splits.setdefault(pid,split)
            if old!=split: _err(errors,line,"print_instance_id",f"leaks across splits {old}/{split}")
        for k in ("device_make","device_model","camera_module","capture_app","capture_app_version","capture_session_id","lux_meter_model","focus_mode","flash_mode"): _text(c,k,"capture",line,errors)
        _positive(c,"distance_mm","capture",line,errors); _positive(c,"illumination_lux","capture",line,errors,zero=True)
        for k,lo,hi in (("yaw_deg",-180,180),("pitch_deg",-90,90),("roll_deg",-180,180)):
            if not _num(c.get(k)) or not lo<=c[k]<=hi: _err(errors,line,f"capture.{k}",f"must be within [{lo}, {hi}]")
        for k in ("exposure_time_s","iso","focal_length_35mm_mm"):
            if k in c and c[k] is not None and (not _num(c[k]) or c[k]<=0): _err(errors,line,f"capture.{k}","must be positive or null")
        if "temperature_c" in c and c["temperature_c"] is not None and (not _num(c["temperature_c"]) or not -40<=c["temperature_c"]<=100): _err(errors,line,"capture.temperature_c","must be in [-40, 100] or null")
        if "white_balance" in c and not isinstance(c["white_balance"],str): _err(errors,line,"capture.white_balance","must be a string")
        for k in ("stabilization","camera_hdr"):
            if k in c and (not isinstance(c[k],str) or c[k] not in {"on","off","auto","unknown"}): _err(errors,line,f"capture.{k}","must be on/off/auto/unknown")
        sid=c.get("capture_session_id")
        if isinstance(sid,str) and isinstance(split,str):
            old=session_splits.setdefault(sid,split)
            if old!=split: _err(errors,line,"capture_session_id","leaks across splits")
        path=i.get("path")
        if isinstance(path,str):
            if path in paths: _err(errors,line,"image.path",f"duplicate; first at line {paths[path]}")
            else: paths[path]=line
        if not isinstance(i.get("sha256"),str) or not H64.fullmatch(i["sha256"]): _err(errors,line,"image.sha256","must be 64 lowercase hex characters")
        if not _int(i.get("bytes")) or i["bytes"]<=0: _err(errors,line,"image.bytes","must be a positive integer")
        if not isinstance(i.get("mime_type"),str) or i.get("mime_type") not in MIMES: _err(errors,line,"image.mime_type","unsupported camera-image MIME type")
        for k in ("width_px","height_px"):
            if not _int(i.get(k)) or i[k]<=0: _err(errors,line,f"image.{k}","must be a positive integer")
        if not isinstance(i.get("is_original"),bool): _err(errors,line,"image.is_original","must be boolean")
        if not isinstance(proc.get("applied"),bool): _err(errors,line,"processing.applied","must be boolean")
        ops=proc.get("operations")
        if not isinstance(ops,list) or any(not isinstance(x,str) or not x.strip() for x in ops): _err(errors,line,"processing.operations","must be an array of non-empty strings"); ops=[]
        original=i.get("is_original"); source=i.get("source_capture_id")
        if original is True:
            n_original+=1
            if proc.get("applied") is not False or ops: _err(errors,line,"processing","original must have applied=false and no operations")
            if "source_capture_id" in i: _err(errors,line,"image.source_capture_id","original must not set source_capture_id")
            tr=r.get("trial_id")
            if isinstance(tr,str):
                if tr in trials: _err(errors,line,"trial_id",f"duplicate original trial; first at line {trials[tr]}")
                else: trials[tr]=line
            if isinstance(cid,str): originals[cid]=r
        elif original is False:
            n_derived+=1
            if proc.get("applied") is not True or not ops: _err(errors,line,"processing","derived image needs applied=true and operations")
            if not isinstance(source,str) or not source.strip(): _err(errors,line,"image.source_capture_id","required for derived image")
            else: derived.append((line,r))
        unit=r.get("independent_unit_id")
        if isinstance(unit,str):
            ident=(pid if isinstance(pid,str) else "",sid if isinstance(sid,str) else "",split if isinstance(split,str) else "")
            if unit in units and units[unit]!=ident: _err(errors,line,"independent_unit_id","maps to inconsistent print/session/split")
            units[unit]=ident
        bad=_safe_relative(path)
        if bad: _err(errors,line,"image.path",bad)
        if verify_images and root is not None and not bad:
            file,problem=_resolve(root,path)
            if problem: _err(errors,line,"image.path",problem)
            else:
                size_ok=file.stat().st_size==i.get("bytes")
                if not size_ok: _err(errors,line,"image.bytes",f"declared {i.get('bytes')} but file has {file.stat().st_size}")
                hash_ok=_hash(file)==i.get("sha256")
                if not hash_ok: _err(errors,line,"image.sha256","sha256 does not match file bytes")
                if size_ok and hash_ok: n_files+=1
                dimensions=_dims(file,i.get("mime_type"))
                if dimensions is False: _err(errors,line,"image","file header is not a readable declared PNG/JPEG")
                elif dimensions is not None:
                    n_dims+=1
                    if dimensions!=(i.get("width_px"),i.get("height_px")): _err(errors,line,"image.dimensions",f"recorded dimensions {i.get('width_px')}x{i.get('height_px')} differ from file {dimensions[0]}x{dimensions[1]}")
    for line,r in derived:
        i=r.get("image",{}); src=originals.get(i.get("source_capture_id"))
        if src is None: _err(errors,line,"image.source_capture_id","does not reference an original in this manifest"); continue
        for k in ("trial_id","independent_unit_id","split"):
            if r.get(k)!=src.get(k): _err(errors,line,k,"derived record differs from its original")
        if r.get("target",{}).get("target_id")!=src.get("target",{}).get("target_id"): _err(errors,line,"target_id","derived record differs from its original")
    if not records: errors.append("manifest contains no records")
    if not verify_images: warnings.append("metadata-only validation: image existence, bytes, SHA-256 and dimensions were not checked")
    return {"ok":not errors,"records":len(records),"original_images":n_original,"derived_images":n_derived,"independent_units":len(units),"print_instances":len(print_splits),"split_counts":splits,"files_verified":n_files,"dimension_checks":n_dims,"warnings":warnings,"errors":errors}

def read_jsonl(path):
    rows=[]
    with path.open(encoding="utf-8") as f:
        for n,s in enumerate(f,1):
            if s.strip():
                try: rows.append((n,json.loads(s)))
                except json.JSONDecodeError as e: raise ValueError(f"line {n}: invalid JSON: {e.msg}") from e
    return rows

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest",type=Path); ap.add_argument("--root",type=Path,default=None)
    ap.add_argument("--metadata-only",action="store_true",help="skip image existence/size/hash/dimension checks")
    a=ap.parse_args(argv)
    try: rows=read_jsonl(a.manifest)
    except (OSError,ValueError) as e:
        print(json.dumps({"ok":False,"errors":[str(e)]},ensure_ascii=False,indent=2)); return 2
    root=None if a.metadata_only else (a.root or a.manifest.parent)
    result=validate_records(rows,root,not a.metadata_only)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
    return 0 if result["ok"] else 1

if __name__=="__main__": raise SystemExit(main())
