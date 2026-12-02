#!/usr/bin/env python3
"""Verificacao independente do contrato de dados, calculos e fronteiras do CMA.

Uso:
    python3 scripts/verificacao/davi/verificar_contrato.py
    python3 scripts/verificacao/davi/verificar_contrato.py --dados-dir dados

Usa apenas a biblioteca padrao do Python 3. Nao altera arquivos de producao.
Pesos, limiares e registros sinteticos sao hipoteses didaticas da Sprint 1,
nao parametros operacionais oficiais da Motiva.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

VERSAO_REGRA = "cma-verificacao-v1.1"
TIPOS_VALIDOS = {"CFTV", "PMV", "SAT"}
CRITICIDADES_VALIDAS = {"baixa", "media", "alta"}
TIPOS_EVENTO_VALIDOS = {"telemetria", "alarme", "manutencao", "inspecao"}
ESTADOS_OPERACIONAIS_VALIDOS = {"operante", "degradado", "indisponivel", "desconhecido"}
ORIGEM_SINTETICA = "simulacao_cma"
RODOVIA_SINTETICA = "SIM-01"

CABECALHO_ATIVOS = [
    "ativo_id",
    "tipo",
    "rodovia_simulada",
    "trecho_simulado",
    "km_simulado",
    "criticidade",
    "justificativa_criticidade",
    "origem",
]
CABECALHO_HISTORICO = [
    "evento_id",
    "ativo_id",
    "data_hora",
    "registrado_em",
    "tipo_evento",
    "origem",
    "estado_operacional",
    "indisponibilidade_min",
    "verificacoes_previstas",
    "verificacoes_validas",
    "verificacoes_falhas",
    "codigo_evento",
    "descricao",
]

JANELA_MIN = 60.0
VERIFICACOES_PREVISTAS_PADRAO = 10
IDADE_MAXIMA_SEG = 3600  # 60:00 exato (0 <= idade <= 60 min valido; 60:01 invalido)
PESO_INDISPONIBILIDADE = 0.6
PESO_FALHAS = 0.4

CRITICIDADE_RANK = {"alta": 0, "media": 1, "baixa": 2}
CONDICAO_RANK = {"critica": 0, "indeterminada": 1, "atencao": 2, "normal": 3}
PRIORIDADE_RANK = {
    "priorizar_atendimento": 0,
    "programar_manutencao": 1,
    "inspecionar": 2,
    "monitorar": 3,
}


@dataclass(frozen=True)
class ResultadoAvaliacao:
    recomendacao_id: str
    versao_regra: str
    avaliado_em: str
    ativo_id: str
    evento_ids_base: tuple[str, ...]
    qualidade_dado: str
    indice_saude: float | None
    condicao: str
    criticidade: str
    prioridade: str
    motivo: str
    requer_confirmacao_humana: bool
    ultimo_valido_historico: dict[str, Any] | None = None


def parse_rfc3339(valor: str) -> datetime:
    """Valida timestamp RFC 3339 exigindo offset explicito."""
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("Timestamp vazio ou nao textual.")
    texto = valor.strip()
    if texto.endswith("Z"):
        texto = texto[:-1] + "+00:00"
    dt = datetime.fromisoformat(texto)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"Timestamp sem offset RFC 3339: {valor!r}")
    return dt


def ler_csv_estrito(caminho: Path, cabecalho_esperado: list[str]) -> tuple[list[dict[str, str]], list[str]]:
    """Le CSV com csv.reader validando cabecalho exato e largura de todas as linhas."""
    erros: list[str] = []
    registros: list[dict[str, str]] = []
    with caminho.open(encoding="utf-8", newline="") as f:
        leitor = csv.reader(f)
        try:
            cabecalho = next(leitor)
        except StopIteration:
            return [], [f"{caminho.name}: arquivo vazio."]

        if cabecalho != cabecalho_esperado:
            erros.append(
                f"{caminho.name}: cabecalho divergente. Esperado={cabecalho_esperado}, obtido={cabecalho}"
            )
            return [], erros

        largura = len(cabecalho_esperado)
        for num_linha, linha in enumerate(leitor, start=2):
            if len(linha) != largura:
                erros.append(
                    f"{caminho.name} linha {num_linha}: largura {len(linha)} != {largura} colunas esperadas."
                )
                continue
            registros.append(dict(zip(cabecalho_esperado, linha)))
    return registros, erros


def validar_ativo(registro: dict[str, Any]) -> list[str]:
    """Valida um registro do cadastro de ativos simulados."""
    erros: list[str] = []
    for campo in CABECALHO_ATIVOS:
        val = registro.get(campo)
        if val is None or str(val).strip() == "":
            erros.append(f"Campo obrigatorio ausente no cadastro: {campo}")

    if erros:
        return erros

    if registro["tipo"] not in TIPOS_VALIDOS:
        erros.append(f"Tipo invalido: {registro['tipo']!r}")
    if registro["criticidade"] not in CRITICIDADES_VALIDAS:
        erros.append(f"Criticidade invalida: {registro['criticidade']!r}")
    if registro["origem"] != ORIGEM_SINTETICA:
        erros.append(f"Origem esperada {ORIGEM_SINTETICA!r}, obtida {registro['origem']!r}")
    if registro["rodovia_simulada"] != RODOVIA_SINTETICA:
        erros.append(
            f"Rodovia simulada esperada {RODOVIA_SINTETICA!r}, obtida {registro['rodovia_simulada']!r}"
        )
    try:
        km = float(registro["km_simulado"])
        if km < 0:
            erros.append(f"km_simulado negativo: {km}")
    except (TypeError, ValueError):
        erros.append(f"km_simulado nao numerico: {registro['km_simulado']!r}")

    for campo_gps in ("latitude", "longitude", "lat", "lon", "gps"):
        if campo_gps in registro and str(registro[campo_gps]).strip() != "":
            erros.append(f"Coordenada GPS nao permitida no contrato sintetico: {campo_gps}")

    return erros


def _parse_optional_float(valor: Any, nome: str, erros: list[str]) -> float | None:
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        return None
    try:
        num = float(valor)
    except (TypeError, ValueError):
        erros.append(f"{nome} invalido: {valor!r}")
        return None
    if math.isnan(num) or math.isinf(num):
        erros.append(f"{nome} nao finito: {valor!r}")
        return None
    return num


def _parse_optional_int(valor: Any, nome: str, erros: list[str]) -> int | None:
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        return None
    try:
        if isinstance(valor, bool):
            raise ValueError("bool nao e int valido")
        num_f = float(valor)
        if not num_f.is_integer():
            raise ValueError("nao inteiro")
        return int(num_f)
    except (TypeError, ValueError):
        erros.append(f"{nome} inteiro invalido: {valor!r}")
        return None


def validar_evento(evento: dict[str, Any], ativos_por_id: dict[str, dict[str, Any]]) -> list[str]:
    """Valida um evento do historico simulado quanto a tipos, dominios e invariantes."""
    erros: list[str] = []
    for campo in ("evento_id", "ativo_id", "data_hora", "registrado_em", "tipo_evento", "origem"):
        val = evento.get(campo)
        if val is None or str(val).strip() == "":
            erros.append(f"Campo obrigatorio ausente no evento: {campo}")
    if erros:
        return erros

    if evento["ativo_id"] not in ativos_por_id:
        erros.append(f"ativo_id inexistente no cadastro: {evento['ativo_id']!r}")
    if evento["tipo_evento"] not in TIPOS_EVENTO_VALIDOS:
        erros.append(f"tipo_evento invalido: {evento['tipo_evento']!r}")
    if evento["origem"] != ORIGEM_SINTETICA:
        erros.append(f"origem invalida no evento: {evento['origem']!r}")

    estado = evento.get("estado_operacional")
    if estado is not None and str(estado).strip() != "" and estado not in ESTADOS_OPERACIONAIS_VALIDOS:
        erros.append(f"estado_operacional invalido: {estado!r}")

    try:
        dt_obs = parse_rfc3339(evento["data_hora"])
    except ValueError as exc:
        erros.append(str(exc))
        dt_obs = None
    try:
        dt_reg = parse_rfc3339(evento["registrado_em"])
    except ValueError as exc:
        erros.append(str(exc))
        dt_reg = None

    if dt_obs and dt_reg and dt_reg < dt_obs:
        erros.append("registrado_em anterior a data_hora da observacao.")

    indisp = _parse_optional_float(evento.get("indisponibilidade_min"), "indisponibilidade_min", erros)
    prev = _parse_optional_int(evento.get("verificacoes_previstas"), "verificacoes_previstas", erros)
    val = _parse_optional_int(evento.get("verificacoes_validas"), "verificacoes_validas", erros)
    falhas = _parse_optional_int(evento.get("verificacoes_falhas"), "verificacoes_falhas", erros)

    if indisp is not None and not (0.0 <= indisp <= JANELA_MIN):
        erros.append(f"indisponibilidade_min fora de [0, 60]: {indisp}")
    if prev is not None and prev <= 0:
        erros.append(f"verificacoes_previstas deve ser > 0: {prev}")
    if val is not None and val < 0:
        erros.append(f"verificacoes_validas negativo: {val}")
    if falhas is not None and falhas < 0:
        erros.append(f"verificacoes_falhas negativo: {falhas}")
    if val is not None and prev is not None and val > prev:
        erros.append(f"verificacoes_validas ({val}) > verificacoes_previstas ({prev})")
    if falhas is not None and val is not None and falhas > val:
        erros.append(f"verificacoes_falhas ({falhas}) > verificacoes_validas ({val})")

    return erros


def validar_unicidade_janelas(eventos: list[dict[str, Any]]) -> list[str]:
    """Detecta colisao da chave (ativo_id, data_hora) em eventos de telemetria."""
    erros: list[str] = []
    vistas: dict[tuple[str, datetime], str] = {}
    for ev in eventos:
        if ev.get("tipo_evento") != "telemetria":
            continue
        try:
            chave = (ev["ativo_id"], parse_rfc3339(ev["data_hora"]))
        except ValueError:
            continue
        if chave in vistas:
            erros.append(
                f"Colisao de janela de telemetria para {ev['ativo_id']} em {ev['data_hora']}: "
                f"{vistas[chave]} e {ev.get('evento_id')}"
            )
        else:
            vistas[chave] = str(ev.get("evento_id", ""))
    return erros


def calcular_indice_saude(
    indisponibilidade_min: float | None,
    verificacoes_previstas: int | None,
    verificacoes_validas: int | None,
    verificacoes_falhas: int | None,
) -> tuple[float | None, str]:
    """Calcula H em [0, 100] somente com cobertura completa (10/10) e entradas presentes."""
    if (
        verificacoes_previstas is None
        or verificacoes_validas is None
        or verificacoes_validas == 0
    ):
        return None, "ausente"
    if (
        verificacoes_validas < verificacoes_previstas
        or indisponibilidade_min is None
        or verificacoes_falhas is None
    ):
        return None, "incompleta"

    pen_indisp = 100.0 * (indisponibilidade_min / JANELA_MIN)
    pen_falhas = 100.0 * (verificacoes_falhas / verificacoes_validas)
    h = 100.0 - (PESO_INDISPONIBILIDADE * pen_indisp) - (PESO_FALHAS * pen_falhas)
    h = max(0.0, min(100.0, h))
    return h, "valida"


def classificar_condicao_por_h(h: float | None) -> str:
    """Cortes sem arredondamento: normal >= 80, atencao [50, 80), critica < 50."""
    if h is None:
        return "indeterminada"
    if h >= 80.0:
        return "normal"
    if h >= 50.0:
        return "atencao"
    return "critica"


def recomendar_prioridade(condicao: str, criticidade: str) -> tuple[str, bool]:
    """Politica simplificada de referencia para verificacao de prioridade e desempates."""
    if condicao == "critica":
        return "priorizar_atendimento", True
    if condicao == "indeterminada":
        return "inspecionar", True
    if condicao == "atencao":
        if criticidade == "alta":
            return "programar_manutencao", True
        return "inspecionar", False
    return "monitorar", False


def avaliar_ativo(
    ativo: dict[str, Any],
    eventos_ativo: list[dict[str, Any]],
    avaliado_em: str,
    rec_seq: int = 1,
) -> ResultadoAvaliacao:
    """Avalia um ativo no instante avaliado_em ignorando eventos ainda nao registrados no recorte."""
    dt_eval = parse_rfc3339(avaliado_em)

    # Sem vazamento de futuro: considera apenas eventos conhecidos no recorte (registrado_em <= avaliado_em e data_hora <= avaliado_em)
    eventos_conhecidos = [
        e
        for e in eventos_ativo
        if parse_rfc3339(e["registrado_em"]) <= dt_eval and parse_rfc3339(e["data_hora"]) <= dt_eval
    ]

    # Inspecao independente atual com falha funcional confirmada (0 <= idade <= 60 min)
    inspecoes_criticas = [
        e
        for e in eventos_conhecidos
        if e.get("tipo_evento") == "inspecao"
        and e.get("codigo_evento") == "FALHA_FUNCIONAL_CONFIRMADA"
        and e.get("estado_operacional") == "indisponivel"
        and 0.0 <= (dt_eval - parse_rfc3339(e["data_hora"])).total_seconds() <= IDADE_MAXIMA_SEG
    ]

    telemetrias = [e for e in eventos_conhecidos if e["tipo_evento"] == "telemetria"]
    telemetrias_ord = sorted(
        telemetrias,
        key=lambda e: (parse_rfc3339(e["data_hora"]), parse_rfc3339(e["registrado_em"])),
    )

    if not telemetrias_ord:
        if inspecoes_criticas:
            ids_insp = tuple(e["evento_id"] for e in inspecoes_criticas)
            prioridade, conf = recomendar_prioridade("critica", ativo["criticidade"])
            return ResultadoAvaliacao(
                recomendacao_id=f"REC-VER-{rec_seq:03d}",
                versao_regra=VERSAO_REGRA,
                avaliado_em=avaliado_em,
                ativo_id=ativo["ativo_id"],
                evento_ids_base=ids_insp,
                qualidade_dado="ausente",
                indice_saude=None,
                condicao="critica",
                criticidade=ativo["criticidade"],
                prioridade=prioridade,
                motivo="Inspecao independente atual com FALHA_FUNCIONAL_CONFIRMADA prevalece sem telemetria.",
                requer_confirmacao_humana=conf,
            )
        prioridade, conf = recomendar_prioridade("indeterminada", ativo["criticidade"])
        return ResultadoAvaliacao(
            recomendacao_id=f"REC-VER-{rec_seq:03d}",
            versao_regra=VERSAO_REGRA,
            avaliado_em=avaliado_em,
            ativo_id=ativo["ativo_id"],
            evento_ids_base=(),
            qualidade_dado="ausente",
            indice_saude=None,
            condicao="indeterminada",
            criticidade=ativo["criticidade"],
            prioridade=prioridade,
            motivo="Nenhuma telemetria registrada no recorte para o ativo.",
            requer_confirmacao_humana=conf,
        )

    # Identifica ultimo evento historico valido (10/10) para contexto sem promove-lo a atual
    ultimo_valido: dict[str, Any] | None = None
    for ev in telemetrias_ord:
        erros_tmp: list[str] = []
        h_ev, q_ev = calcular_indice_saude(
            _parse_optional_float(ev.get("indisponibilidade_min"), "indisponibilidade_min", erros_tmp),
            _parse_optional_int(ev.get("verificacoes_previstas"), "verificacoes_previstas", erros_tmp),
            _parse_optional_int(ev.get("verificacoes_validas"), "verificacoes_validas", erros_tmp),
            _parse_optional_int(ev.get("verificacoes_falhas"), "verificacoes_falhas", erros_tmp),
        )
        if q_ev == "valida" and h_ev is not None:
            idade_hist_min = (dt_eval - parse_rfc3339(ev["data_hora"])).total_seconds() / 60.0
            ultimo_valido = {
                "evento_id": ev["evento_id"],
                "data_hora": ev["data_hora"],
                "indice_saude": h_ev,
                "condicao": classificar_condicao_por_h(h_ev),
                "idade_min": round(idade_hist_min, 2),
            }

    atual = telemetrias_ord[-1]
    dt_atual = parse_rfc3339(atual["data_hora"])
    idade_seg = (dt_eval - dt_atual).total_seconds()

    erros_tmp = []
    indisp = _parse_optional_float(atual.get("indisponibilidade_min"), "indisponibilidade_min", erros_tmp)
    prev = _parse_optional_int(atual.get("verificacoes_previstas"), "verificacoes_previstas", erros_tmp)
    val = _parse_optional_int(atual.get("verificacoes_validas"), "verificacoes_validas", erros_tmp)
    falhas = _parse_optional_int(atual.get("verificacoes_falhas"), "verificacoes_falhas", erros_tmp)

    h_atual, qualidade = calcular_indice_saude(indisp, prev, val, falhas)

    if idade_seg > IDADE_MAXIMA_SEG:
        qualidade = "desatualizada"
        h_atual = None

    if inspecoes_criticas:
        condicao = "critica"
        motivo = (
            f"Inspecao independente atual com FALHA_FUNCIONAL_CONFIRMADA prevalece "
            f"(qualidade={qualidade}, H={h_atual})."
        )
    elif qualidade != "valida":
        condicao = "indeterminada"
        motivo = (
            f"Indice nulo por qualidade_dado={qualidade} "
            f"(idade={idade_seg:.0f}s, validas={val}/{prev})."
        )
    else:
        condicao = classificar_condicao_por_h(h_atual)
        motivo = (
            f"H={h_atual:.2f} (indisp={indisp} min, falhas={falhas}/{val}) "
            f"classificado como {condicao}."
        )

    prioridade, conf = recomendar_prioridade(condicao, ativo["criticidade"])
    eventos_base = (atual["evento_id"],)
    if inspecoes_criticas:
        ids_insp = tuple(e["evento_id"] for e in inspecoes_criticas)
        eventos_base = tuple(dict.fromkeys((*eventos_base, *ids_insp)))

    return ResultadoAvaliacao(
        recomendacao_id=f"REC-VER-{rec_seq:03d}",
        versao_regra=VERSAO_REGRA,
        avaliado_em=avaliado_em,
        ativo_id=ativo["ativo_id"],
        evento_ids_base=eventos_base,
        qualidade_dado=qualidade,
        indice_saude=h_atual,
        condicao=condicao,
        criticidade=ativo["criticidade"],
        prioridade=prioridade,
        motivo=motivo,
        requer_confirmacao_humana=conf,
        ultimo_valido_historico=ultimo_valido if qualidade != "valida" else None,
    )


def ordenar_recomendacoes(resultados: list[ResultadoAvaliacao]) -> list[ResultadoAvaliacao]:
    """Ordenacao deterministica por prioridade, criticidade, condicao, menor H e ativo_id."""
    return sorted(
        resultados,
        key=lambda r: (
            PRIORIDADE_RANK[r.prioridade],
            CRITICIDADE_RANK[r.criticidade],
            CONDICAO_RANK[r.condicao],
            r.indice_saude if r.indice_saude is not None else -1.0,
            r.ativo_id,
        ),
    )


def regressao_linear_simples(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """Ajusta y = a*x + b por minimos quadrados."""
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("Sao necessarios pelo menos 2 pontos validos.")
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        raise ValueError("Variancia nula em x; inclinacao indefinida.")
    a = num / den
    b = my - a * mx
    return a, b


def executar_bateria_independente() -> tuple[int, int]:
    """Executa 19 verificacoes independentes de cenarios, fronteiras e contraexemplos."""
    ativos = [
        {
            "ativo_id": "CFTV-SIM-01",
            "tipo": "CFTV",
            "rodovia_simulada": "SIM-01",
            "trecho_simulado": "Alfa",
            "km_simulado": "12",
            "criticidade": "media",
            "justificativa_criticidade": "Monitoramento visual de trecho de trafego moderado.",
            "origem": "simulacao_cma",
        },
        {
            "ativo_id": "PMV-SIM-01",
            "tipo": "PMV",
            "rodovia_simulada": "SIM-01",
            "trecho_simulado": "Beta",
            "km_simulado": "28",
            "criticidade": "alta",
            "justificativa_criticidade": "Sinalizacao dinamica antes de trecho critico de serra.",
            "origem": "simulacao_cma",
        },
        {
            "ativo_id": "SAT-SIM-01",
            "tipo": "SAT",
            "rodovia_simulada": "SIM-01",
            "trecho_simulado": "Gama",
            "km_simulado": "43",
            "criticidade": "alta",
            "justificativa_criticidade": "Deteccao de fluxo e incidentes em ponto de alta demanda.",
            "origem": "simulacao_cma",
        },
    ]
    ativos_por_id = {a["ativo_id"]: a for a in ativos}
    checks: list[tuple[str, bool, str]] = []

    def registrar(nome: str, cond: bool, detalhe: str) -> None:
        checks.append((nome, cond, detalhe))

    # 1. Validacao do cadastro dos 3 ativos
    erros_cad = [e for a in ativos for e in validar_ativo(a)]
    registrar("01_cadastro_3_ativos_validos", len(erros_cad) == 0, f"erros={erros_cad}")

    # 2-4. Cenarios principais em 30/11/2026 10:05 -03:00 (todos registrados ate 10:03)
    t_eval = "2026-11-30T10:05:00-03:00"
    ev_cftv = {
        "evento_id": "CFTV-TEL-1000",
        "ativo_id": "CFTV-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:02:00-03:00",
        "tipo_evento": "telemetria",
        "origem": "simulacao_cma",
        "estado_operacional": "operante",
        "indisponibilidade_min": "0",
        "verificacoes_previstas": "10",
        "verificacoes_validas": "10",
        "verificacoes_falhas": "0",
        "codigo_evento": "",
        "descricao": "Operacao nominal.",
    }
    ev_pmv = {
        "evento_id": "PMV-TEL-1000",
        "ativo_id": "PMV-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:02:00-03:00",
        "tipo_evento": "telemetria",
        "origem": "simulacao_cma",
        "estado_operacional": "degradado",
        "indisponibilidade_min": "12",
        "verificacoes_previstas": "10",
        "verificacoes_validas": "10",
        "verificacoes_falhas": "3",
        "codigo_evento": "",
        "descricao": "Degradacao moderada de legibilidade.",
    }
    ev_sat = {
        "evento_id": "SAT-TEL-1000",
        "ativo_id": "SAT-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:02:00-03:00",
        "tipo_evento": "telemetria",
        "origem": "simulacao_cma",
        "estado_operacional": "indisponivel",
        "indisponibilidade_min": "54",
        "verificacoes_previstas": "10",
        "verificacoes_validas": "10",
        "verificacoes_falhas": "9",
        "codigo_evento": "",
        "descricao": "Perda severa de deteccao de faixas.",
    }
    ev_sat_alarme = {
        "evento_id": "SAT-ALR-1000",
        "ativo_id": "SAT-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:01:00-03:00",
        "tipo_evento": "alarme",
        "origem": "simulacao_cma",
        "estado_operacional": "",
        "indisponibilidade_min": "",
        "verificacoes_previstas": "",
        "verificacoes_validas": "",
        "verificacoes_falhas": "",
        "codigo_evento": "SAT_SEM_LEITURA",
        "descricao": "Alarme unico do coletor.",
    }
    ev_sat_insp = {
        "evento_id": "SAT-INSP-1000",
        "ativo_id": "SAT-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:03:00-03:00",
        "tipo_evento": "inspecao",
        "origem": "simulacao_cma",
        "estado_operacional": "indisponivel",
        "indisponibilidade_min": "",
        "verificacoes_previstas": "",
        "verificacoes_validas": "",
        "verificacoes_falhas": "",
        "codigo_evento": "FALHA_FUNCIONAL_CONFIRMADA",
        "descricao": "Passagem de teste sem registro local com canal ativo.",
    }

    r_cftv = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv], t_eval, 1)
    r_pmv = avaliar_ativo(ativos_por_id["PMV-SIM-01"], [ev_pmv], t_eval, 2)
    r_sat = avaliar_ativo(ativos_por_id["SAT-SIM-01"], [ev_sat, ev_sat_alarme, ev_sat_insp], t_eval, 3)

    registrar(
        "02_cenario_normal_CFTV_H100",
        r_cftv.indice_saude == 100.0 and r_cftv.condicao == "normal" and r_cftv.prioridade == "monitorar",
        f"H={r_cftv.indice_saude}, cond={r_cftv.condicao}, prio={r_cftv.prioridade}",
    )
    registrar(
        "03_cenario_atencao_PMV_H76",
        r_pmv.indice_saude == 76.0 and r_pmv.condicao == "atencao" and r_pmv.prioridade == "programar_manutencao",
        f"H={r_pmv.indice_saude}, cond={r_pmv.condicao}, prio={r_pmv.prioridade}",
    )
    registrar(
        "04_cenario_critico_SAT_H10_unico_alarme",
        r_sat.indice_saude == 10.0 and r_sat.condicao == "critica" and r_sat.prioridade == "priorizar_atendimento",
        f"H={r_sat.indice_saude}, cond={r_sat.condicao}, prio={r_sat.prioridade}",
    )

    # 5. Cobertura 9/10 (fronteira sintetica separada) anula H e preserva ultimo valido historico
    ev_pmv_9_10 = {
        **ev_pmv,
        "evento_id": "PMV-TEL-1100-9DE10",
        "data_hora": "2026-11-30T11:00:00-03:00",
        "registrado_em": "2026-11-30T11:02:00-03:00",
        "verificacoes_validas": "9",
        "verificacoes_falhas": "0",
        "indisponibilidade_min": "0",
    }
    r_pmv_inc = avaliar_ativo(
        ativos_por_id["PMV-SIM-01"],
        [ev_pmv, ev_pmv_9_10],
        "2026-11-30T11:05:00-03:00",
        4,
    )
    registrar(
        "05_fronteira_cobertura_9_de_10_anula_H",
        r_pmv_inc.indice_saude is None
        and r_pmv_inc.qualidade_dado == "incompleta"
        and r_pmv_inc.condicao == "indeterminada"
        and r_pmv_inc.ultimo_valido_historico is not None
        and r_pmv_inc.ultimo_valido_historico["indice_saude"] == 76.0,
        f"H={r_pmv_inc.indice_saude}, qual={r_pmv_inc.qualidade_dado}, hist={r_pmv_inc.ultimo_valido_historico}",
    )

    # 6. Ausencia total 0/10 (caso PMV-TEL-1100: indisponibilidade e falhas vazios) sem divisao por zero
    ev_pmv_1100_real = {
        **ev_pmv,
        "evento_id": "PMV-TEL-1100",
        "data_hora": "2026-11-30T11:00:00-03:00",
        "registrado_em": "2026-11-30T11:02:00-03:00",
        "estado_operacional": "desconhecido",
        "indisponibilidade_min": "",
        "verificacoes_validas": "0",
        "verificacoes_falhas": "",
        "codigo_evento": "CANAL_SEM_RESPOSTA",
    }
    r_zero = avaliar_ativo(
        ativos_por_id["PMV-SIM-01"],
        [ev_pmv, ev_pmv_1100_real],
        "2026-11-30T11:05:00-03:00",
        5,
    )
    registrar(
        "06_ausencia_0_de_10_sem_divisao_zero",
        r_zero.indice_saude is None
        and r_zero.qualidade_dado == "ausente"
        and r_zero.condicao == "indeterminada",
        f"H={r_zero.indice_saude}, qual={r_zero.qualidade_dado}, cond={r_zero.condicao}",
    )

    # 7. Atualidade exata 60:00 (valido) vs 60:01 (desatualizada)
    r_60_00 = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv], "2026-11-30T11:00:00-03:00", 6)
    r_60_01 = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv], "2026-11-30T11:00:01-03:00", 7)
    registrar(
        "07_fronteira_atualidade_60m00s_vs_60m01s",
        r_60_00.qualidade_dado == "valida"
        and r_60_00.indice_saude == 100.0
        and r_60_01.qualidade_dado == "desatualizada"
        and r_60_01.indice_saude is None
        and r_60_01.condicao == "indeterminada",
        f"60:00=({r_60_00.qualidade_dado},H={r_60_00.indice_saude}) | 60:01=({r_60_01.qualidade_dado},H={r_60_01.indice_saude})",
    )

    # 8. Cortes sem arredondamento: 80.0 / 79.99 / 50.0 / 49.99
    cortes_ok = (
        classificar_condicao_por_h(80.0) == "normal"
        and classificar_condicao_por_h(79.99) == "atencao"
        and classificar_condicao_por_h(50.0) == "atencao"
        and classificar_condicao_por_h(49.99) == "critica"
    )
    registrar(
        "08_cortes_sem_arredondamento_80_e_50",
        cortes_ok,
        "80.0->normal, 79.99->atencao, 50.0->atencao, 49.99->critica",
    )

    # 9. Inspecao independente atual prevalece mesmo com H nulo, H normal ou sem telemetria
    ev_insp_pmv = {
        **ev_sat_insp,
        "evento_id": "PMV-INSP-1055",
        "ativo_id": "PMV-SIM-01",
        "data_hora": "2026-11-30T10:55:00-03:00",
        "registrado_em": "2026-11-30T10:56:00-03:00",
    }
    r_insp_h_nulo = avaliar_ativo(ativos_por_id["PMV-SIM-01"], [ev_pmv_9_10, ev_insp_pmv], "2026-11-30T11:05:00-03:00", 8)
    ev_insp_cftv = {
        **ev_sat_insp,
        "evento_id": "CFTV-INSP-1000",
        "ativo_id": "CFTV-SIM-01",
        "data_hora": "2026-11-30T10:00:00-03:00",
        "registrado_em": "2026-11-30T10:03:00-03:00",
    }
    r_insp_h_normal = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv, ev_insp_cftv], t_eval, 9)
    r_insp_sem_tel = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_insp_cftv], t_eval, 10)
    registrar(
        "09_inspecao_funcional_prevalece_H_nulo_H_normal_e_sem_tel",
        r_insp_h_nulo.condicao == "critica"
        and r_insp_h_normal.condicao == "critica"
        and r_insp_h_normal.indice_saude == 100.0
        and r_insp_sem_tel.condicao == "critica"
        and r_insp_sem_tel.indice_saude is None,
        f"H_nulo={r_insp_h_nulo.condicao}, H_normal={r_insp_h_normal.condicao}, sem_tel={r_insp_sem_tel.condicao}",
    )

    # 10. Multiplos alarmes informativos sem degradacao nao derrubam H=100
    alarmes_info = [
        {
            **ev_sat_alarme,
            "evento_id": f"CFTV-ALR-INFO-{i}",
            "ativo_id": "CFTV-SIM-01",
            "codigo_evento": "INFO_RECONEXAO_BREVE",
            "descricao": "Evento informativo sem perda funcional.",
        }
        for i in range(1, 6)
    ]
    r_info = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv, *alarmes_info], t_eval, 11)
    registrar(
        "10_multiplos_alarmes_informativos_nao_inflam_risco",
        r_info.indice_saude == 100.0 and r_info.condicao == "normal",
        f"H={r_info.indice_saude}, cond={r_info.condicao} com 5 alarmes informativos",
    )

    # 11. Reprocessamento fora de ordem: evento antigo registrado depois nao sobrescreve janela atual
    ev_tardio = {
        **ev_cftv,
        "evento_id": "CFTV-TEL-0900-TARDIO",
        "data_hora": "2026-11-30T09:00:00-03:00",
        "registrado_em": "2026-11-30T10:04:00-03:00",
        "indisponibilidade_min": "30",
        "verificacoes_falhas": "5",
    }
    r_reproc = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv, ev_tardio], t_eval, 12)
    registrar(
        "11_reprocessamento_fora_de_ordem_preserva_janela_atual",
        r_reproc.evento_ids_base == ("CFTV-TEL-1000",) and r_reproc.indice_saude == 100.0,
        f"base={r_reproc.evento_ids_base}, H={r_reproc.indice_saude}",
    )

    # 12. Desempate de mesma condicao (H=76) com criticidades distintas (PMV alta vs CFTV media)
    ev_cftv_76 = {
        **ev_cftv,
        "evento_id": "CFTV-TEL-0900",
        "indisponibilidade_min": "12",
        "verificacoes_falhas": "3",
    }
    r_cftv_76 = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv_76], t_eval, 13)
    ord_desempate = ordenar_recomendacoes([r_cftv_76, r_pmv])
    registrar(
        "12_desempate_mesmo_H76_prioriza_criticidade_alta",
        ord_desempate[0].ativo_id == "PMV-SIM-01" and ord_desempate[1].ativo_id == "CFTV-SIM-01",
        f"ordem={[r.ativo_id for r in ord_desempate]} (ambos H=76)",
    )

    # 13. Regressao linear da serie PMV (08:00=94, 09:00=86, 10:00=76)
    a, b = regressao_linear_simples([0.0, 1.0, 2.0], [94.0, 86.0, 76.0])
    h_prev_t3 = a * 3.0 + b
    registrar(
        "13_tendencia_linear_PMV_94_86_76",
        math.isclose(a, -9.0, abs_tol=1e-9) and math.isclose(h_prev_t3, 67.3333333333, abs_tol=1e-6),
        f"a={a:.4f} pts/h, b={b:.4f}, H_hat(11:00)={h_prev_t3:.2f}",
    )

    # 14. Invariantes violadas devem ser rejeitadas
    casos_invalidos = [
        ("falhas>validas", {**ev_cftv, "verificacoes_validas": "5", "verificacoes_falhas": "6"}),
        ("validas>previstas", {**ev_cftv, "verificacoes_validas": "11", "verificacoes_previstas": "10"}),
        ("indisp>60", {**ev_cftv, "indisponibilidade_min": "61"}),
        ("indisp<0", {**ev_cftv, "indisponibilidade_min": "-1"}),
        ("sem_offset", {**ev_cftv, "data_hora": "2026-11-30T10:00:00"}),
        ("ativo_inexistente", {**ev_cftv, "ativo_id": "CALLBOX-99"}),
    ]
    rejeicoes = {nome: len(validar_evento(ev, ativos_por_id)) > 0 for nome, ev in casos_invalidos}
    registrar(
        "14_invariantes_violadas_rejeitadas",
        all(rejeicoes.values()),
        f"rejeicoes={rejeicoes}",
    )

    # 15. Rejeicao de coordenada GPS no cadastro sintetico
    ativo_gps = {**ativos[0], "latitude": "-23.5505", "longitude": "-46.6333"}
    registrar(
        "15_rejeicao_gps_no_cadastro_sintetico",
        len(validar_ativo(ativo_gps)) > 0,
        f"erros={validar_ativo(ativo_gps)}",
    )

    # 16. Ordenacao global deterministica dos 3 ativos principais (SAT -> PMV -> CFTV)
    fila = ordenar_recomendacoes([r_cftv, r_pmv, r_sat])
    registrar(
        "16_ordenacao_global_SAT_PMV_CFTV",
        [r.ativo_id for r in fila] == ["SAT-SIM-01", "PMV-SIM-01", "CFTV-SIM-01"],
        f"fila={[r.ativo_id for r in fila]}",
    )

    # 17. Sem vazamento de futuro: recorte as 10:05 ignora evento registrado as 11:02
    r_sem_futuro = avaliar_ativo(ativos_por_id["PMV-SIM-01"], [ev_pmv, ev_pmv_1100_real], t_eval, 14)
    registrar(
        "17_recorte_10h05_ignora_evento_futuro_11h00",
        r_sem_futuro.evento_ids_base == ("PMV-TEL-1000",) and r_sem_futuro.indice_saude == 76.0,
        f"base={r_sem_futuro.evento_ids_base}, H={r_sem_futuro.indice_saude}",
    )

    # 18. Deteccao de colisao de janela (ativo_id, data_hora) na telemetria
    ev_dup_janela = {**ev_cftv, "evento_id": "CFTV-TEL-1000-DUP"}
    erros_colisao = validar_unicidade_janelas([ev_cftv, ev_dup_janela])
    registrar(
        "18_deteccao_colisao_chave_janela_telemetria",
        len(erros_colisao) == 1,
        f"erros_colisao={erros_colisao}",
    )

    # 19. Inspecao antiga (> 60 min) ou ainda nao registrada nao dispara critica
    ev_insp_antiga = {
        **ev_insp_cftv,
        "evento_id": "CFTV-INSP-0800",
        "data_hora": "2026-11-30T08:00:00-03:00",
        "registrado_em": "2026-11-30T08:03:00-03:00",
    }
    r_insp_antiga = avaliar_ativo(ativos_por_id["CFTV-SIM-01"], [ev_cftv, ev_insp_antiga], t_eval, 15)
    registrar(
        "19_inspecao_fora_da_janela_60m_nao_prevalece",
        r_insp_antiga.condicao == "normal" and r_insp_antiga.indice_saude == 100.0,
        f"cond={r_insp_antiga.condicao}, H={r_insp_antiga.indice_saude}",
    )

    aprovados = sum(1 for _, ok, _ in checks)
    print("=== BATERIA INDEPENDENTE DE VERIFICACAO (DAVI / ANTIGRAVITY) ===")
    for nome, ok, detalhe in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {nome}: {detalhe}")
    print(f"Resumo: {aprovados}/{len(checks)} verificacoes aprovadas.")
    return aprovados, len(checks)


def auditar_diretorio_dados(dados_dir: Path) -> int:
    """Audita arquivos reais dados/ativos_simulados.csv e dados/historico_simulado.csv com csv.reader estrito."""
    ativos_path = dados_dir / "ativos_simulados.csv"
    hist_path = dados_dir / "historico_simulado.csv"
    if not ativos_path.exists() or not hist_path.exists():
        print(f"[INFO] Arquivos reais ainda nao presentes em {dados_dir}; auditoria de arquivos pulada.")
        return 0

    ativos, erros_totais = ler_csv_estrito(ativos_path, CABECALHO_ATIVOS)
    eventos, erros_hist_csv = ler_csv_estrito(hist_path, CABECALHO_HISTORICO)
    erros_totais.extend(erros_hist_csv)

    ativos_por_id: dict[str, dict[str, Any]] = {}
    for idx, a in enumerate(ativos, start=2):
        for e in validar_ativo(a):
            erros_totais.append(f"ativos_simulados.csv linha {idx}: {e}")
        aid = a.get("ativo_id", "")
        if aid in ativos_por_id:
            erros_totais.append(f"ativos_simulados.csv linha {idx}: ativo_id duplicado {aid!r}")
        ativos_por_id[aid] = a

    eventos_vistos: set[str] = set()
    for idx, ev in enumerate(eventos, start=2):
        for e in validar_evento(ev, ativos_por_id):
            erros_totais.append(f"historico_simulado.csv linha {idx}: {e}")
        eid = ev.get("evento_id", "")
        if eid in eventos_vistos:
            erros_totais.append(f"historico_simulado.csv linha {idx}: evento_id duplicado {eid!r}")
        eventos_vistos.add(eid)

    erros_totais.extend(validar_unicidade_janelas(eventos))

    print(f"\n=== AUDITORIA ESTRITA DE ARQUIVOS REAIS EM {dados_dir} ===")
    print(
        f"Ativos: {len(ativos)}x{len(CABECALHO_ATIVOS)} | "
        f"Eventos: {len(eventos)}x{len(CABECALHO_HISTORICO)} | "
        f"Erros: {len(erros_totais)}"
    )
    for erro in erros_totais:
        print(f"  - {erro}")

    if not erros_totais:
        print("\n=== AVALIACAO DOS ARQUIVOS REAIS NOS RECORTES 10:05 E 11:05 (-03:00) ===")
        for recorte in ("2026-11-30T10:05:00-03:00", "2026-11-30T11:05:00-03:00"):
            resultados = [
                avaliar_ativo(a, [e for e in eventos if e["ativo_id"] == a["ativo_id"]], recorte, idx)
                for idx, a in enumerate(ativos, start=1)
            ]
            print(f"Recorte {recorte}:")
            for r in ordenar_recomendacoes(resultados):
                print(
                    f"  - {r.ativo_id}: qual={r.qualidade_dado}, H={r.indice_saude}, "
                    f"cond={r.condicao}, prio={r.prioridade}, base={r.evento_ids_base}"
                )
    return 1 if erros_totais else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificacao independente do contrato de dados do CMA.")
    parser.add_argument(
        "--dados-dir",
        type=Path,
        default=None,
        help="Diretorio contendo ativos_simulados.csv e historico_simulado.csv para auditoria estrita.",
    )
    args = parser.parse_args()

    aprovados, total = executar_bateria_independente()
    rc = 0 if aprovados == total else 1
    if args.dados_dir is not None:
        rc = max(rc, auditar_diretorio_dados(args.dados_dir))
    return rc


if __name__ == "__main__":
    sys.exit(main())
