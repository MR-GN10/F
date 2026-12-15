import os
from huggingface_hub import HfApi, hf_hub_download

BUCKET_ID = "Rdy7d3r/Rdy7d3r-r0x7d3r"
DEST = "./Rdy7d3r-r0x7d3r"
EXPECTED_FILES = 29
EXPECTED_BYTES = 229 * 1024 * 1024 * 1024  # ~229 GiB

os.makedirs(DEST, exist_ok=True)
api = HfApi()

# 1) Bucket tree list karo (recursive)
print("Fetching file list...")
tree = list(api.list_bucket_tree(repo_id=BUCKET_ID, repo_type="bucket", recursive=True))

# sirf files (type == "file") nikalo
files = [node for node in tree if getattr(node, "type", None) == "file"]
print(f"Found {len(files)} files, total {sum(f.size for f in files)/1e9:.2f} GB")

# 2) Har file download karo (resume supported)
done = 0
for f in files:
    local_path = os.path.join(DEST, f.path)
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    # already complete? skip
    if os.path.exists(local_path) and os.path.getsize(local_path) == f.size:
        done += 1
    else:
        hf_hub_download(
            repo_id=BUCKET_ID,
            filename=f.path,
            repo_type="bucket",
            local_dir=DEST,
            resume_download=True,
            token=None,
        )
        done += 1

    # live progress
    total_bytes = sum(
        os.path.getsize(os.path.join(DEST, x.path))
        for x in files
        if os.path.exists(os.path.join(DEST, x.path))
    )
    fpct = done * 100 / EXPECTED_FILES
    bpct = total_bytes * 100 / EXPECTED_BYTES
    print(f"\rFiles: {done}/{EXPECTED_FILES} ({fpct:.1f}%) | "
          f"Size: {bpct:.1f}% ({total_bytes/1e9:.1f} GB)", end="", flush=True)

print("\nDone.")
final_count = sum(len(fs) for _, _, fs in os.walk(DEST))
print(f"Final files: {final_count}/{EXPECTED_FILES}")
