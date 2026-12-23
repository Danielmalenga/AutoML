"""Freeze CICIoT2023 stratified folds using the v1.7 algorithm, without fitting."""
from pathlib import Path
import argparse
import hashlib
import json
import os

import numpy as np
import sklearn
from sklearn.model_selection import RepeatedStratifiedKFold

SEED = 20261117
REFERENCE = "99f1f5bc557622489f230cbc7085106df0e23201"
N = 21_054_202
COUNTS = (1_092_971, 19_961_231)
DATA_SHA = "911d394eefddd452b87482f9dd5cfc0e933d422759ab8ea42e875dd89ed1c323"
DATA_NAME = "CICIoT2023_binario_limpo.npy"
META_NAME = "manifesto_base_final_recuperada.json"
DTYPE = np.dtype([("_row_id", "<i8"), ("Class", "u1"),
                  ("classe_original", "u1"), ("atributos", "<f8", (39,))])
BLOCK_ROWS = 100_000
FEATURES = [
    "Header_Length", "Protocol Type", "Time_To_Live", "Rate",
    "fin_flag_number", "syn_flag_number", "rst_flag_number", "psh_flag_number",
    "ack_flag_number", "ece_flag_number", "cwr_flag_number", "ack_count",
    "syn_count", "fin_count", "rst_count", "HTTP", "HTTPS", "DNS", "Telnet",
    "SMTP", "SSH", "IRC", "TCP", "UDP", "DHCP", "ARP", "ICMP", "IGMP", "IPv",
    "LLC", "Tot sum", "Min", "Max", "AVG", "Std", "Tot size", "IAT",
    "Number", "Variance",
]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def read_identity(path, n, expected_sha, expected_counts):
    """Sequential read: hash the exact NPY and retain only IDs and binary labels."""
    digest = hashlib.sha256()
    ids = np.empty(n, dtype="<i8")
    labels = np.empty(n, dtype=np.uint8)
    with path.open("rb") as f:
        require(np.lib.format.read_magic(f) == (1, 0), "NPY version mismatch")
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(f)
        require(shape == (n,) and not fortran and dtype == DTYPE, "NPY layout mismatch")
        header_end = f.tell()
        f.seek(0)
        digest.update(f.read(header_end))
        for start in range(0, n, BLOCK_ROWS):
            stop = min(start + BLOCK_ROWS, n)
            raw = f.read((stop - start) * DTYPE.itemsize)
            require(len(raw) == (stop - start) * DTYPE.itemsize, "Truncated NPY")
            digest.update(raw)
            block = np.frombuffer(raw, dtype=DTYPE)
            ids[start:stop] = block["_row_id"]
            labels[start:stop] = block["Class"]
            require(np.all(ids[start+1:stop] > ids[start:stop-1]), "IDs not strictly increasing")
            require(start == 0 or ids[start] > ids[start-1], "IDs not strictly increasing at block boundary")
            require(np.all(labels[start:stop] <= 1), "Non-binary label")
        require(not f.read(1), "Unexpected trailing bytes")
    require(digest.hexdigest() == expected_sha, "Data SHA-256 mismatch")
    positives = int(np.count_nonzero(labels))
    require((n-positives, positives) == tuple(expected_counts), "Class counts mismatch")
    return ids, labels


def id_hash(ids):
    ordered = np.sort(np.asarray(ids, dtype="<i8"))
    return hashlib.sha256(memoryview(ordered).cast("B")).hexdigest()


def partition(ids, labels, tr, va):
    n = len(labels)
    require(len(tr) and len(va) and len(tr)+len(va) == n, "Invalid partition size")
    # The splitter yields ordered, unique positions; verify rather than assume.
    for idx in (tr, va):
        require(idx[0] >= 0 and idx[-1] < n and np.all(idx[1:] > idx[:-1]),
                "Invalid or repeated indices")
    membership = np.zeros(n, dtype=np.bool_)
    membership[tr] = True
    require(not membership[va].any(), "Train/validation overlap")
    positive = int(np.count_nonzero(labels[tr]))
    val_positive = int(np.count_nonzero(labels[va]))
    benign, val_benign = len(tr)-positive, len(va)-val_positive
    require(min(benign, positive, val_benign, val_positive) > 0, "Class missing")
    ratio = min(benign, positive)/max(benign, positive)
    require(benign < positive and ratio < 0.06, "Training ratio violates approved P3 lower bound")
    return {
        "train_ids_sha256": id_hash(ids[tr]),
        "validation_ids_sha256": id_hash(ids[va]),
        "train_rows": len(tr), "validation_rows": len(va),
        "train_benign": benign, "train_malicious": positive,
        "validation_benign": val_benign, "validation_malicious": val_positive,
        "train_minority_majority_ratio": ratio,
    }


def splits(labels, seed):
    marker = np.zeros((len(labels), 1), dtype=np.uint8)
    yield from RepeatedStratifiedKFold(n_splits=3, n_repeats=2,
                                      random_state=seed).split(marker, labels)


def records(ids, labels, progress=False):
    outer_seen = np.zeros((2, len(labels)), dtype=np.uint8)
    rec = []
    for oi, (tr, va) in enumerate(splits(labels, SEED), 1):
        outer_seen[(oi-1)//3, va] += 1
        r = {"outer_fold": oi, "repeat": (oi-1)//3+1,
             **partition(ids, labels, tr, va), "inner": []}
        inner_ids, inner_labels = ids[tr], labels[tr]
        inner_seen = np.zeros((2, len(tr)), dtype=np.uint8)
        for ii, (itr, iva) in enumerate(splits(inner_labels, SEED+oi), 1):
            inner_seen[(ii-1)//3, iva] += 1
            item = {"inner_index": ii, "repeat": (ii-1)//3+1,
                    **partition(inner_ids, inner_labels, itr, iva)}
            r["inner"].append(item)
            if progress:
                print(f"Outer {oi}/6 | inner {ii}/6: PASS", flush=True)
        require(len(r["inner"]) == 6 and np.all(inner_seen == 1), "Inner coverage mismatch")
        rec.append(r)
        if progress:
            print(f"Outer {oi}/6: PASS", flush=True)
    require(len(rec) == 6 and np.all(outer_seen == 1), "Outer coverage mismatch")
    return rec


def self_test():
    import tempfile
    rng = np.random.RandomState(SEED)
    labels = np.array([0]*32 + [1]*568, dtype=np.uint8)
    rng.shuffle(labels)
    ids = np.arange(len(labels), dtype="<i8")*3 + 17
    features = rng.normal(size=(len(labels), 39))
    data = np.zeros(len(labels), dtype=DTYPE)
    data["_row_id"], data["Class"], data["atributos"] = ids, labels, features
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"test.npy"
        np.save(path, data, allow_pickle=False)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        loaded_ids, loaded_labels = read_identity(path, len(ids), sha, (32, 568))
        require(np.array_equal(ids, loaded_ids) and np.array_equal(labels, loaded_labels),
                "NPY identity extraction failed")
        try:
            read_identity(path, len(ids), "0"*64, (32, 568))
        except RuntimeError as e:
            require("SHA-256 mismatch" in str(e), "Unexpected rejection")
        else:
            raise RuntimeError("Wrong hash accepted")
    rec = records(ids, labels)
    def old_hash(v):
        return hashlib.sha256(np.asarray(sorted(map(int,v)),dtype="<i8").tobytes()).hexdigest()
    def check(row, indices, yy, tr, va):
        require(row["train_ids_sha256"] == old_hash(indices[tr]), "Train hash mismatch")
        require(row["validation_ids_sha256"] == old_hash(indices[va]), "Validation hash mismatch")
        require(row["train_malicious"] == int(yy[tr].sum()) and
                row["validation_malicious"] == int(yy[va].sum()), "Class counts mismatch")
    outer = RepeatedStratifiedKFold(n_splits=3, n_repeats=2, random_state=SEED)
    for oi, (tr, va) in enumerate(outer.split(features, labels), 1):
        check(rec[oi-1], ids, labels, tr, va)
        inner = RepeatedStratifiedKFold(n_splits=3, n_repeats=2, random_state=SEED+oi)
        for ii, (itr, iva) in enumerate(inner.split(features[tr], labels[tr]), 1):
            check(rec[oi-1]["inner"][ii-1], ids[tr], labels[tr], itr, iva)
    # Negative test for disjointness.
    try:
        partition(ids, labels, np.arange(400), np.arange(399,599))
    except RuntimeError as e:
        require("overlap" in str(e), "Unexpected overlap rejection")
    else:
        raise RuntimeError("Overlapping partition accepted")
    print("NPY identity extraction and wrong-SHA rejection: PASS")
    print("6 outer / 36 inner folds, original ID hashes and counts: PASS")
    print("Coverage, disjointness and class support: PASS")
    print("SELF_TEST_PASS; no real folds or training")


def manifest(data_dir):
    from hashlib import sha256
    raw = (data_dir/META_NAME).read_bytes()
    meta = json.loads(raw)
    for key, value in {"dataset":"CICIoT2023", "cenario":"binario", "sha256":DATA_SHA,
                       "arquivo":DATA_NAME, "registros":N, "atributos":39,
                       "Benign":COUNTS[0], "Malicious":COUNTS[1]}.items():
        require(meta.get(key) == value, f"Manifest field mismatch: {key}")
    columns = meta["atributos_preditores"]
    require(columns == FEATURES, "Feature names/order differ from the validated manifest")
    require(not {"_row_id","Class","classe_original","Time"}.intersection(columns),
            "Unexpected metadata or time feature")
    ids, labels = read_identity(data_dir/DATA_NAME, N, DATA_SHA, COUNTS)
    print("Full data SHA-256, IDs and labels: PASS", flush=True)
    return {
        "release":"F1MACRO_v1_7_CICIoT2023",
        "reference_commit":REFERENCE,
        "seed":SEED,
        "scikit_learn":sklearn.__version__,
        "numpy":np.__version__,
        "rows":N,
        "classes":{"Benign":COUNTS[0],"Malicious":COUNTS[1]},
        "classes_encoding":{"Benign":0,"Malicious":1},
        "files_sha256":{DATA_NAME:DATA_SHA,META_NAME:sha256(raw).hexdigest()},
        "features":columns,
        "outer_cv":{"method":"RepeatedStratifiedKFold","n_splits":3,"n_repeats":2},
        "inner_cv":{"method":"RepeatedStratifiedKFold","n_splits":3,"n_repeats":2,"seed_rule":"SEED+outer_fold"},
        "p3_sampling_strategy":[0.06,0.30],
        "p2_sampling_strategy":0.10,
        "outer":records(ids,labels,progress=True),
        "temporal":[],
        "temporal_status":"BLOCKED_MISSING_VERIFIED_TIMESTAMP",
        "scope":"stratified P1-P4; P5 pending; not a protocol commitment",
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["self-test","freeze","audit"])
    p.add_argument("--data-dir", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.mode == "self-test":
        self_test()
        return
    require(sklearn.__version__ == "1.3.2" and np.__version__ == "1.26.4",
            "Use the pinned reference environment")
    require(args.data_dir is not None and args.output is not None, "Specify data and output paths")
    require(args.output.name == "split_manifest_ciciot2023.json", "Use separate CICIoT2023 manifest")
    if args.mode == "freeze":
        require(not args.output.exists(), "Manifest exists; no overwrite permitted")
    else:
        require(args.output.is_file(), "Frozen manifest missing")
    actual = manifest(args.data_dir)
    if args.mode == "freeze":
        # Write exclusively after all checks, never replace a prior manifest.
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(actual,f,indent=2,ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
    else:
        require(json.loads(args.output.read_text(encoding="utf-8")) == actual, "Frozen manifest mismatch")
    print(json.dumps({"status":"SPLITS_FROZEN" if args.mode == "freeze" else "STRATIFIED_AUDIT_PASS",
        "rows":N,"outer_folds":len(actual["outer"]),
        "inner_folds":sum(len(r["inner"]) for r in actual["outer"]),
        "max_train_ratio":max(r["train_minority_majority_ratio"] for o in actual["outer"] for r in [o,*o["inner"]]),
        "temporal_status":actual["temporal_status"],
        "manifest_sha256":hashlib.sha256(args.output.read_bytes()).hexdigest()}, indent=2))
    print("No model trained; no protocol commitment written.")


if __name__ == "__main__":
    main()
