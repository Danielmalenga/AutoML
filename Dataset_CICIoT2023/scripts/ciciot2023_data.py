
"""Carregador experimental CICIoT2023.
Mantém a base definitiva em modo somente leitura.
"""

from pathlib import Path
import numpy as np

N_REGISTROS = 21_054_202
N_ATRIBUTOS = 39
TAMANHO_BYTES = 6_779_453_236

DTYPE_ESPERADO = np.dtype([
    ("_row_id", "<i8"),
    ("Class", "u1"),
    ("classe_original", "u1"),
    ("atributos", "<f8", (39,))
])


def load_ciciot2023(arquivo):

    arquivo = Path(arquivo)

    if not arquivo.is_file():
        raise FileNotFoundError(arquivo)

    if arquivo.stat().st_size != TAMANHO_BYTES:
        raise ValueError("Tamanho da base divergente")

    dados = np.load(
        arquivo,
        mmap_mode="r",
        allow_pickle=False
    )

    if dados.shape != (N_REGISTROS,):
        raise ValueError("Quantidade de registros divergente")

    if dados.dtype != DTYPE_ESPERADO:
        raise ValueError("Estrutura NPY divergente")

    X = dados["atributos"]
    y = dados["Class"]
    ids = dados["_row_id"]

    assert X.shape == (N_REGISTROS, N_ATRIBUTOS)
    assert not X.flags.writeable
    assert not y.flags.writeable
    assert not ids.flags.writeable

    return X, y, ids
