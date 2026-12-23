"""Preflight for CICIoT2023 nested CV; no dataset scan, no fit, no freeze."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import sklearn
from sklearn.model_selection import RepeatedStratifiedKFold

SEED = 20261117


def old_hash(ids):
    return hashlib.sha256(
        np.asarray(sorted(map(int, ids)), dtype="<i8").tobytes()
    ).hexdigest()


def new_hash(ids):
    ordered = np.sort(np.asarray(ids, dtype="<i8"))
    return hashlib.sha256(memoryview(ordered).cast("B")).hexdigest()


def splits(X, y, seed):
    return RepeatedStratifiedKFold(
        n_splits=3, n_repeats=2, random_state=seed
    ).split(X, y)


def compare_folds(features, labels, ids, seed):
    marker = np.zeros((len(labels), 1), dtype=np.uint8)
    coverage = np.zeros((2, len(labels)), dtype=np.uint8)
    result = []
    for i, (a, b) in enumerate(zip(
        splits(features, labels, seed),
        splits(marker, labels, seed)
    )):
        tr, va = a
        assert np.array_equal(tr, b[0])
        assert np.array_equal(va, b[1])
        assert len(tr) + len(va) == len(labels)
        assert not np.intersect1d(tr, va).size
        for idx in (tr, va):
            assert old_hash(ids[idx]) == new_hash(ids[idx])
        coverage[i // 3, va] += 1
        result.append((tr, va))
    assert len(result) == 6
    assert np.all(coverage == 1)
    return result


def train_bounds(n):
    return (2*n//3, (2*n+2)//3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    meta = json.loads(args.manifest.read_text(encoding="utf-8"))
    assert meta["dataset"] == "CICIoT2023"
    assert meta["sha256"] == "911d394eefddd452b87482f9dd5cfc0e933d422759ab8ea42e875dd89ed1c323"
    assert (meta["registros"], meta["atributos"]) == (21054202, 39)
    n0, n1 = meta["Benign"], meta["Malicious"]
    assert (n0, n1) == (1092971, 19961231)
    assert n0 + n1 == meta["registros"]
    assert len(meta["atributos_preditores"]) == 39

    print("===== PROTOCOLO DE REFERÊNCIA =====")
    print("scikit-learn:", sklearn.__version__)
    print("Semente:", SEED)
    print("Folds externos: 3 x 2 = 6")
    print("Folds internos: 3 x 2 por externo = 36")
    print("Trials por fold externo: 30")
    print("\n===== LIMITES TEÓRICOS DE SUPORTE =====")

    outer = [train_bounds(n) for n in (n0, n1)]
    inner = [(train_bounds(lo)[0], train_bounds(hi)[1]) for lo, hi in outer]
    for label, a, b in zip(("Benign", "Malicious"), outer, inner):
        print(f"{label}: treino externo {a}; treino interno {b}")
    ratios = [outer[0][1]/outer[1][0], inner[0][1]/inner[1][0]]
    print("Razão máxima teórica no treino externo:", ratios[0])
    print("Razão máxima teórica no treino interno:", ratios[1])
    assert max(ratios) < 0.06
    print("Limite P3 0,06 e P2 0,10: PASS TEÓRICO")

    print("\n===== TESTE DE EQUIVALÊNCIA SINTÉTICO =====")
    rng = np.random.RandomState(SEED)
    labels = np.array([0]*32 + [1]*568, dtype=np.uint8)
    rng.shuffle(labels)
    features = rng.normal(size=(len(labels), 39))
    ids = np.arange(len(labels), dtype=np.int64)*3 + 17
    assert old_hash(ids[::-1]) == new_hash(ids[::-1])
    outer_splits = compare_folds(features, labels, ids, SEED)
    inner_count = 0
    for oi, (tr, va) in enumerate(outer_splits, 1):
        inner_count += len(compare_folds(
            features[tr], labels[tr], ids[tr], SEED+oi
        ))
    assert inner_count == 36
    print("Equivalência dos 6 folds externos: PASS")
    print("Equivalência dos 36 folds internos: PASS")
    print("Hashes de IDs e cobertura por repetição: PASS")

    print("\n===== ELEGIBILIDADE TEMPORAL =====")
    if "Time" not in meta["atributos_preditores"]:
        print("P5: BLOQUEADO, sem atributo Time no manifesto.")
        print("IAT não substitui timestamps absolutos.")
    else:
        print("P5: requer validação independente da cronologia.")
    print("\nDIAGNÓSTICO 9.7.1 CONCLUÍDO")
    print("Nenhum fold real fixado. Nenhum treinamento.")

if __name__ == "__main__":
    main()
