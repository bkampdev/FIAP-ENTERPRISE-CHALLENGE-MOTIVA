#!/usr/bin/env python3
"""Verificação independente e reproduzível do modelo da frente do Eduardo (#5, #8, #11).

Escopo:
- Conferência aritmética do índice de saúde H (0-100), fronteiras e qualidade de dado (#5).
- Conferência de regressão linear simples (OLS), insensibilidade com n=3 e extrapolação (#8).
- Conferência de classificação de condição (alinhada a #7) e priorização sem contagem dupla (#11).

Usa exclusivamente a biblioteca padrão do Python. Todos os registros são sintéticos e didáticos.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


JANELA_MIN = 60
VERIFICACOES_PREVISTAS = 10
IDADE_MAX_MIN = 60
PESO_INDISPONIBILIDADE = 0.6
PESO_FALHAS = 0.4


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
    falha_severa_confirmada: bool = False
    risco_progressao: str = "baixo"  # "alto", "moderado", "baixo", "indeterminado"
    tendencia_pontos_h: Optional[float] = None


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


def prever_linear(modelo: dict[str, float], t_alvo: float) -> tuple[float, bool]:
    """Retorna (H_previsto, fora_do_dominio_0_100)."""
    y_hat = modelo["beta0"] + modelo["beta1"] * t_alvo
    return y_hat, (y_hat < 0.0 or y_hat > 100.0)


def recomendar_acao(
    condicao: str, risco_progressao: str, criticidade: str
) -> tuple[str, bool, str]:
    """Combina condição (#7), risco qualitativo dinâmico (#8) e criticidade (#2/#4) em #11.

    Ações possíveis:
    - Priorizar atendimento
    - Programar manutenção
    - Inspecionar
    - Monitorar
    """
    if condicao == "critica":
        if criticidade in ("alta", "media"):
            return (
                "Priorizar atendimento",
                True,
                f"condição crítica em ativo de criticidade {criticidade}",
            )
        return (
            "Programar manutenção",
            True,
            "condição crítica em ativo de criticidade baixa (avaliar escalonamento se houver evento viário)",
        )

    if condicao == "indeterminada":
        return (
            "Inspecionar",
            True,
            f"telemetria insuficiente/desatualizada em ativo de criticidade {criticidade}; ausência não equivale a saúde",
        )

    if condicao == "atencao":
        if criticidade == "alta":
            return (
                "Programar manutenção",
                True,
                f"condição de atenção em ativo de criticidade alta (risco {risco_progressao}; regressão não abre OS automática, eventual escalonamento requer decisão humana)",
            )
        if criticidade == "media" or risco_progressao in ("alto", "moderado"):
            return (
                "Programar manutenção",
                True,
                f"condição de atenção com criticidade {criticidade} e risco {risco_progressao}",
            )
        return (
            "Inspecionar",
            False,
            "condição de atenção em ativo de criticidade baixa e risco baixo",
        )

    # condicao == "normal"
    if risco_progressao == "alto":
        return (
            "Inspecionar",
            True,
            "condição atual normal, mas sinal dinâmico de risco alto exige verificação preventiva",
        )
    return "Monitorar", False, "condição normal e sem sinal dinâmico de risco alto"


ORDEM_ACAO = {
    "Priorizar atendimento": 1,
    "Programar manutenção": 2,
    "Inspecionar": 3,
    "Monitorar": 4,
}
ORDEM_CRITICIDADE = {"alta": 1, "media": 2, "baixa": 3}
ORDEM_CONDICAO = {"critica": 1, "indeterminada": 2, "atencao": 3, "normal": 4}


def chave_ordenacao(item: dict) -> tuple:
    """Critério determinístico de ordenação e desempate para fila de atendimento."""
    tend = item["tendencia_pontos_h"]
    tend_key = tend if tend is not None else 0.0
    h_val = item["h"]
    h_key = h_val if h_val is not None else -1.0
    return (
        ORDEM_ACAO[item["acao"]],
        ORDEM_CRITICIDADE[item["criticidade"]],
        ORDEM_CONDICAO[item["condicao"]],
        tend_key,
        h_key,
        item["ativo_id"],
    )


def executar_verificacao() -> None:
    print("=== 1. CONFERÊNCIA DOS 3 ATIVOS BASE + DADO INSUFICIENTE (#5 / #6 / #7 / #11) ===")
    ativos_base = [
        ObservacaoJanela(
            ativo_id="CFTV-SIM-01",
            tipo="CFTV",
            criticidade="media",
            indisponibilidade_min=0,
            verificacoes_previstas=10,
            verificacoes_validas=10,
            verificacoes_falhas=0,
            idade_janela_min=5,
            risco_progressao="baixo",
            tendencia_pontos_h=0.0,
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
            risco_progressao="alto",  # tendência -9,0 pontos/h em 3 janelas
            tendencia_pontos_h=-9.0,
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
            risco_progressao="alto",
            tendencia_pontos_h=None,
        ),
        ObservacaoJanela(
            ativo_id="PMV-TEL-1100",
            tipo="PMV",
            criticidade="alta",
            indisponibilidade_min=None,
            verificacoes_previstas=10,
            verificacoes_validas=0,
            verificacoes_falhas=None,
            idade_janela_min=0,
            risco_progressao="indeterminado",
            tendencia_pontos_h=None,
        ),
    ]

    resultados_base = []
    for obs in ativos_base:
        h, qual, _ = calcular_indice_saude(obs)
        cond, _ = classificar_condicao(h, obs.falha_severa_confirmada)
        acao, conf_humana, motivo = recomendar_acao(cond, obs.risco_progressao, obs.criticidade)
        resultados_base.append(
            {
                "ativo_id": obs.ativo_id,
                "h": h,
                "qualidade": qual,
                "condicao": cond,
                "criticidade": obs.criticidade,
                "risco": obs.risco_progressao,
                "tendencia_pontos_h": obs.tendencia_pontos_h,
                "acao": acao,
                "confirmacao_humana": conf_humana,
                "motivo": motivo,
            }
        )

    assert resultados_base[0]["h"] == 100.0 and resultados_base[0]["condicao"] == "normal"
    assert resultados_base[1]["h"] == 76.0 and resultados_base[1]["condicao"] == "atencao"
    assert resultados_base[2]["h"] == 10.0 and resultados_base[2]["condicao"] == "critica"
    assert resultados_base[3]["h"] is None and resultados_base[3]["condicao"] == "indeterminada"
    assert resultados_base[3]["acao"] == "Inspecionar"

    fila_ordenada = sorted(resultados_base, key=chave_ordenacao)
    for pos, r in enumerate(fila_ordenada, start=1):
        h_str = f"{r['h']:.2f}" if r["h"] is not None else "nulo"
        print(
            f"  #{pos} {r['ativo_id']} | H={h_str} ({r['qualidade']}) | cond={r['condicao']} "
            f"| crit={r['criticidade']} | risco={r['risco']} -> {r['acao']}"
        )

    print("\n=== 2. CENÁRIOS DE BORDA, MASCARAMENTO E VALIDAÇÃO DE DOMÍNIO ===")
    # 2a. Fronteiras exatas sem arredondamento
    for h_teste, esperado in [
        (80.0, "normal"),
        (79.99, "atencao"),
        (50.0, "atencao"),
        (49.99, "critica"),
        (0.0, "critica"),
    ]:
        cond, _ = classificar_condicao(h_teste, False)
        assert cond == esperado, f"Esperado {esperado} para H={h_teste}, obtido {cond}"
    print("  Fronteiras exatas (80.0, 79.99, 50.0, 49.99, 0.0): OK")

    # 2b. Cobertura incompleta (2/10 sem falha) não produz H=100
    obs_incompleta = ObservacaoJanela("CFTV-INC", "CFTV", "media", 0, 10, 2, 0, 5)
    h_inc, qual_inc, _ = calcular_indice_saude(obs_incompleta)
    cond_inc, _ = classificar_condicao(h_inc, False)
    assert h_inc is None and qual_inc == "insuficiente" and cond_inc == "indeterminada"
    print("  Cobertura incompleta (2/10, u=0, f=0): H=nulo, cond=indeterminada (OK)")

    # 2c. Janela desatualizada (> 60 min) não produz H válido
    obs_atrasada = ObservacaoJanela("CFTV-OLD", "CFTV", "media", 0, 10, 10, 0, 61)
    h_old, qual_old, _ = calcular_indice_saude(obs_atrasada)
    cond_old, _ = classificar_condicao(h_old, False)
    assert h_old is None and qual_old == "desatualizada" and cond_old == "indeterminada"
    print("  Janela desatualizada (idade=61 min): H=nulo, cond=indeterminada (OK)")

    # 2d. Mascaramento evitado por sobreposição de falha severa confirmada
    obs_mascarada = ObservacaoJanela(
        "PMV-MASK", "PMV", "alta", 6, 10, 10, 10, 5, falha_severa_confirmada=True
    )
    h_mask, _, _ = calcular_indice_saude(obs_mascarada)
    cond_sem_override, _ = classificar_condicao(h_mask, False)
    cond_com_override, _ = classificar_condicao(h_mask, True)
    assert abs(h_mask - 54.0) < 1e-9
    assert cond_sem_override == "atencao"
    assert cond_com_override == "critica"
    print(
        f"  Mascaramento (u=6, f=10/10): H={h_mask:.1f} -> sem override={cond_sem_override}, "
        f"com override={cond_com_override} (OK)"
    )

    # 2e. Entradas fora de domínio rejeitadas
    for bad in [
        ObservacaoJanela("ERR-1", "SAT", "alta", 65, 10, 10, 0, 5),
        ObservacaoJanela("ERR-2", "SAT", "alta", 10, 10, 8, 9, 5),
        ObservacaoJanela("ERR-3", "SAT", "alta", -1, 10, 10, 0, 5),
    ]:
        try:
            calcular_indice_saude(bad)
            raise AssertionError(f"Entrada inválida deveria falhar: {bad.ativo_id}")
        except ValueError:
            pass
    print("  Validação de domínio (u>60, f>v, u<0): rejeitadas com ValueError (OK)")

    print("\n=== 3. CONFERÊNCIA DE TENDÊNCIA E REGRESSÃO LINEAR SIMPLES (#8) ===")
    serie_pmv_obs = [
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 6, 10, 10, 0, 5),
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 6, 10, 10, 2, 5),
        ObservacaoJanela("PMV-SIM-01", "PMV", "alta", 12, 10, 10, 3, 5),
    ]
    hs_pmv = [calcular_indice_saude(o)[0] for o in serie_pmv_obs]
    assert hs_pmv == [94.0, 86.0, 76.0]

    mod_t012 = ajustar_regressao_linear([0, 1, 2], hs_pmv)
    mod_t123 = ajustar_regressao_linear([1, 2, 3], hs_pmv)
    quedas_adjacentes = [hs_pmv[i + 1] - hs_pmv[i] for i in range(len(hs_pmv) - 1)]
    assert quedas_adjacentes == [-8.0, -10.0]
    assert abs(mod_t012["beta1"] - (-9.0)) < 1e-9
    assert abs(mod_t012["beta0"] - (283.0 / 3.0)) < 1e-9
    assert abs(mod_t123["beta1"] - (-9.0)) < 1e-9
    assert abs(mod_t123["beta0"] - (310.0 / 3.0)) < 1e-9

    h3_t012, fora3 = prever_linear(mod_t012, 3.0)
    h11_t012, fora11 = prever_linear(mod_t012, 11.0)
    h0_t123, fora0_t123 = prever_linear(mod_t123, 0.0)
    assert abs(h3_t012 - (202.0 / 3.0)) < 1e-9 and not fora3
    assert h11_t012 < 0.0 and fora11
    assert h0_t123 > 100.0 and fora0_t123
    print(
        f"  PMV H=[94, 86, 76] em t=[0,1,2]: beta1={mod_t012['beta1']:.2f} pts/h, "
        f"beta0={mod_t012['beta0']:.2f}, R2={mod_t012['r2']:.4f}, "
        f"quedas adjacentes={quedas_adjacentes}"
    )
    print(
        f"  Projeções ilustrativas (t=[0,1,2]): H(3)={h3_t012:.2f} (+1h), "
        f"H(11)={h11_t012:.2f} (fora <0); sensibilidade t=[1,2,3]: H(0)={h0_t123:.2f} (fora >100)"
    )

    # Prova de insensibilidade ao ponto central com n=3 igualmente espaçados
    for h_meio in (94.0, 86.0, 76.0):
        m = ajustar_regressao_linear([1, 2, 3], [94.0, h_meio, 76.0])
        assert abs(m["beta1"] - (-9.0)) < 1e-9
    print("  Fragilidade n=3: H2 em {94, 86, 76} mantém beta1=-9.00 pts/h (peso zero no ponto central)")

    print("\n=== 4. MESMA CONDIÇÃO COM CRITICIDADES DIFERENTES (#11) ===")
    par_teste = [
        {
            "ativo_id": "PMV-CRIT-ALTA",
            "h": 76.0,
            "condicao": "atencao",
            "criticidade": "alta",
            "risco": "moderado",
            "tendencia_pontos_h": -3.0,
        },
        {
            "ativo_id": "CFTV-CRIT-BAIXA",
            "h": 76.0,
            "condicao": "atencao",
            "criticidade": "baixa",
            "risco": "baixo",
            "tendencia_pontos_h": -1.0,
        },
    ]
    for item in par_teste:
        acao, _, _ = recomendar_acao(item["condicao"], item["risco"], item["criticidade"])
        item["acao"] = acao
    par_ord = sorted(par_teste, key=chave_ordenacao)
    assert par_ord[0]["ativo_id"] == "PMV-CRIT-ALTA" and par_ord[0]["acao"] == "Programar manutenção"
    assert par_ord[1]["ativo_id"] == "CFTV-CRIT-BAIXA" and par_ord[1]["acao"] == "Inspecionar"
    for item in par_ord:
        print(
            f"  {item['ativo_id']} (H={item['h']}, cond={item['condicao']}, "
            f"crit={item['criticidade']}, risco={item['risco']}) -> {item['acao']}"
        )

    print("\nTODOS OS TESTES DE VERIFICAÇÃO PASSARAM COM SUCESSO.")


if __name__ == "__main__":
    executar_verificacao()
