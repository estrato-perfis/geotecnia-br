"""Classificação por N_SPT (faixas da NBR 6484:2020, só os limites numéricos)."""

from __future__ import annotations

import math
import re

# Limite superior inclusivo de cada faixa; None é a faixa final, sem limite.
FAIXAS_AREIA = ((4, "Fofa"), (8, "Pouco compacta"), (18, "Medianamente compacta"), (40, "Compacta"), (None, "Muito compacta"))
FAIXAS_ARGILA = ((2, "Muito mole"), (5, "Mole"), (10, "Média"), (19, "Rija"), (30, "Muito rija"), (None, "Dura"))

_TIPOS = {
    "areia": FAIXAS_AREIA,
    "silte arenoso": FAIXAS_AREIA,
    "argila": FAIXAS_ARGILA,
    "silte argiloso": FAIXAS_ARGILA,
}
_FRACAO = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")


def classificar_nspt(tipo, n):
    """Classifica um solo pelo N_SPT.

    tipo: "areia" (ou "silte arenoso") para compacidade; "argila" (ou "silte argiloso") para consistência.
    n: número não negativo, ou texto em fração de golpes por penetração em cm (ex.: "30/12").
       Uma fração NÃO é extrapolada para N: o resultado vem com classe None e um aviso.

    Devolve um dicionário com tipo, n, classe, grandeza ("compacidade" ou "consistência") e aviso.
    """
    chave = str(tipo).strip().lower()
    if chave not in _TIPOS:
        raise ValueError(f"Tipo desconhecido: {tipo!r}. Use areia, silte arenoso, argila ou silte argiloso.")
    grandeza = "compacidade" if _TIPOS[chave] is FAIXAS_AREIA else "consistência"
    if isinstance(n, str):
        if _FRACAO.match(n):
            return {
                "tipo": chave, "n": None, "classe": None, "grandeza": grandeza,
                "aviso": f"{n.strip()} é fração de golpes por penetração (impenetrável ou recusa): não há N_SPT para classificar. Registre a fração como está.",
            }
        try:
            n = float(n.strip().replace(",", "."))
        except ValueError:
            raise ValueError(f"N_SPT inválido: {n!r}.") from None
    if isinstance(n, bool) or not isinstance(n, (int, float)) or not math.isfinite(n) or n < 0:
        raise ValueError(f"N_SPT inválido: {n!r}. Use um número maior ou igual a zero.")
    for limite, classe in _TIPOS[chave]:
        if limite is None or n <= limite:
            return {"tipo": chave, "n": n, "classe": classe, "grandeza": grandeza, "aviso": None}
    raise AssertionError("inalcançável")  # pragma: no cover
