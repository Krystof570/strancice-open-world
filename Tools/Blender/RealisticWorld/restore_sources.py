"""Pack or restore an editable Blender source with small, checksum-verified Git blobs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


def split(source):
    digest=sha256()
    parts=[]
    with source.open("rb") as stream:
        index=0
        while block:=stream.read(2_000_000):
            name=f"{source.name}.part{index:02}"
            source.with_name(name).write_bytes(block)
            digest.update(block)
            parts.append({"file":name,"bytes":len(block),"sha256":sha256(block).hexdigest()})
            index+=1
    manifest={"file":source.name,"sha256":digest.hexdigest(),"parts":parts}
    source.with_suffix(source.suffix+".parts.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


def restore(manifest_path):
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    parent=manifest_path.parent
    output=parent/manifest["file"]
    pending=output.with_suffix(output.suffix+".restoring")
    digest=sha256()
    try:
        with pending.open("wb") as stream:
            for part in manifest["parts"]:
                block=(parent/part["file"]).read_bytes()
                if len(block)!=part["bytes"] or sha256(block).hexdigest()!=part["sha256"]:
                    raise ValueError(f"Incorrect part: {part['file']}")
                digest.update(block)
                stream.write(block)
        if digest.hexdigest()!=manifest["sha256"]:
            raise ValueError(f"Incorrect source digest: {output.name}")
        pending.replace(output)
    finally:
        pending.unlink(missing_ok=True)
    print(output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",type=Path,nargs="+")
    parser.add_argument("--split",action="store_true")
    args=parser.parse_args()
    for path in args.files:
        (split if args.split else restore)(path)
