#!/usr/bin/env python3
"""Verificação independente e reproduzível da frente de Gabriel (#3, #10, #14).

Executa quatro blocos de conferência usando apenas a biblioteca padrão do Python:
1. Índice de saúde (H) nos três ativos do contrato e em oito casos de fronteira.
2. Regressão linear simples (F3-B) na série do PMV e validação de lacuna temporal.
3. Tabela-verdade combinacional (2^3) de qualidade/atualidade/confirmação e filtros do painel.
4. Auditoria objetiva do README.md atual frente aos nove itens obrigatórios (#14).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import json
import re
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class JanelaObservacao:
    cenario: str
    ativo_id: str
    tipo: str
    trecho: str
    km: int
    criticidade: str
    fim_janela_iso: str
    avaliado_em_iso: str
    verificacoes_previstas: int
    verificacoes_validas: int
    indisponibilidade_min: float | None
    verificacoes_falhas: int | None
    confirmacao_falha_independente: bool = False
    ultimo_h_historico: float | None = None
    ultimo_h_iso: str | None = None


def avaliar_janela(obs: JanelaObservacao) -> dict[str, object]:
    """Avalia qualidade, índice de saúde H e condição operacional sem esconder incerteza."""
    fim_dt = datetime.fromisoformat(obs.fim_janela_iso)
    aval_dt = datetime.fromisoformat(obs.avaliado_em_iso)
    idade_min = (aval_dt - fim_dt).total_seconds() / 60.0

    cobertura_completa = (
        obs.verificacoes_previstas > 0
        and obs.verificacoes_validas == obs.verificacoes_previstas
    )
    campos_presentes = (
        obs.indisponibilidade_min is not None
        and obs.verificacoes_falhas is not None
        and 0.0 <= obs.indisponibilidade_min <= 60.0
        and 0 <= obs.verificacoes_falhas <= obs.verificacoes_validas
    )
    dado_atual = 0.0 <= idade_min <= 60.0

    motivos_qualidade: list[str] = []
    if not cobertura_completa:
        motivos_qualidade.append(
            f"cobertura_incompleta ({obs.verificacoes_validas}/{obs.verificacoes_previstas})"
        )
    if not campos_presentes:
        motivos_qualidade.append("campos_numericos_ausentes_ou_invalidos")
    if not dado_atual:
        motivos_qualidade.append(f"janela_desatualizada (idade={idade_min:.0f} min > 60 min)")

    if not motivos_qualidade:
        assert obs.indisponibilidade_min is not None
        assert obs.verificacoes_falhas is not None
        pen_indisp = 100.0 * (obs.indisponibilidade_min / 60.0)
        pen_falhas = 100.0 * (obs.verificacoes_falhas / obs.verificacoes_validas)
        h = round(100.0 - 0.6 * pen_indisp - 0.4 * pen_falhas, 2)
        qualidade = "valida"
        if obs.confirmacao_falha_independente:
            condicao = "critica"
            exibicao_comparativo = f"{h:.2f} (sobreposto: crítica por confirmação independente)"
        elif h >= 80.0:
            condicao = "normal"
            exibicao_comparativo = f"{h:.2f}"
        elif h >= 50.0:
            condicao = "atencao"
            exibicao_comparativo = f"{h:.2f}"
        else:
            condicao = "critica"
            exibicao_comparativo = f"{h:.2f}"
    else:
        h = None
        qualidade = "insuficiente"
        if obs.confirmacao_falha_independente:
            condicao = "critica"
            exibicao_comparativo = "Sem índice (crítica por confirmação independente)"
        else:
            condicao = "indeterminada"
            exibicao_comparativo = "Sem índice"

    return {
        "cenario": obs.cenario,
        "ativo_id": obs.ativo_id,
        "idade_min": round(idade_min, 2),
        "qualidade": qualidade,
        "motivos_qualidade": motivos_qualidade,
        "H": h,
        "condicao": condicao,
        "exibicao_comparativo": exibicao_comparativo,
        "ultimo_h_historico": obs.ultimo_h_historico,
        "ultimo_h_iso": obs.ultimo_h_iso,
    }


def regressao_linear_simples(xs: list[float], ys: list[float], x_futuro: float) -> dict[str, float]:
    """Calcula MQO (y = a + b*x), R^2 e extrapolação didática no ponto x_futuro."""
    n = len(xs)
    if n != len(ys) or n < 2:
        raise ValueError("São necessários ao menos 2 pares (x, y).")
    x_bar = sum(xs) / n
    y_bar = sum(ys) / n
    s_xx = sum((x - x_bar) ** 2 for x in xs)
    s_xy = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, ys))
    b = s_xy / s_xx
    a = y_bar - b * x_bar
    y_hat = [a + b * x for x in xs]
    ss_tot = sum((y - y_bar) ** 2 for y in ys)
    ss_res = sum((y - yh) ** 2 for y, yh in zip(ys, y_hat))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    y_prev = a + b * x_futuro
    return {
        "n": n,
        "graus_liberdade": n - 2,
        "x_medio": round(x_bar, 4),
        "y_medio": round(y_bar, 4),
        "inclinacao_b": round(b, 4),
        "intercepto_a": round(a, 4),
        "ss_tot": round(ss_tot, 4),
        "ss_res": round(ss_res, 4),
        "r2": round(r2, 4),
        "previsao_didatica": round(y_prev, 2),
    }


def tabela_verdade_qualidade() -> list[dict[str, object]]:
    """Enumera exaustivamente as 2^3 combinações de (completo, atual, confirmacao_falha)."""
    linhas: list[dict[str, object]] = []
    for completo in (0, 1):
        for atual in (0, 1):
            for conf_falha in (0, 1):
                if conf_falha and completo and atual:
                    estado = "critica_por_confirmacao_com_H_registrado"
                    pode_ser_normal = False
                elif conf_falha:
                    estado = "critica_sem_H"
                    pode_ser_normal = False
                elif completo and atual:
                    estado = "avaliavel_por_H"
                    pode_ser_normal = True
                else:
                    estado = "indeterminada_sem_H"
                    pode_ser_normal = False
                # Invariantes de segurança:
                # 1) sem dado completo E atual, nunca classificar como saudável;
                # 2) com confirmação independente de falha, nunca classificar como saudável.
                assert not (not (completo and atual) and pode_ser_normal)
                assert not (conf_falha and pode_ser_normal)
                linhas.append(
                    {
                        "completo": completo,
                        "atual": atual,
                        "confirmacao_falha_independente": conf_falha,
                        "resultado_painel": estado,
                        "permite_normal": pode_ser_normal,
                    }
                )
    return linhas


def ordenar_para_painel(resultados: list[dict[str, object]]) -> list[str]:
    """Ordena por severidade sem esconder ativos indeterminados nem tratá-los como saudáveis."""
    ordem_condicao = {"critica": 0, "indeterminada": 1, "atencao": 2, "normal": 3}

    def chave(item: dict[str, object]) -> tuple[int, float, str]:
        cond = str(item["condicao"])
        h_val = item["H"]
        h_sort = float(h_val) if isinstance(h_val, (int, float)) else -1.0
        return (ordem_condicao[cond], h_sort, str(item["ativo_id"]))

    return [str(x["ativo_id"]) for x in sorted(resultados, key=chave)]


def auditar_readme(readme_path: Path) -> dict[str, object]:
    """Audita objetivamente o README.md atual frente aos requisitos da issue #14."""
    texto = readme_path.read_text(encoding="utf-8")
    itens_obrigatorios = {
        "1_equipe_e_rms": bool(re.search(r"RM574746", texto)) and "Gabriel Gonzales" in texto,
        "2_problema_e_contexto": "Problema e contexto" in texto and "Motiva" in texto,
        "3_tres_frentes_e_aprofundamentos": all(
            f"Frente {i}" in texto for i in (1, 2, 3)
        ),
        "4_dados_e_indicadores": "Dados e indicadores" in texto,
        "5_diagrama_arquitetura_imagem": bool(
            re.search(r"!\[[^\]]*\]\((docs/diagramas/[^)]+\.(?:png|svg))\)", texto)
        ),
        "6_diagnostico_classificacao_priorizacao": "Diagnóstico, classificação e priorização" in texto,
        "7_painel_operacional": "Painel operacional" in texto,
        "8_analise_computacional_e_ia": "Análise computacional e Inteligência Artificial" in texto,
        "9_plano_sprint_02": "Plano para a Sprint 02" in texto,
    }
    pendencias_marcadas = len(re.findall(r"pendente|A definir|A produzir|A detalhar", texto, re.I))
    links = re.findall(r"\]\(([^)#]+)\)", texto)
    links_internos_quebrados = [
        lnk
        for lnk in links
        if not lnk.startswith(("http://", "https://", "mailto:"))
        and not (readme_path.parent / lnk).exists()
    ]
    gps_real_detectado = bool(re.search(r"\b(?:latitude|longitude)\b", texto, re.I))

    return {
        "arquivo": str(readme_path.relative_to(REPO_ROOT)),
        "itens_presentes": itens_obrigatorios,
        "rm_gabriel_confirmado_574746": "RM574746" in texto,
        "marcadores_de_rascunho_pendente": pendencias_marcadas,
        "links_internos_quebrados": links_internos_quebrados,
        "mencao_latitude_longitude": gps_real_detectado,
    }


def main() -> int:
    # 1. Três ativos oficiais do contrato + 8 cenários de limite
    casos = [
        JanelaObservacao(
            "contrato_cftv_normal", "CFTV-SIM-01", "CFTV", "Alfa", 12, "media",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:05:00-03:00", 10, 10, 0.0, 0
        ),
        JanelaObservacao(
            "contrato_pmv_atencao", "PMV-SIM-01", "PMV", "Beta", 28, "alta",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:05:00-03:00", 10, 10, 12.0, 3
        ),
        JanelaObservacao(
            "contrato_sat_critica", "SAT-SIM-01", "SAT", "Gama", 43, "alta",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:05:00-03:00", 10, 10, 54.0, 9
        ),
        JanelaObservacao(
            "fronteira_h_80_exato", "TEST-B80", "CFTV", "Alfa", 12, "media",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:10:00-03:00", 10, 10, 12.0, 2
        ),
        JanelaObservacao(
            "fronteira_h_79_abaixo_80", "TEST-B79", "CFTV", "Alfa", 12, "media",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:10:00-03:00", 10, 10, 9.0, 3
        ),
        JanelaObservacao(
            "fronteira_h_50_exato", "TEST-B50", "PMV", "Beta", 28, "alta",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:10:00-03:00", 10, 10, 30.0, 5
        ),
        JanelaObservacao(
            "fronteira_h_49_abaixo_50", "TEST-B49", "PMV", "Beta", 28, "alta",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:10:00-03:00", 10, 10, 31.0, 5
        ),
        JanelaObservacao(
            "pmv_11h_sem_telemetria_com_historico", "PMV-SIM-01", "PMV", "Beta", 28, "alta",
            "2026-11-26T11:00:00-03:00", "2026-11-26T11:05:00-03:00", 10, 0, None, None,
            confirmacao_falha_independente=False,
            ultimo_h_historico=76.0, ultimo_h_iso="2026-11-26T10:00:00-03:00",
        ),
        JanelaObservacao(
            "cobertura_parcial_8_de_10", "TEST-COV8", "SAT", "Gama", 43, "alta",
            "2026-11-26T10:00:00-03:00", "2026-11-26T10:10:00-03:00", 10, 8, 0.0, 0
        ),
        JanelaObservacao(
            "idade_60_min_limite_valido", "TEST-AGE60", "CFTV", "Alfa", 12, "media",
            "2026-11-26T10:00:00-03:00", "2026-11-26T11:00:00-03:00", 10, 10, 0.0, 0
        ),
        JanelaObservacao(
            "idade_61_min_expirada", "TEST-AGE61", "CFTV", "Alfa", 12, "media",
            "2026-11-26T10:00:00-03:00", "2026-11-26T11:01:00-03:00", 10, 10, 0.0, 0,
            ultimo_h_historico=100.0, ultimo_h_iso="2026-11-26T10:00:00-03:00",
        ),
        JanelaObservacao(
            "confirmacao_independente_sem_telemetria", "SAT-SIM-01-CONF", "SAT", "Gama", 43, "alta",
            "2026-11-26T11:00:00-03:00", "2026-11-26T11:05:00-03:00", 10, 0, None, None,
            confirmacao_falha_independente=True,
        ),
        JanelaObservacao(
            "telemetria_valida_com_confirmacao_falha_independente", "CFTV-SIM-01-CONF", "CFTV", "Alfa", 12, "media",
            "2026-11-26T11:00:00-03:00", "2026-11-26T11:05:00-03:00", 10, 10, 0.0, 0,
            confirmacao_falha_independente=True,
        ),
    ]

    avaliacoes = [avaliar_janela(c) for c in casos]

    # Asserções determinísticas dos contratos e fronteiras
    por_cenario = {a["cenario"]: a for a in avaliacoes}
    assert por_cenario["contrato_cftv_normal"]["H"] == 100.0 and por_cenario["contrato_cftv_normal"]["condicao"] == "normal"
    assert por_cenario["contrato_pmv_atencao"]["H"] == 76.0 and por_cenario["contrato_pmv_atencao"]["condicao"] == "atencao"
    assert por_cenario["contrato_sat_critica"]["H"] == 10.0 and por_cenario["contrato_sat_critica"]["condicao"] == "critica"
    assert por_cenario["fronteira_h_80_exato"]["H"] == 80.0 and por_cenario["fronteira_h_80_exato"]["condicao"] == "normal"
    assert por_cenario["fronteira_h_79_abaixo_80"]["H"] == 79.0 and por_cenario["fronteira_h_79_abaixo_80"]["condicao"] == "atencao"
    assert por_cenario["fronteira_h_50_exato"]["H"] == 50.0 and por_cenario["fronteira_h_50_exato"]["condicao"] == "atencao"
    assert por_cenario["fronteira_h_49_abaixo_50"]["H"] == 49.0 and por_cenario["fronteira_h_49_abaixo_50"]["condicao"] == "critica"
    assert por_cenario["pmv_11h_sem_telemetria_com_historico"]["H"] is None
    assert por_cenario["pmv_11h_sem_telemetria_com_historico"]["condicao"] == "indeterminada"
    assert por_cenario["pmv_11h_sem_telemetria_com_historico"]["exibicao_comparativo"] == "Sem índice"
    assert por_cenario["cobertura_parcial_8_de_10"]["H"] is None and por_cenario["cobertura_parcial_8_de_10"]["condicao"] == "indeterminada"
    assert por_cenario["idade_60_min_limite_valido"]["H"] == 100.0 and por_cenario["idade_60_min_limite_valido"]["condicao"] == "normal"
    assert por_cenario["idade_61_min_expirada"]["H"] is None and por_cenario["idade_61_min_expirada"]["condicao"] == "indeterminada"
    assert por_cenario["confirmacao_independente_sem_telemetria"]["H"] is None
    assert por_cenario["confirmacao_independente_sem_telemetria"]["condicao"] == "critica"
    assert por_cenario["telemetria_valida_com_confirmacao_falha_independente"]["H"] == 100.0
    assert por_cenario["telemetria_valida_com_confirmacao_falha_independente"]["condicao"] == "critica"

    # 2. Regressão linear simples no PMV (F3-B)
    tendencia_pmv = regressao_linear_simples([1.0, 2.0, 3.0], [94.0, 86.0, 76.0], 4.0)
    assert tendencia_pmv["inclinacao_b"] == -9.0
    assert tendencia_pmv["previsao_didatica"] == 67.33

    # 3. Tabela-verdade (2^3) e ordenação segura do painel no corte das 11:00
    tv = tabela_verdade_qualidade()
    corte_11h = [
        por_cenario["contrato_cftv_normal"],
        por_cenario["pmv_11h_sem_telemetria_com_historico"],
        por_cenario["contrato_sat_critica"],
    ]
    ordem_11h = ordenar_para_painel(corte_11h)
    assert ordem_11h == ["SAT-SIM-01", "PMV-SIM-01", "CFTV-SIM-01"]

    # 4. Auditoria do README.md atual
    auditoria = auditar_readme(REPO_ROOT / "README.md")

    relatorio = {
        "bloco_1_indice_e_fronteiras": {
            "total_casos": len(avaliacoes),
            "todos_assertions_ok": True,
            "resumo": [
                {
                    "cenario": a["cenario"],
                    "ativo_id": a["ativo_id"],
                    "idade_min": a["idade_min"],
                    "qualidade": a["qualidade"],
                    "H": a["H"],
                    "condicao": a["condicao"],
                    "exibicao_comparativo": a["exibicao_comparativo"],
                }
                for a in avaliacoes
            ],
        },
        "bloco_2_tendencia_pmv_f3b": tendencia_pmv,
        "bloco_3_tabela_verdade_e_ordenacao": {
            "combinacoes_verificadas": len(tv),
            "tabela_verdade": tv,
            "ordem_segura_corte_11h": ordem_11h,
        },
        "bloco_4_auditoria_readme_atual": auditoria,
    }
    print(json.dumps(relatorio, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
