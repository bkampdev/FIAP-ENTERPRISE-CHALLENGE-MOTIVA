#!/usr/bin/env python3
"""Verificacao independente e reproduzivel das regras de diagnostico (diagnostico-v1,
issue #7) e dos cenarios de equipamentos/dados (#2, #6, #12).

Escopo:
- Script de conferencia tecnica da frente de Lorenzo Mendes Rocha (@Rocha0306).
- Biblioteca padrao Python 3, sem dependencias externas.
- Alinhado ao contrato compartilhado:
  - Cortes: H >= 80 (normal), 50 <= H < 80 (atencao), 0 <= H < 50 (critica).
  - Janela elegivel: 60 min (idade 0..3600 s inclusive), 10 verificacoes previstas
    e 10 validas, 0 <= verificacoes_falhas <= verificacoes_validas <= verificacoes_previstas,
    0 <= indisponibilidade_min <= 60.
  - Precedencia: (1) FALHA_FUNCIONAL_CONFIRMADA atual prevalece mesmo com H nulo
    ou acima do corte critico; (2) sem passo 1 e sem janela elegivel -> indeterminada
    com H nulo (dados insuficientes); (3) faixas de H antes de arredondar.
  - Sem filtro global de sentinelas NTCIP 1204 (SCA e complementar; 101 em SAT e valido).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import sys
from typing import Any

# Limiares e parametros do contrato diagnostico-v1 (hipoteses didaticas da Sprint 1)
LIMIAR_NORMAL_MIN = 80.0     # 80 <= H <= 100 -> normal (inclusivo em 80)
LIMIAR_ATENCAO_MIN = 50.0    # 50 <= H < 80   -> atencao (inclusivo em 50, exclusivo em 80)
JANELA_MIN = 60.0
TTL_SEGUNDOS = 3600          # 0 <= idade_s <= 3600 (60 min inclusive; 3601 s = desatualizada)
VERIFICACOES_PREVISTAS_CONTRATO = 10


@dataclass(frozen=True)
class ResultadoDiagnostico:
    ativo_id: str
    evento_ref: str
    indice_h: float | None
    condicao: str
    qualidade_dado: str
    acao_diagnostica: str
    requer_confirmacao_humana: bool
    criticidade_preservada: str
    motivos: tuple[str, ...]


def _eh_numero_valido(valor: Any) -> bool:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return False
    return valor == valor  # rejeita NaN


def avaliar_janela_e_calcular_h(registro: dict[str, Any]) -> tuple[float | None, str, str | None]:
    """Valida elegibilidade da janela de 60 min e calcula H sem arredondar.

    Retorna: (H ou None, qualidade_dado, motivo_insuficiencia ou None).
    """
    idade_s = registro.get("idade_telemetria_s")
    prev = registro.get("verificacoes_previstas")
    val = registro.get("verificacoes_validas")
    falhas = registro.get("verificacoes_falhas")
    indisp = registro.get("indisponibilidade_min")
    qualidade_decl = registro.get("qualidade_dado")

    if qualidade_decl in {"ausente", "incompleta", "inconsistente", "desatualizada"}:
        return None, str(qualidade_decl), f"Qualidade declarada como '{qualidade_decl}'."

    if idade_s is None and prev is None and val is None and falhas is None and indisp is None:
        return None, "dados_insuficientes", "Sem janela de telemetria disponivel na hora de avaliacao."

    if not _eh_numero_valido(idade_s) or float(idade_s) < 0:
        return None, "inconsistente", f"Idade da telemetria ausente ou negativa ({idade_s!r})."

    if float(idade_s) > TTL_SEGUNDOS:
        return None, "desatualizada", f"Janela expirada ({idade_s} s > {TTL_SEGUNDOS} s)."

    if not (_eh_numero_valido(prev) and _eh_numero_valido(val) and _eh_numero_valido(falhas) and _eh_numero_valido(indisp)):
        return None, "incompleta", "Campos numericos obrigatorios da janela ausentes ou invalidos."

    prev_i, val_i, falhas_i = int(prev), int(val), int(falhas)
    indisp_f = float(indisp)

    if prev_i != prev or val_i != val or falhas_i != falhas:
        return None, "inconsistente", "Contagens de verificacoes devem ser inteiras."

    if prev_i != VERIFICACOES_PREVISTAS_CONTRATO or val_i < VERIFICACOES_PREVISTAS_CONTRATO:
        return None, "incompleta", f"Cobertura insuficiente ({val_i}/{prev_i} verificacoes validas; exigido 10/10)."

    if not (0 <= falhas_i <= val_i <= prev_i):
        return None, "inconsistente", f"Inconsistencia de verificacoes: falhas={falhas_i}, validas={val_i}, previstas={prev_i}."

    if not (0.0 <= indisp_f <= JANELA_MIN):
        return None, "inconsistente", f"Indisponibilidade fora do dominio [0, 60] min ({indisp_f})."

    penalidade_indisp = 100.0 * (indisp_f / JANELA_MIN)
    penalidade_falhas = 100.0 * (falhas_i / val_i)
    h = 100.0 - (0.6 * penalidade_indisp + 0.4 * penalidade_falhas)
    return h, "valida", None


def diagnosticar_ativo(registro: dict[str, Any]) -> ResultadoDiagnostico:
    """Aplica as 5 regras em ordem estrita (diagnostico-v1):

    1. FALHA_FUNCIONAL_CONFIRMADA atual (idade <= 3600 s, nao encerrada por restabelecimento)
       -> critica, mesmo com H nulo (convive com rotulo de dados insuficientes se janela inelegivel)
       ou com H >= 50.
    2. Sem passo 1 e sem janela elegivel -> indeterminada (dados_insuficientes, H nulo).
    3. Janela elegivel e 0 <= H < 50 -> critica.
    4. Janela elegivel e 50 <= H < 80 -> atencao.
    5. Janela elegivel e 80 <= H <= 100 -> normal.
    """
    ativo_id = str(registro.get("ativo_id", "DESCONHECIDO"))
    evento_ref = str(registro.get("evento_ref", "SEM_EVENTO"))
    criticidade = str(registro.get("criticidade", "nao_informada"))
    falha_confirmada = bool(registro.get("falha_funcional_confirmada", False))
    idade_insp_s = registro.get("idade_inspecao_s")
    restabelecido = bool(registro.get("restabelecimento_posterior_confirmado", False))
    motivo_insp = str(registro.get("motivo_inspecao", "Falha funcional severa confirmada por inspecao direta."))
    alarmes_total = registro.get("alarmes_total", 0)
    volume_zero_vazio = bool(registro.get("volume_zero_trecho_vazio", False))

    h, qualidade_janela, motivo_qualidade = avaliar_janela_e_calcular_h(registro)
    qualidade_final = "valida" if qualidade_janela == "valida" else "dados_insuficientes"
    motivos: list[str] = []

    # Passo 1: falha funcional severa confirmada e atual prevalece sobre tudo
    inspecao_valida = (
        falha_confirmada
        and not restabelecido
        and _eh_numero_valido(idade_insp_s)
        and 0 <= float(idade_insp_s) <= TTL_SEGUNDOS
    )
    if inspecao_valida:
        motivos.append(f"Passo 1 (FALHA_FUNCIONAL_CONFIRMADA atual): {motivo_insp}")
        if h is None and motivo_qualidade:
            motivos.append(f"Qualidade da telemetria: dados insuficientes ({motivo_qualidade}) — H mantido nulo.")
        elif h is not None:
            motivos.append(f"H calculado na janela = {h:.2f} (prevalece prova funcional direta).")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            evento_ref=evento_ref,
            indice_h=h,
            condicao="critica",
            qualidade_dado=qualidade_final,
            acao_diagnostica="priorizar_atendimento_cco",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # Passo 2: sem passo 1 e sem janela elegivel -> indeterminada com H nulo
    if h is None:
        motivos.append(f"Passo 2 (sem janela elegivel): {motivo_qualidade}")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            evento_ref=evento_ref,
            indice_h=None,
            condicao="indeterminada",
            qualidade_dado="dados_insuficientes",
            acao_diagnostica="inspecionar_canal_e_funcao",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # Passo 3: 0 <= H < 50 -> critica (comparacao antes de arredondar)
    if h < LIMIAR_ATENCAO_MIN:
        motivos.append(f"Passo 3: H={h:.4f} < {LIMIAR_ATENCAO_MIN:.1f}.")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            evento_ref=evento_ref,
            indice_h=h,
            condicao="critica",
            qualidade_dado="valida",
            acao_diagnostica="priorizar_atendimento_cco",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # Passo 4: 50 <= H < 80 -> atencao
    if h < LIMIAR_NORMAL_MIN:
        motivos.append(f"Passo 4: {LIMIAR_ATENCAO_MIN:.1f} <= H={h:.4f} < {LIMIAR_NORMAL_MIN:.1f}.")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            evento_ref=evento_ref,
            indice_h=h,
            condicao="atencao",
            qualidade_dado="valida",
            acao_diagnostica="programar_manutencao_ou_inspecionar",
            requer_confirmacao_humana=False,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # Passo 5: 80 <= H <= 100 -> normal
    motivos.append(f"Passo 5: H={h:.4f} >= {LIMIAR_NORMAL_MIN:.1f} com janela valida e atual.")
    if volume_zero_vazio:
        motivos.append(
            "Observacao SAT: contagem zero em trecho vazio sem falha funcional confirmada "
            "nao constitui prova de defeito fisico."
        )
    if isinstance(alarmes_total, int) and alarmes_total >= 10:
        motivos.append(
            f"Observacao alarmes: {alarmes_total} alarmes nao criticos registrados; "
            "contagem isolada de alarmes nao altera a condicao para atencao/critica."
        )
    return ResultadoDiagnostico(
        ativo_id=ativo_id,
        evento_ref=evento_ref,
        indice_h=h,
        condicao="normal",
        qualidade_dado="valida",
        acao_diagnostica="monitorar",
        requer_confirmacao_humana=False,
        criticidade_preservada=criticidade,
        motivos=tuple(motivos),
    )


def casos_de_verificacao() -> list[dict[str, Any]]:
    """Retorna os 17 cenarios sinteticos, dos CSVs de Davi e de fronteira (diagnostico-v1)."""
    return [
        # --- Casos reais do CSV de Davi (dados/historico_simulado.csv, corte 10:05 e 11:05) ---
        {
            "caso": "C01_csv_cftv_sim_01_10h05",
            "entrada": {
                "ativo_id": "CFTV-SIM-01",
                "evento_ref": "CFTV-TEL-1000",
                "criticidade": "media",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
            },
            "esperado": {"indice_h": 100.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C02_csv_pmv_sim_01_10h05",
            "entrada": {
                "ativo_id": "PMV-SIM-01",
                "evento_ref": "PMV-TEL-1000",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 3,
                "indisponibilidade_min": 12,
            },
            "esperado": {"indice_h": 76.0, "condicao": "atencao", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C03_csv_sat_sim_01_10h05_um_alarme",
            "entrada": {
                "ativo_id": "SAT-SIM-01",
                "evento_ref": "SAT-TEL-1000+SAT-INSP-1000",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 9,
                "indisponibilidade_min": 54,
                "falha_funcional_confirmada": True,
                "idade_inspecao_s": 300,
                "alarmes_total": 1,
                "motivo_inspecao": "SAT-INSP-1000: passagem de teste sem registro local com canal ativo.",
            },
            "esperado": {"indice_h": 10.0, "condicao": "critica", "qualidade_dado": "valida", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C04_csv_sat_insp_1000_isolada_h_nulo",
            "entrada": {
                "ativo_id": "SAT-SIM-01",
                "evento_ref": "SAT-INSP-1000",
                "criticidade": "alta",
                "falha_funcional_confirmada": True,
                "idade_inspecao_s": 300,
                "motivo_inspecao": "SAT-INSP-1000 sem janela elegivel: prova funcional atual prevalece sobre H nulo.",
            },
            "esperado": {"indice_h": None, "condicao": "critica", "qualidade_dado": "dados_insuficientes", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C05_csv_pmv_tel_1100_sem_resposta",
            "entrada": {
                "ativo_id": "PMV-SIM-01",
                "evento_ref": "PMV-TEL-1100",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 0,
                "verificacoes_falhas": None,
                "indisponibilidade_min": None,
            },
            "esperado": {"indice_h": None, "condicao": "indeterminada", "qualidade_dado": "dados_insuficientes", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C06_csv_pmv_serie_08h00_e_09h00",
            "entrada": {
                "ativo_id": "PMV-SIM-01",
                "evento_ref": "PMV-TEL-0800",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 6,
            },
            "esperado": {"indice_h": 94.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C07_csv_pmv_tel_0900",
            "entrada": {
                "ativo_id": "PMV-SIM-01",
                "evento_ref": "PMV-TEL-0900",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 2,
                "indisponibilidade_min": 6,
            },
            "esperado": {"indice_h": 86.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        # --- Fronteiras exatas 80/50 e 60 min (diagnostico.md) ---
        {
            "caso": "C08_fronteira_h_80_inclusivo_idade_3600s",
            "entrada": {
                "ativo_id": "PMV-FRT-01",
                "evento_ref": "FRT-80",
                "criticidade": "media",
                "idade_telemetria_s": 3600,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 20,
            },
            "esperado": {"indice_h": 80.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C09_fronteira_h_79_atencao",
            "entrada": {
                "ativo_id": "PMV-FRT-02",
                "evento_ref": "FRT-79",
                "criticidade": "media",
                "idade_telemetria_s": 600,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 21,
            },
            "esperado": {"indice_h": 79.0, "condicao": "atencao", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C10_fronteira_h_50_inclusivo_atencao",
            "entrada": {
                "ativo_id": "SAT-FRT-01",
                "evento_ref": "FRT-50",
                "criticidade": "baixa",
                "idade_telemetria_s": 600,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 5,
                "indisponibilidade_min": 30,
            },
            "esperado": {"indice_h": 50.0, "condicao": "atencao", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C11_fronteira_h_49_critica",
            "entrada": {
                "ativo_id": "SAT-FRT-02",
                "evento_ref": "FRT-49",
                "criticidade": "baixa",
                "idade_telemetria_s": 600,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 5,
                "indisponibilidade_min": 31,
            },
            "esperado": {"indice_h": 49.0, "condicao": "critica", "qualidade_dado": "valida", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C12_fronteira_idade_3601s_desatualizada",
            "entrada": {
                "ativo_id": "CFTV-FRT-TTL",
                "evento_ref": "FRT-TTL-3601",
                "criticidade": "alta",
                "idade_telemetria_s": 3601,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
            },
            "esperado": {"indice_h": None, "condicao": "indeterminada", "qualidade_dado": "dados_insuficientes", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C13_janela_incompleta_9_de_10_validas",
            "entrada": {
                "ativo_id": "CFTV-FRT-9",
                "evento_ref": "FRT-COBERTURA-9",
                "criticidade": "media",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 9,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
            },
            "esperado": {"indice_h": None, "condicao": "indeterminada", "qualidade_dado": "dados_insuficientes", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C14_inconsistencia_falhas_maior_que_validas",
            "entrada": {
                "ativo_id": "SAT-INV-01",
                "evento_ref": "FRT-INCONS",
                "criticidade": "media",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 11,
                "indisponibilidade_min": 0,
            },
            "esperado": {"indice_h": None, "condicao": "indeterminada", "qualidade_dado": "dados_insuficientes", "requer_confirmacao_humana": True},
        },
        # --- Casos adversariais e solicitados na revisao entre pares ---
        {
            "caso": "C15_pmv_online_mensagem_incorreta_prevalece",
            "entrada": {
                "ativo_id": "PMV-ADV-MSG",
                "evento_ref": "PMV-INSP-MSG",
                "criticidade": "alta",
                "idade_telemetria_s": 120,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
                "falha_funcional_confirmada": True,
                "idade_inspecao_s": 120,
                "motivo_inspecao": "PMV online exibindo instrucao incompatível com interdicao em vigor.",
            },
            "esperado": {"indice_h": 100.0, "condicao": "critica", "qualidade_dado": "valida", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C16_sat_volume_zero_trecho_vazio_e_contagem_101",
            "entrada": {
                "ativo_id": "SAT-ADV-ZERO",
                "evento_ref": "SAT-TEL-ZERO",
                "criticidade": "media",
                "idade_telemetria_s": 180,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
                "volume_zero_trecho_vazio": True,
                "contagem_veiculos_observada": 101,
            },
            "esperado": {"indice_h": 100.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C17_adversarial_muitos_alarmes_nao_criticos",
            "entrada": {
                "ativo_id": "PMV-ADV-ALR",
                "evento_ref": "PMV-TEL-ALR",
                "criticidade": "alta",
                "idade_telemetria_s": 300,
                "verificacoes_previstas": 10,
                "verificacoes_validas": 10,
                "verificacoes_falhas": 0,
                "indisponibilidade_min": 0,
                "alarmes_total": 28,
            },
            "esperado": {"indice_h": 100.0, "condicao": "normal", "qualidade_dado": "valida", "requer_confirmacao_humana": False},
        },
    ]


def executar_verificacao(formato_json: bool = False) -> int:
    casos = casos_de_verificacao()
    falhas = 0
    relatorio = []

    for item in casos:
        res = diagnosticar_ativo(item["entrada"])
        esp = item["esperado"]
        h_ok = (res.indice_h is None and esp["indice_h"] is None) or (
            res.indice_h is not None and esp["indice_h"] is not None and abs(res.indice_h - esp["indice_h"]) < 1e-9
        )
        ok = (
            h_ok
            and res.condicao == esp["condicao"]
            and res.qualidade_dado == esp["qualidade_dado"]
            and res.requer_confirmacao_humana == esp["requer_confirmacao_humana"]
        )
        if not ok:
            falhas += 1
        relatorio.append(
            {
                "caso": item["caso"],
                "ativo_id": res.ativo_id,
                "evento_ref": res.evento_ref,
                "status": "PASS" if ok else "FAIL",
                "indice_h": res.indice_h,
                "condicao": res.condicao,
                "qualidade_dado": res.qualidade_dado,
                "acao_diagnostica": res.acao_diagnostica,
                "requer_confirmacao_humana": res.requer_confirmacao_humana,
                "criticidade_preservada": res.criticidade_preservada,
                "motivos": list(res.motivos),
            }
        )

    # Invariante de desacoplamento: mesma condicao para criticidade baixa e alta (H=76 -> atencao)
    base_baixa = dict(casos[1]["entrada"], ativo_id="PMV-DESAC-01", criticidade="baixa")
    base_alta = dict(casos[1]["entrada"], ativo_id="PMV-DESAC-02", criticidade="alta")
    r_baixa = diagnosticar_ativo(base_baixa)
    r_alta = diagnosticar_ativo(base_alta)
    invariante_desacoplamento = (
        r_baixa.condicao == r_alta.condicao == "atencao"
        and r_baixa.indice_h == r_alta.indice_h == 76.0
        and r_baixa.criticidade_preservada == "baixa"
        and r_alta.criticidade_preservada == "alta"
    )
    if not invariante_desacoplamento:
        falhas += 1

    if formato_json:
        print(
            json.dumps(
                {
                    "total_casos": len(casos),
                    "passou": len(casos) - falhas,
                    "falhas": falhas,
                    "invariante_desacoplamento_criticidade": invariante_desacoplamento,
                    "resultados": relatorio,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for r in relatorio:
            h_str = "None" if r["indice_h"] is None else f"{r['indice_h']:.1f}"
            print(
                f"[{r['status']}] {r['caso']} ({r['ativo_id']} | {r['evento_ref']}): "
                f"H={h_str} | condicao={r['condicao']} | qualidade={r['qualidade_dado']} | "
                f"humano={r['requer_confirmacao_humana']} | crit={r['criticidade_preservada']}"
            )
        print(
            f"[{'PASS' if invariante_desacoplamento else 'FAIL'}] "
            "INV01_desacoplamento_criticidade: mesma condicao ('atencao', H=76.0) para criticidade baixa e alta"
        )
        print(f"Resumo: {len(casos) - falhas}/{len(casos)} casos + 1 invariante aprovados (falhas={falhas}).")

    return 0 if falhas == 0 else 1


if __name__ == "__main__":
    raise SystemExit(executar_verificacao(formato_json="--json" in sys.argv))
