#!/usr/bin/env python3
"""Verificacao independente e reproduzivel das regras de diagnostico (#7) e
consistencia de entradas/fronteiras para ativos rodoviarios (#2, #7, #12).

Escopo:
- Script de conferencia tecnica da frente de Lorenzo Mendes Rocha (@Rocha0306).
- Usa apenas biblioteca padrao do Python 3.
- Nao substitui a entrega documental da Sprint 1 nem representa sistema de producao
  da Motiva; os limiares numericos sao hipoteses didaticas de verificacao sujeitas
  a alinhamento com #5 (indice de saude) e #7 (diagnostico oficial).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import sys
from typing import Any

# Limiares didaticos de verificacao (imutaveis; inspirados na separacao de faixas fixas)
LIMIAR_NORMAL_MIN = 75.0    # >= 75.0 -> normal (inclusivo)
LIMIAR_ATENCAO_MIN = 45.0   # >= 45.0 e < 75.0 -> atencao (inclusivo em 45.0, exclusivo em 75.0)
TTL_TELEMETRIA_MIN = 60     # > 60 min -> telemetria desatualizada
SENTINELAS_NTCIP_1204 = {1001, 101}  # Ex.: 1001 (erro temperatura) e 101 (erro umidade %)


@dataclass(frozen=True)
class ResultadoDiagnostico:
    ativo_id: str
    condicao: str
    qualidade_dado: str
    acao_diagnostica: str
    requer_confirmacao_humana: bool
    criticidade_preservada: str
    motivos: tuple[str, ...]


def _eh_numero_valido(valor: Any) -> bool:
    """Valida se o valor e int/float real (rejeitando bool, None, strings e NaN)."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return False
    return valor == valor  # rejeita NaN


def diagnosticar_ativo(registro: dict[str, Any]) -> ResultadoDiagnostico:
    """Avalia um registro de ativo rodoviario com precedencia explicita:

    1. Qualidade/validade do dado (ausente, tipo invalido, sentinela NTCIP, fora de dominio).
    2. Atualidade da telemetria (idade > TTL).
    3. Estado operacional indisponivel ou falha critica ativa (sobrepoe indice alto).
    4. Faixas do indice de saude [0, 100] (sem usar contagem isolada de alarmes como risco).
    """
    ativo_id = str(registro.get("ativo_id", "DESCONHECIDO"))
    criticidade = str(registro.get("criticidade", "nao_informada"))
    estado_op = str(registro.get("estado_operacional", "desconhecido"))
    qualidade_declarada = str(registro.get("qualidade_dado", "valida"))
    indice = registro.get("indice_saude")
    idade_min = registro.get("idade_telemetria_min")
    valor_bruto = registro.get("leitura_bruta_sensor")
    falha_critica = bool(registro.get("falha_critica_ativa", False))
    mensagem_divergente = bool(registro.get("mensagem_divergente_comandada", False))
    volume_zero_baixo_fluxo = bool(registro.get("volume_zero_janela_baixo_fluxo", False))
    alarmes_total = registro.get("alarmes_total", 0)
    alarmes_criticos = registro.get("alarmes_criticos", 0)

    motivos: list[str] = []

    # 1. Verificacao de sentinela de erro (ex.: NTCIP 1204: 1001 temperatura / 101 umidade)
    if valor_bruto in SENTINELAS_NTCIP_1204:
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="dados_insuficientes",
            qualidade_dado="sentinela_erro",
            acao_diagnostica="inspecionar_telemetria",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=(
                f"Leitura bruta {valor_bruto} corresponde a codigo sentinela de erro de sensor (NTCIP 1204); "
                "nao classificar como saudavel nem assumir quebra mecanica sem verificacao.",
            ),
        )

    # 2. Verificacao de ausencia ou invalidade de tipo/dominio
    if qualidade_declarada in {"ausente", "incompleta", "invalida"}:
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="dados_insuficientes",
            qualidade_dado=qualidade_declarada,
            acao_diagnostica="inspecionar_telemetria",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=(
                f"Qualidade de dado '{qualidade_declarada}'; ausencia de telemetria ou de alarmes "
                "nao equivale a ativo saudavel.",
            ),
        )

    if not _eh_numero_valido(indice) or not (0.0 <= float(indice) <= 100.0):
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="dados_insuficientes",
            qualidade_dado="invalida",
            acao_diagnostica="inspecionar_telemetria",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=(
                f"Indice de saude ausente ou fora do dominio [0, 100] (valor={indice!r}); "
                "rejeicao defensiva aplicada.",
            ),
        )

    if not _eh_numero_valido(idade_min) or float(idade_min) < 0.0:
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="dados_insuficientes",
            qualidade_dado="incompleta",
            acao_diagnostica="inspecionar_telemetria",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=(
                f"Idade da telemetria ausente ou invalida (valor={idade_min!r}); "
                "impossivel confirmar atualidade do diagnostico.",
            ),
        )

    # 3. Verificacao de atualidade (TTL)
    if float(idade_min) > TTL_TELEMETRIA_MIN or qualidade_declarada == "desatualizada":
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="dados_insuficientes",
            qualidade_dado="desatualizada",
            acao_diagnostica="inspecionar_telemetria",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=(
                f"Telemetria expirada ({idade_min} min > TTL {TTL_TELEMETRIA_MIN} min); "
                "leitura antiga nao autoriza classificacao Normal.",
            ),
        )

    # 4. Estado operacional indisponivel, falha critica ativa ou divergencia funcional severa (prevalece sobre indice alto)
    indice_f = float(indice)
    if (
        estado_op == "indisponivel"
        or falha_critica
        or mensagem_divergente
        or (isinstance(alarmes_criticos, int) and alarmes_criticos > 0)
    ):
        if estado_op == "indisponivel":
            motivos.append("Estado operacional 'indisponivel' exige classificacao critica imediata.")
        if falha_critica:
            motivos.append("Falha critica ativa registrada (ex.: perda de alimentacao ou bloqueio funcional).")
        if mensagem_divergente:
            motivos.append(
                "PMV online exibindo mensagem divergente da comandada (risco direto a seguranca viaria; "
                "falha funcional severa confirmada e atual prevalece sobre status online/indice alto)."
            )
        if isinstance(alarmes_criticos, int) and alarmes_criticos > 0:
            motivos.append(f"{alarmes_criticos} alarme(s) de severidade critica ativo(s).")
        if indice_f < LIMIAR_ATENCAO_MIN:
            motivos.append(f"Indice de saude {indice_f:.2f} < {LIMIAR_ATENCAO_MIN:.2f}.")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="critica",
            qualidade_dado="valida",
            acao_diagnostica="encaminhar_priorizacao_critica",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # 5. Classificacao por faixas do indice de saude (sem promover por contagem bruta de alarmes)
    if indice_f < LIMIAR_ATENCAO_MIN:
        motivos.append(f"Indice de saude {indice_f:.2f} abaixo do limiar de atencao ({LIMIAR_ATENCAO_MIN:.2f}).")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="critica",
            qualidade_dado="valida",
            acao_diagnostica="encaminhar_priorizacao_critica",
            requer_confirmacao_humana=True,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    if indice_f < LIMIAR_NORMAL_MIN or estado_op == "degradado":
        if indice_f < LIMIAR_NORMAL_MIN:
            motivos.append(
                f"Indice de saude {indice_f:.2f} na faixa de atencao [{LIMIAR_ATENCAO_MIN:.2f}, {LIMIAR_NORMAL_MIN:.2f})."
            )
        if estado_op == "degradado":
            motivos.append("Estado operacional 'degradado' indica perda parcial de desempenho.")
        return ResultadoDiagnostico(
            ativo_id=ativo_id,
            condicao="atencao",
            qualidade_dado="valida",
            acao_diagnostica="inspecionar_ou_programar_manutencao",
            requer_confirmacao_humana=False,
            criticidade_preservada=criticidade,
            motivos=tuple(motivos),
        )

    # Faixa normal (>= 75.0 e operacional)
    motivos.append(f"Indice de saude {indice_f:.2f} >= {LIMIAR_NORMAL_MIN:.2f} e telemetria valida/atual.")
    if volume_zero_baixo_fluxo:
        motivos.append(
            "Observacao: volume zerado em janela de baixo fluxo com heartbeat/diagnostico eletrico OK "
            "(FHWA Traffic Detector Handbook); nao classificar como falha sem cruzamento com sensor/CFTV adjacente."
        )
    if isinstance(alarmes_total, int) and alarmes_total >= 10 and alarmes_criticos == 0:
        motivos.append(
            f"Observacao: {alarmes_total} alarmes nao criticos registrados; contagem isolada de alarmes "
            "nao eleva condicao para atencao/critica sem degradacao confirmada (revisar calibracao de alertas)."
        )

    return ResultadoDiagnostico(
        ativo_id=ativo_id,
        condicao="normal",
        qualidade_dado="valida",
        acao_diagnostica="monitorar",
        requer_confirmacao_humana=False,
        criticidade_preservada=criticidade,
        motivos=tuple(motivos),
    )


def casos_de_verificacao() -> list[dict[str, Any]]:
    """Retorna os 16 cenarios sinteticos e de fronteira para conferencia reproduzivel."""
    return [
        {
            "caso": "C01_normal_cftv_alfa",
            "entrada": {
                "ativo_id": "CFTV-SIM-01",
                "tipo": "CFTV",
                "trecho_ficticio": "Trecho Alfa",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 85.0,
                "idade_telemetria_min": 5,
                "alarmes_total": 1,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "normal", "qualidade_dado": "valida", "acao_diagnostica": "monitorar", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C02_atencao_pmv_beta",
            "entrada": {
                "ativo_id": "PMV-SIM-01",
                "tipo": "PMV",
                "trecho_ficticio": "Trecho Beta",
                "estado_operacional": "degradado",
                "qualidade_dado": "valida",
                "indice_saude": 62.0,
                "idade_telemetria_min": 10,
                "alarmes_total": 3,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "atencao", "qualidade_dado": "valida", "acao_diagnostica": "inspecionar_ou_programar_manutencao", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C03_critica_sat_gama_um_alarme",
            "entrada": {
                "ativo_id": "SAT-SIM-01",
                "tipo": "SAT",
                "trecho_ficticio": "Trecho Gama",
                "estado_operacional": "indisponivel",
                "qualidade_dado": "valida",
                "indice_saude": 32.0,
                "idade_telemetria_min": 4,
                "alarmes_total": 1,
                "alarmes_criticos": 1,
                "falha_critica_ativa": True,
                "criticidade": "media",
            },
            "esperado": {"condicao": "critica", "qualidade_dado": "valida", "acao_diagnostica": "encaminhar_priorizacao_critica", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C04_dados_insuficientes_zero_alarmes",
            "entrada": {
                "ativo_id": "SCA-SIM-01",
                "tipo": "SCA",
                "estado_operacional": "desconhecido",
                "qualidade_dado": "ausente",
                "indice_saude": None,
                "idade_telemetria_min": None,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "dados_insuficientes", "qualidade_dado": "ausente", "acao_diagnostica": "inspecionar_telemetria", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C05_telemetria_desatualizada_indice_alto",
            "entrada": {
                "ativo_id": "CFTV-SIM-02",
                "tipo": "CFTV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 92.0,
                "idade_telemetria_min": 95,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "dados_insuficientes", "qualidade_dado": "desatualizada", "acao_diagnostica": "inspecionar_telemetria", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C06_sentinela_ntcip_1204",
            "entrada": {
                "ativo_id": "SCA-SIM-02",
                "tipo": "SCA",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 88.0,
                "idade_telemetria_min": 3,
                "leitura_bruta_sensor": 1001,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "media",
            },
            "esperado": {"condicao": "dados_insuficientes", "qualidade_dado": "sentinela_erro", "acao_diagnostica": "inspecionar_telemetria", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C07_fronteira_normal_75_00_inclusivo",
            "entrada": {
                "ativo_id": "PMV-FRT-01",
                "tipo": "PMV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 75.0,
                "idade_telemetria_min": 60,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "media",
            },
            "esperado": {"condicao": "normal", "qualidade_dado": "valida", "acao_diagnostica": "monitorar", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C08_fronteira_atencao_74_99",
            "entrada": {
                "ativo_id": "PMV-FRT-02",
                "tipo": "PMV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 74.99,
                "idade_telemetria_min": 15,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "media",
            },
            "esperado": {"condicao": "atencao", "qualidade_dado": "valida", "acao_diagnostica": "inspecionar_ou_programar_manutencao", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C09_fronteira_atencao_45_00_inclusivo",
            "entrada": {
                "ativo_id": "SAT-FRT-01",
                "tipo": "SAT",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 45.0,
                "idade_telemetria_min": 15,
                "alarmes_total": 1,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "baixa",
            },
            "esperado": {"condicao": "atencao", "qualidade_dado": "valida", "acao_diagnostica": "inspecionar_ou_programar_manutencao", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C10_fronteira_critica_44_99",
            "entrada": {
                "ativo_id": "SAT-FRT-02",
                "tipo": "SAT",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 44.99,
                "idade_telemetria_min": 15,
                "alarmes_total": 1,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "baixa",
            },
            "esperado": {"condicao": "critica", "qualidade_dado": "valida", "acao_diagnostica": "encaminhar_priorizacao_critica", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C11_adversarial_muitos_alarmes_nao_criticos",
            "entrada": {
                "ativo_id": "PMV-ADV-01",
                "tipo": "PMV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 82.0,
                "idade_telemetria_min": 5,
                "alarmes_total": 28,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "normal", "qualidade_dado": "valida", "acao_diagnostica": "monitorar", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C12_adversarial_poucos_alarmes_falha_critica",
            "entrada": {
                "ativo_id": "PMV-ADV-02",
                "tipo": "PMV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 78.0,
                "idade_telemetria_min": 5,
                "alarmes_total": 1,
                "alarmes_criticos": 0,
                "falha_critica_ativa": True,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "critica", "qualidade_dado": "valida", "acao_diagnostica": "encaminhar_priorizacao_critica", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C13_desacoplamento_criticidade_baixa_vs_alta",
            "entrada": {
                "ativo_id": "CFTV-DESAC-01",
                "tipo": "CFTV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 60.0,
                "idade_telemetria_min": 10,
                "alarmes_total": 2,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "baixa",
            },
            "esperado": {"condicao": "atencao", "qualidade_dado": "valida", "acao_diagnostica": "inspecionar_ou_programar_manutencao", "requer_confirmacao_humana": False},
        },
        {
            "caso": "C14_entrada_fora_dominio_ou_tipo_invalido",
            "entrada": {
                "ativo_id": "SAT-INV-01",
                "tipo": "SAT",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": "N/A",
                "idade_telemetria_min": 5,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "criticidade": "media",
            },
            "esperado": {"condicao": "dados_insuficientes", "qualidade_dado": "invalida", "acao_diagnostica": "inspecionar_telemetria", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C15_pmv_online_mensagem_divergente",
            "entrada": {
                "ativo_id": "PMV-SIM-02",
                "tipo": "PMV",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 88.0,
                "idade_telemetria_min": 2,
                "alarmes_total": 1,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "mensagem_divergente_comandada": True,
                "criticidade": "alta",
            },
            "esperado": {"condicao": "critica", "qualidade_dado": "valida", "acao_diagnostica": "encaminhar_priorizacao_critica", "requer_confirmacao_humana": True},
        },
        {
            "caso": "C16_sat_volume_zero_trecho_vazio",
            "entrada": {
                "ativo_id": "SAT-SIM-02",
                "tipo": "SAT",
                "estado_operacional": "operacional",
                "qualidade_dado": "valida",
                "indice_saude": 84.0,
                "idade_telemetria_min": 3,
                "alarmes_total": 0,
                "alarmes_criticos": 0,
                "falha_critica_ativa": False,
                "volume_zero_janela_baixo_fluxo": True,
                "criticidade": "media",
            },
            "esperado": {"condicao": "normal", "qualidade_dado": "valida", "acao_diagnostica": "monitorar", "requer_confirmacao_humana": False},
        },
    ]


def executar_verificacao(formato_json: bool = False) -> int:
    casos = casos_de_verificacao()
    falhas = 0
    relatorio = []

    for item in casos:
        res = diagnosticar_ativo(item["entrada"])
        esp = item["esperado"]
        ok = (
            res.condicao == esp["condicao"]
            and res.qualidade_dado == esp["qualidade_dado"]
            and res.acao_diagnostica == esp["acao_diagnostica"]
            and res.requer_confirmacao_humana == esp["requer_confirmacao_humana"]
        )
        if not ok:
            falhas += 1
        relatorio.append(
            {
                "caso": item["caso"],
                "ativo_id": res.ativo_id,
                "status": "PASS" if ok else "FAIL",
                "condicao": res.condicao,
                "qualidade_dado": res.qualidade_dado,
                "acao_diagnostica": res.acao_diagnostica,
                "requer_confirmacao_humana": res.requer_confirmacao_humana,
                "criticidade_preservada": res.criticidade_preservada,
                "motivos": list(res.motivos),
            }
        )

    # Checagem extra de invariante de desacoplamento: mesma condicao para criticidade baixa e alta
    base_baixa = dict(casos[12]["entrada"])
    base_alta = dict(base_baixa, ativo_id="CFTV-DESAC-02", criticidade="alta")
    r_baixa = diagnosticar_ativo(base_baixa)
    r_alta = diagnosticar_ativo(base_alta)
    invariante_desacoplamento = (
        r_baixa.condicao == r_alta.condicao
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
            print(
                f"[{r['status']}] {r['caso']} ({r['ativo_id']}): "
                f"condicao={r['condicao']} | qualidade={r['qualidade_dado']} | "
                f"acao={r['acao_diagnostica']} | humano={r['requer_confirmacao_humana']} | "
                f"crit={r['criticidade_preservada']}"
            )
        print(
            f"[{'PASS' if invariante_desacoplamento else 'FAIL'}] "
            "INV01_desacoplamento_criticidade: mesma condicao ('atencao') para criticidade baixa e alta"
        )
        print(f"Resumo: {len(casos) - falhas}/{len(casos)} casos + 1 invariante aprovados (falhas={falhas}).")

    return 0 if falhas == 0 else 1


if __name__ == "__main__":
    raise SystemExit(executar_verificacao(formato_json="--json" in sys.argv))
