#!/usr/bin/env python3
"""Verificação independente e reproduzível do modelo da frente do Eduardo (#5, #8, #11).

Escopo:
- Conferência aritmética do índice de saúde H (0-100), fronteiras e qualidade de dado (#5).
- Conferência de regressão linear simples (OLS), critério de risco elevado e limites (#8).
- Conferência de classificação (#7) e priorização P1-P4 sem contagem dupla (#11).

Separação explícita de dados:
- Cenários base reproduzem o contrato negociado com Davi (#4/#6), com filas separadas por instante
  (10:05 para o fechamento das 10:00 e 11:05 para o fechamento incompleto das 11:00).
- Quando `dados/ativos_simulados.csv` e `dados/historico_simulado.csv` estiverem integrados ao
  repositório, o script também confere a presença/leitura básica desses arquivos.
- Fixtures de borda (cobertura incompleta, janela desatualizada, mascaramento e domínio inválido)
  são casos sintéticos de estresse explicitamente separados dos CSVs da equipe.

Usa exclusivamente a biblioteca padrão do Python.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional


JANELA_MIN = 60
VERIFICACOES_PREVISTAS = 10
IDADE_MAX_MIN = 60
PESO_INDISPONIBILIDADE = 0.6
PESO_FALHAS = 0.4
LIMIAR_BETA_RISCO_ELEVADO = -5.0


@dataclass(frozen=True)
class ObservacaoJanela:
    ativo_id: str
    tipo: str
    criticidade: str  # "alta", "media", "baixa"
    indisponibilidade_min: Optional[int]
    verificacoes_previstas: int
    verificacoes_validas: int
    verificacoes_falhas: Optional[int]
    idade_janela_min: int
    abertura_iso: str = "2026-11-30T10:00:00-03:00"
    falha_severa_confirmada: bool = False
    serie_h_comparavel: Optional[tuple[float, ...]] = None


def calcular_indice_saude(obs: ObservacaoJanela) -> tuple[Optional[float], str, str]:
    """Calcula H (0-100) sem arredondar, retornando (H, qualidade_dado, motivo)."""
    if obs.verificacoes_previstas != VERIFICACOES_PREVISTAS:
        raise ValueError(
            f"verificacoes_previstas deve ser {VERIFICACOES_PREVISTAS}, recebido {obs.verificacoes_previstas}"
        )
    if obs.verificacoes_validas < 0 or obs.verificacoes_validas > obs.verificacoes_previstas:
        raise ValueError(
            f"verificacoes_validas fora do domínio [0, {obs.verificacoes_previstas}]: {obs.verificacoes_validas}"
        )
    if obs.idade_janela_min < 0:
        raise ValueError(f"idade_janela_min negativa: {obs.idade_janela_min}")

    if obs.indisponibilidade_min is not None:
        if not (0 <= obs.indisponibilidade_min <= JANELA_MIN):
            raise ValueError(
                f"indisponibilidade_min fora do domínio [0, {JANELA_MIN}]: {obs.indisponibilidade_min}"
            )
    if obs.verificacoes_falhas is not None:
        if not (0 <= obs.verificacoes_falhas <= obs.verificacoes_validas):
            raise ValueError(
                f"verificacoes_falhas ({obs.verificacoes_falhas}) fora de [0, {obs.verificacoes_validas}]"
            )

    if obs.idade_janela_min > IDADE_MAX_MIN:
        return None, "desatualizada", f"janela com idade {obs.idade_janela_min} min (> {IDADE_MAX_MIN} min)"
    if obs.verificacoes_validas < obs.verificacoes_previstas:
        return (
            None,
            "insuficiente",
            f"cobertura incompleta ({obs.verificacoes_validas}/{obs.verificacoes_previstas} verificações válidas)",
        )
    if obs.indisponibilidade_min is None or obs.verificacoes_falhas is None:
        return None, "insuficiente", "campos de indisponibilidade ou falhas ausentes"

    penalidade_indisp = 100.0 * (obs.indisponibilidade_min / JANELA_MIN)
    penalidade_falhas = 100.0 * (obs.verificacoes_falhas / obs.verificacoes_validas)
    h = 100.0 - PESO_INDISPONIBILIDADE * penalidade_indisp - PESO_FALHAS * penalidade_falhas
    return h, "valida", "janela completa e atual (10/10)"


def classificar_condicao(
    h: Optional[float], falha_severa_confirmada: bool
) -> tuple[str, str]:
    """Classifica condição usando H sem arredondar e sobreposição de falha severa (#7)."""
    if falha_severa_confirmada:
        return "critica", "sobreposição por falha funcional severa confirmada sem restabelecimento"
    if h is None:
        return "indeterminada", "H nulo por ausência, incompletude ou atraso da telemetria"
    if h >= 80.0:
        return "normal", f"H={h:.2f} >= 80"
    if h >= 50.0:
        return "atencao", f"50 <= H={h:.2f} < 80"
    return "critica", f"H={h:.2f} < 50"


def ajustar_regressao_linear(tempos: Iterable[float], valores_h: Iterable[float]) -> dict[str, float]:
    """Ajusta reta OLS H(t) = beta0 + beta1 * t com biblioteca padrão."""
    xs = [float(t) for t in tempos]
    ys = [float(y) for y in valores_h]
    n = len(xs)
    if n != len(ys) or n < 2:
        raise ValueError("São necessários pelo menos 2 pares (t, H) de mesmo tamanho.")

    t_bar = sum(xs) / n
    h_bar = sum(ys) / n
    s_tt = sum((x - t_bar) ** 2 for x in xs)
    if s_tt == 0.0:
        raise ValueError("Série degenerada: todos os instantes t são iguais.")

    s_th = sum((x - t_bar) * (y - h_bar) for x, y in zip(xs, ys))
    beta1 = s_th / s_tt
    beta0 = h_bar - beta1 * t_bar

    residuos = [y - (beta0 + beta1 * x) for x, y in zip(xs, ys)]
    sse = sum(r ** 2 for r in residuos)
    sst = sum((y - h_bar) ** 2 for y in ys)
    r2 = 1.0 - (sse / sst) if sst > 0.0 else 1.0

    return {
        "n": float(n),
        "t_bar": t_bar,
        "h_bar": h_bar,
        "s_tt": s_tt,
        "s_th": s_th,
        "beta1": beta1,
        "beta0": beta0,
        "sse": sse,
        "r2": r2,
    }


def avaliar_risco_progressao(serie_h: Optional[tuple[float, ...]]) -> tuple[str, Optional[float]]:
    """Avalia risco qualitativo de progressão sem reutilizar falha atual como risco.

    Política principal (#8/#11):
    - `elevado`: 3 janelas comparáveis, duas quedas adjacentes (delta1 < 0 e delta2 < 0)
      e beta1 <= -5,0 pontos/h.
    - `indeterminado`: série com menos de 3 janelas comparáveis.
    - `nao_elevado`: série de 3 janelas que não satisfaz os critérios de risco elevado.
    """
    if serie_h is None or len(serie_h) < 3:
        return "indeterminado", None
    ultimas_3 = serie_h[-3:]
    quedas = [ultimas_3[1] - ultimas_3[0], ultimas_3[2] - ultimas_3[1]]
    modelo = ajustar_regressao_linear([0, 1, 2], ultimas_3)
    if quedas[0] < 0 and quedas[1] < 0 and modelo["beta1"] <= LIMIAR_BETA_RISCO_ELEVADO:
        return "elevado", modelo["beta1"]
    return "nao_elevado", modelo["beta1"]


def prever_linear(modelo: dict[str, float], t_alvo: float) -> tuple[float, bool]:
    """Retorna (H_previsto, fora_do_dominio_0_100)."""
    y_hat = modelo["beta0"] + modelo["beta1"] * t_alvo
    return y_hat, (y_hat < 0.0 or y_hat > 100.0)


def recomendar_acao(
    condicao: str, risco_progressao: str, criticidade: str
) -> tuple[str, str, bool, str]:
    """Política principal (#11) alinhada com Eduardo Codex:

    - P1 (Priorizar atendimento): toda condição crítica (inclusive criticidade baixa).
    - P2 (Programar manutenção): atenção com criticidade alta OU risco elevado.
    - P3 (Inspecionar): indeterminada, demais atenções, ou normal com risco elevado.
    - P4 (Monitorar): demais normais.
    """
    if condicao == "critica":
        return (
            "P1",
            "Priorizar atendimento",
            True,
            f"toda condição crítica recebe P1 (criticidade {criticidade})",
        )

    if condicao == "atencao":
        if criticidade == "alta" or risco_progressao == "elevado":
            return (
                "P2",
                "Programar manutenção",
                True,
                f"atenção com criticidade {criticidade} e risco {risco_progressao}",
            )
        return (
            "P3",
            "Inspecionar",
            True,
            f"demais atenções (criticidade {criticidade}, risco {risco_progressao})",
        )

    if condicao == "indeterminada":
        return (
            "P3",
            "Inspecionar",
            True,
            f"condição indeterminada (telemetria ausente/incompleta/atrasada; criticidade {criticidade})",
        )

    # condicao == "normal"
    if risco_progressao == "elevado":
        return (
            "P3",
            "Inspecionar",
            True,
            "condição normal com risco elevado de progressão exige inspeção preventiva",
        )
    return (
        "P4",
        "Monitorar",
        False,
        f"condição normal sem risco elevado (risco {risco_progressao})",
    )


ORDEM_PRIORIDADE = {"P1": 1, "P2": 2, "P3": 3, "P4": 4}
ORDEM_CRITICIDADE = {"alta": 1, "media": 2, "baixa": 3}


def chave_ordenacao(item: dict) -> tuple:
    """Desempate determinístico sem reusar H nem tendência:
    (prioridade, criticidade desc., abertura mais antiga, ativo_id).
    """
    return (
        ORDEM_PRIORIDADE[item["prioridade"]],
        ORDEM_CRITICIDADE[item["criticidade"]],
        item["abertura_iso"],
        item["ativo_id"],
    )


def avaliar_observacao(obs: ObservacaoJanela) -> dict:
    h, qual, _ = calcular_indice_saude(obs)
    cond, _ = classificar_condicao(h, obs.falha_severa_confirmada)
    risco, beta1 = avaliar_risco_progressao(obs.serie_h_comparavel)
    prio, acao, conf_humana, motivo = recomendar_acao(cond, risco, obs.criticidade)
    return {
        "ativo_id": obs.ativo_id,
        "h": h,
        "qualidade": qual,
        "condicao": cond,
        "criticidade": obs.criticidade,
        "risco": risco,
        "beta1": beta1,
        "prioridade": prio,
        "acao": acao,
        "confirmacao_humana": conf_humana,
        "abertura_iso": obs.abertura_iso,
        "motivo": motivo,
    }


def conferir_csvs_se_disponiveis() -> None:
    raiz = Path(__file__).resolve().parents[3]
    ativos_csv = raiz / "dados" / "ativos_simulados.csv"
    hist_csv = raiz / "dados" / "historico_simulado.csv"
    if ativos_csv.exists() and hist_csv.exists():
        with ativos_csv.open(encoding="utf-8", newline="") as f:
            ativos = list(csv.DictReader(f))
        with hist_csv.open(encoding="utf-8", newline="") as f:
            eventos = list(csv.DictReader(f))
        print(
            f"\n=== 5. CSVs DE DAVI DETECTADOS NO REPO ===\n"
            f"  ativos_simulados.csv: {len(ativos)} registros; historico_simulado.csv: {len(eventos)} eventos."
        )
    else:
        print(
            "\n=== 5. CSVs DE DAVI NO WORKTREE ===\n"
            "  dados/ativos_simulados.csv e dados/historico_simulado.csv ainda não foram integrados à main; "
            "verificação executada sobre os registros acordados no contrato ORCA."
        )


def executar_verificacao() -> None:
    print("=== 1A. FILA DAS 10:05 (FECHAMENTO 10:00, IDADE 5 MIN — CONTRATO #4/#6) ===")
    fila_1005_obs = [
        ObservacaoJanela(
            ativo_id="CFTV-SIM-01",
            tipo="CFTV",
            criticidade="media",
            indisponibilidade_min=0,
            verificacoes_previstas=10,
            verificacoes_validas=10,
            verificacoes_falhas=0,
            idade_janela_min=5,
            abertura_iso="2026-11-30T10:00:00-03:00",
            serie_h_comparavel=None,  # sem série de 3 janelas -> risco indeterminado
        ),
        ObservacaoJanela(
            ativo_id="PMV-SIM-01",
            tipo="PMV",
            criticidade="alta",
            indisponibilidade_min=12,
            verificacoes_previstas=10,
            verificacoes_validas=10,
            verificacoes_falhas=3,
            idade_janela_min=5,
            abertura_iso="2026-11-30T10:00:00-03:00",
            serie_h_comparavel=(94.0, 86.0, 76.0),  # 3 janelas -> risco elevado
        ),
        ObservacaoJanela(
            ativo_id="SAT-SIM-01",
            tipo="SAT",
            criticidade="alta",
            indisponibilidade_min=54,
            verificacoes_previstas=10,
            verificacoes_validas=10,
            verificacoes_falhas=9,
            idade_janela_min=5,
            abertura_iso="2026-11-30T10:00:00-03:00",
            serie_h_comparavel=None,  # sem série de 3 janelas -> risco indeterminado (não converter falha em risco)
        ),
    ]

    res_1005 = sorted((avaliar_observacao(o) for o in fila_1005_obs), key=chave_ordenacao)
    assert [r["ativo_id"] for r in res_1005] == ["SAT-SIM-01", "PMV-SIM-01", "CFTV-SIM-01"]
    assert res_1005[0]["prioridade"] == "P1" and res_1005[0]["risco"] == "indeterminado" and res_1005[0]["h"] == 10.0
    assert res_1005[1]["prioridade"] == "P2" and res_1005[1]["risco"] == "elevado" and res_1005[1]["h"] == 76.0
    assert res_1005[2]["prioridade"] == "P4" and res_1005[2]["risco"] == "indeterminado" and res_1005[2]["h"] == 100.0
    for pos, r in enumerate(res_1005, start=1):
        print(
            f"  #{pos} [{r['prioridade']}] {r['ativo_id']} | H={r['h']:.2f} ({r['qualidade']}) "
            f"| cond={r['condicao']} | crit={r['criticidade']} | risco={r['risco']} -> {r['acao']}"
        )

    print("\n=== 1B. INSTANTE SEPARADO DAS 11:05 (PMV-TEL-1100 INCOMPLETO ÀS 11:00 — CONTRATO #6) ===")
    pmv_1105 = avaliar_observacao(
        ObservacaoJanela(
            ativo_id="PMV-TEL-1100",
            tipo="PMV",
            criticidade="alta",
            indisponibilidade_min=None,
            verificacoes_previstas=10,
            verificacoes_validas=0,
            verificacoes_falhas=None,
            idade_janela_min=5,
            abertura_iso="2026-11-30T11:00:00-03:00",
            serie_h_comparavel=None,
        )
    )
    assert pmv_1105["h"] is None and pmv_1105["condicao"] == "indeterminada"
    assert pmv_1105["prioridade"] == "P3" and pmv_1105["acao"] == "Inspecionar"
    print(
        f"  [{pmv_1105['prioridade']}] {pmv_1105['ativo_id']} | H=nulo ({pmv_1105['qualidade']}) "
        f"| cond={pmv_1105['condicao']} | crit={pmv_1105['criticidade']} | risco={pmv_1105['risco']} -> {pmv_1105['acao']}"
    )

    print("\n=== 2. FIXTURES DE BORDA E ESTRESSE (SEPARADAS DOS CSVs DE DAVI) ===")
    for h_teste, esperado in [
        (80.0, "normal"),
        (79.99, "atencao"),
        (50.0, "atencao"),
        (49.99, "critica"),
        (0.0, "critica"),
    ]:
        cond, _ = classificar_condicao(h_teste, False)
        assert cond == esperado
    print("  Fronteiras exatas sem arredondamento (80.0, 79.99, 50.0, 49.99, 0.0): OK")

    # Crítica com criticidade baixa -> P1 pela política principal
    prio_cb, acao_cb, _, _ = recomendar_acao("critica", "indeterminado", "baixa")
    assert prio_cb == "P1" and acao_cb == "Priorizar atendimento"
    print("  Condição crítica com criticidade baixa -> P1 (Priorizar atendimento): OK")

    # Cobertura incompleta (2/10 sem falha) -> H nulo, indeterminada, P3
    res_inc = avaliar_observacao(ObservacaoJanela("FIX-CFTV-INC", "CFTV", "media", 0, 10, 2, 0, 5))
    assert res_inc["h"] is None and res_inc["condicao"] == "indeterminada" and res_inc["prioridade"] == "P3"
    print("  Fixture cobertura incompleta (2/10, u=0, f=0): H=nulo, indeterminada -> P3 (OK)")

    # Janela desatualizada (> 60 min) -> H nulo, indeterminada, P3
    res_old = avaliar_observacao(ObservacaoJanela("FIX-CFTV-OLD", "CFTV", "media", 0, 10, 10, 0, 61))
    assert res_old["h"] is None and res_old["condicao"] == "indeterminada" and res_old["prioridade"] == "P3"
    print("  Fixture janela desatualizada (idade=61 min): H=nulo, indeterminada -> P3 (OK)")

    # Mascaramento evitado por sobreposição de falha severa confirmada -> P1
    obs_mask = ObservacaoJanela(
        "FIX-PMV-MASK", "PMV", "alta", 6, 10, 10, 10, 5, falha_severa_confirmada=True
    )
    h_mask, _, _ = calcular_indice_saude(obs_mask)
    res_mask = avaliar_observacao(obs_mask)
    assert abs(h_mask - 54.0) < 1e-9
    assert classificar_condicao(h_mask, False)[0] == "atencao"
    assert res_mask["condicao"] == "critica" and res_mask["prioridade"] == "P1"
    print(f"  Fixture mascaramento (u=6, f=10/10): H={h_mask:.1f} -> override=critica -> P1 (OK)")

    # Entradas fora de domínio rejeitadas
    for bad in [
        ObservacaoJanela("FIX-ERR-1", "SAT", "alta", 65, 10, 10, 0, 5),
        ObservacaoJanela("FIX-ERR-2", "SAT", "alta", 10, 10, 8, 9, 5),
        ObservacaoJanela("FIX-ERR-3", "SAT", "alta", -1, 10, 10, 0, 5),
    ]:
        try:
            calcular_indice_saude(bad)
            raise AssertionError(f"Entrada inválida deveria falhar: {bad.ativo_id}")
        except ValueError:
            pass
    print("  Fixture validação de domínio (u>60, f>v, u<0): rejeitadas com ValueError (OK)")

    print("\n=== 3. CONFERÊNCIA DE TENDÊNCIA E REGRESSÃO LINEAR SIMPLES (#8) ===")
    serie_pmv_obs = [
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 6, 10, 10, 0, 5),
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 6, 10, 10, 2, 5),
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 12, 10, 10, 3, 5),
    ]
    hs_pmv = tuple(calcular_indice_saude(o)[0] for o in serie_pmv_obs)
    assert hs_pmv == (94.0, 86.0, 76.0)

    mod_t012 = ajustar_regressao_linear([0, 1, 2], hs_pmv)
    mod_t123 = ajustar_regressao_linear([1, 2, 3], hs_pmv)
    quedas_adjacentes = [hs_pmv[i + 1] - hs_pmv[i] for i in range(len(hs_pmv) - 1)]
    risco_pmv, beta_pmv = avaliar_risco_progressao(hs_pmv)
    assert quedas_adjacentes == [-8.0, -10.0]
    assert risco_pmv == "elevado" and abs(beta_pmv - (-9.0)) < 1e-9
    assert abs(mod_t012["beta0"] - (283.0 / 3.0)) < 1e-9

    h3_t012, fora3 = prever_linear(mod_t012, 3.0)
    h11_t012, fora11 = prever_linear(mod_t012, 11.0)
    h0_t123, fora0_t123 = prever_linear(mod_t123, 0.0)
    assert abs(h3_t012 - (202.0 / 3.0)) < 1e-9 and not fora3
    assert h11_t012 < 0.0 and fora11
    assert h0_t123 > 100.0 and fora0_t123
    print(
        f"  PMV H=[94, 86, 76] em t=[0,1,2]: beta1={mod_t012['beta1']:.2f} pts/h, "
        f"beta0={mod_t012['beta0']:.2f}, R2={mod_t012['r2']:.4f}, quedas={quedas_adjacentes}, risco={risco_pmv}"
    )
    print(
        f"  Projeções ilustrativas (t=[0,1,2]): H(3)={h3_t012:.2f} (+1h), "
        f"H(11)={h11_t012:.2f} (fora <0); sensibilidade t=[1,2,3]: H(0)={h0_t123:.2f} (fora >100)"
    )

    for h_meio in (94.0, 86.0, 76.0):
        m = ajustar_regressao_linear([0, 1, 2], [94.0, h_meio, 76.0])
        assert abs(m["beta1"] - (-9.0)) < 1e-9
    print("  Fragilidade n=3: H2 em {94, 86, 76} mantém beta1=-9.00 pts/h (peso zero no ponto central)")

    print("\n=== 4. MESMA CONDIÇÃO (H=76, ATRASO 5 MIN, RISCO INDETERMINADO CONTROLADO) (#11) ===")
    par_controlado = [
        avaliar_observacao(
            ObservacaoJanela(
                ativo_id="CFTV-HIST-H76",
                tipo="CFTV",
                criticidade="media",
                indisponibilidade_min=12,
                verificacoes_previstas=10,
                verificacoes_validas=10,
                verificacoes_falhas=3,
                idade_janela_min=5,
                abertura_iso="2026-11-30T10:00:00-03:00",
                serie_h_comparavel=None,
            )
        ),
        avaliar_observacao(
            ObservacaoJanela(
                ativo_id="PMV-CONT-H76",
                tipo="PMV",
                criticidade="alta",
                indisponibilidade_min=12,
                verificacoes_previstas=10,
                verificacoes_validas=10,
                verificacoes_falhas=3,
                idade_janela_min=5,
                abertura_iso="2026-11-30T10:00:00-03:00",
                serie_h_comparavel=None,
            )
        ),
    ]
    par_ord = sorted(par_controlado, key=chave_ordenacao)
    assert par_ord[0]["ativo_id"] == "PMV-CONT-H76" and par_ord[0]["prioridade"] == "P2"
    assert par_ord[1]["ativo_id"] == "CFTV-HIST-H76" and par_ord[1]["prioridade"] == "P3"
    for item in par_ord:
        print(
            f"  [{item['prioridade']}] {item['ativo_id']} (H={item['h']:.1f}, cond={item['condicao']}, "
            f"crit={item['criticidade']}, risco={item['risco']}, atraso=5 min) -> {item['acao']}"
        )

    conferir_csvs_se_disponiveis()
    print("\nTODOS OS TESTES DE VERIFICAÇÃO PASSARAM COM SUCESSO.")


if __name__ == "__main__":
    executar_verificacao()
