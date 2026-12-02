#!/usr/bin/env python3
"""Verificacao independente e reproduzivel das issues #1, #9 e #15 (frente Guilherme).

Nao altera nenhum arquivo de producao do repositorio.
Usa apenas a biblioteca padrao do Python 3.10+.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


EXPECTED_REPO_URL = "https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA"

EXPECTED_MEMBERS = [
    ("Guilherme Cardoso Bremenkamp", "RM574229", "@bkampdev"),
    ("Davi Coninck Cassaro", "RM572772", "@daviconinck"),
    ("Lorenzo Mendes Rocha", "RM575361", "@Rocha0306"),
    ("Eduardo Backes Klauck", "RM575889", "@BackesEdu"),
    ("Gabriel Gonzales", "RM574746", "@ItsTheContext"),
]

MANDATORY_README_SECTIONS = [
    ("1. Equipe e RMs", r"##\s+.*equipe"),
    ("2. Problema e contexto", r"##\s+.*problema"),
    ("3. Tres frentes e aprofundamentos", r"##\s+.*frente\s+1"),
    ("4. Dados e indicadores", r"##\s+.*dados\s+e\s+indicadores"),
    ("5. Diagrama da arquitetura", r"##\s+.*arquitetura"),
    ("6. Diagnostico, classificacao e priorizacao", r"##\s+.*diagn[oó]stico"),
    ("7. Painel operacional", r"##\s+.*painel"),
    ("8. Analise computacional e IA", r"##\s+.*intelig[eê]ncia\s+artificial"),
    ("9. Plano para a Sprint 02", r"##\s+.*sprint\s+0?2"),
]

PENDING_MARKERS = [
    "Estado: organização inicial",
    "Pesquisa pendente",
    "Proposta pendente",
    "A produzir na issue",
    "A definir em",
    "A detalhar em",
    "A produzir em #15",
]


@dataclass
class CheckResult:
    id: str
    issue: str
    titulo: str
    status: str  # PASS | WARN | FAIL
    detalhes: str


def check_repositorio_txt(root: Path) -> CheckResult:
    path = root / "repositorio_github.txt"
    if not path.exists():
        return CheckResult("TXT-01", "#15", "Arquivo repositorio_github.txt", "FAIL", "Arquivo ausente.")
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln.strip() != ""]
    if has_bom:
        return CheckResult("TXT-01", "#15", "Arquivo repositorio_github.txt", "FAIL", "Contem UTF-8 BOM.")
    if len(lines) != 1:
        return CheckResult(
            "TXT-01",
            "#15",
            "Arquivo repositorio_github.txt",
            "FAIL",
            f"Esperada exatamente 1 linha nao vazia com a URL; encontradas {len(lines)}.",
        )
    url = lines[0]
    if url != EXPECTED_REPO_URL:
        return CheckResult(
            "TXT-01",
            "#15",
            "Arquivo repositorio_github.txt",
            "FAIL",
            f"URL divergente: obtido={url!r}, esperado={EXPECTED_REPO_URL!r}.",
        )
    return CheckResult(
        "TXT-01",
        "#15",
        "Arquivo repositorio_github.txt",
        "PASS",
        f"1 linha UTF-8 sem BOM ({len(raw)} bytes), URL exata: {url}.",
    )


def check_readme_team_and_sections(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    readme_path = root / "README.md"
    if not readme_path.exists():
        return [CheckResult("RDM-01", "#1/#14/#15", "README.md existente", "FAIL", "README.md ausente.")]

    content = readme_path.read_text(encoding="utf-8")

    missing_members = []
    for name, rm, handle in EXPECTED_MEMBERS:
        if name not in content or rm not in content or handle not in content:
            missing_members.append(f"{name}/{rm}/{handle}")
    if missing_members:
        results.append(
            CheckResult(
                "RDM-01",
                "#1/#15",
                "Identidade dos 5 integrantes e RMs no README",
                "FAIL",
                f"Faltam referencias completas: {', '.join(missing_members)}.",
            )
        )
    else:
        results.append(
            CheckResult(
                "RDM-01",
                "#1/#15",
                "Identidade dos 5 integrantes e RMs no README",
                "PASS",
                "Todos os 5 nomes, RMs e handles GitHub conferidos no README.md.",
            )
        )

    missing_sections = []
    for label, pattern in MANDATORY_README_SECTIONS:
        if not re.search(pattern, content, flags=re.IGNORECASE):
            missing_sections.append(label)
    if missing_sections:
        results.append(
            CheckResult(
                "RDM-02",
                "#1/#14/#15",
                "Cobertura estrutural dos 9 itens obrigatorios do README",
                "FAIL",
                f"Secoes ausentes: {', '.join(missing_sections)}.",
            )
        )
    else:
        results.append(
            CheckResult(
                "RDM-02",
                "#1/#14/#15",
                "Cobertura estrutural dos 9 itens obrigatorios do README",
                "PASS",
                "Todos os 9 titulos/itens obrigatorios do enunciado estao presentes no README.md.",
            )
        )

    found_pending = [m for m in PENDING_MARKERS if m in content]
    if found_pending:
        results.append(
            CheckResult(
                "RDM-03",
                "#14/#15",
                "Consolidacao substantiva do README (sem marcadores pendentes)",
                "WARN",
                f"README ainda contem {len(found_pending)} marcadores de rascunho/pendente (esperado antes da consolidacao #14): {', '.join(found_pending[:4])}...",
            )
        )
    else:
        results.append(
            CheckResult(
                "RDM-03",
                "#14/#15",
                "Consolidacao substantiva do README (sem marcadores pendentes)",
                "PASS",
                "Nenhum marcador de secao pendente encontrado no README.md.",
            )
        )
    return results


def _png_dimensions(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_architecture_artifacts(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    diag_dir = root / "docs" / "diagramas"
    readme_content = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").exists() else ""

    sources = sorted(list(diag_dir.glob("*.mmd")) + list(diag_dir.glob("*.drawio"))) if diag_dir.exists() else []
    svgs = sorted(diag_dir.glob("*.svg")) if diag_dir.exists() else []
    pngs = sorted(diag_dir.glob("*.png")) if diag_dir.exists() else []

    if not sources:
        results.append(
            CheckResult(
                "ARQ-01",
                "#9",
                "Fonte editavel do diagrama de arquitetura (.mmd ou .drawio)",
                "WARN",
                "Nenhuma fonte editavel encontrada em docs/diagramas/ (aguardando PR de producao da issue #9).",
            )
        )
    else:
        results.append(
            CheckResult(
                "ARQ-01",
                "#9",
                "Fonte editavel do diagrama de arquitetura (.mmd ou .drawio)",
                "PASS",
                f"Fontes encontradas: {', '.join(p.name for p in sources)}.",
            )
        )

    image_notes = []
    valid_images = 0
    for svg in svgs:
        try:
            tree = ET.parse(svg)
            tag = tree.getroot().tag
            if "svg" in tag.lower():
                valid_images += 1
                image_notes.append(f"{svg.name} (SVG XML valido)")
            else:
                image_notes.append(f"{svg.name} (raiz inesperada: {tag})")
        except ET.ParseError as exc:
            image_notes.append(f"{svg.name} (SVG invalido: {exc})")

    for png in pngs:
        dims = _png_dimensions(png)
        if dims is None:
            image_notes.append(f"{png.name} (cabecalho PNG invalido)")
        else:
            w, h = dims
            legivel = "legivel" if w >= 1000 else "largura baixa (<1000px)"
            valid_images += 1
            image_notes.append(f"{png.name} ({w}x{h}px, {legivel})")

    if valid_images == 0:
        results.append(
            CheckResult(
                "ARQ-02",
                "#9",
                "Imagem exportada legivel em docs/diagramas/ (.svg/.png)",
                "WARN",
                "Nenhuma imagem .svg/.png exportada ainda em docs/diagramas/ (aguardando PR de producao da issue #9).",
            )
        )
    else:
        results.append(
            CheckResult(
                "ARQ-02",
                "#9",
                "Imagem exportada legivel em docs/diagramas/ (.svg/.png)",
                "PASS",
                "; ".join(image_notes),
            )
        )

    img_refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme_content)
    resolved_imgs = [ref for ref in img_refs if (root / ref).exists()]
    if not img_refs:
        results.append(
            CheckResult(
                "ARQ-03",
                "#9/#14",
                "Referencia de imagem da arquitetura incorporada no README.md",
                "WARN",
                "README.md ainda nao incorpora imagem via sintaxe Markdown ![...](...) (aguardando #9/#14).",
            )
        )
    elif len(resolved_imgs) != len(img_refs):
        broken = [r for r in img_refs if r not in resolved_imgs]
        results.append(
            CheckResult(
                "ARQ-03",
                "#9/#14",
                "Referencia de imagem da arquitetura incorporada no README.md",
                "FAIL",
                f"Imagens referenciadas no README nao existem no disco: {', '.join(broken)}.",
            )
        )
    else:
        results.append(
            CheckResult(
                "ARQ-03",
                "#9/#14",
                "Referencia de imagem da arquitetura incorporada no README.md",
                "PASS",
                f"Imagens incorporadas e existentes: {', '.join(resolved_imgs)}.",
            )
        )

    return results


def check_portal_safeguards(root: Path) -> CheckResult:
    checklist = root / "docs" / "checklist_entrega.md"
    if not checklist.exists():
        return CheckResult("PRT-01", "#15", "Salvaguardas de portal e Pitch no checklist", "FAIL", "docs/checklist_entrega.md ausente.")
    text = checklist.read_text(encoding="utf-8")
    premature = []
    for line in text.splitlines():
        low = line.lower()
        if "[x]" in low and ("txt enviado" in low or "pitch presencial" in low or "grupo 16" in low):
            premature.append(line.strip())
    if premature:
        return CheckResult(
            "PRT-01",
            "#15",
            "Salvaguardas de portal e Pitch no checklist",
            "FAIL",
            f"Itens de portal/Pitch marcados como concluidos sem recibo verificavel: {premature}",
        )
    return CheckResult(
        "PRT-01",
        "#15",
        "Salvaguardas de portal e Pitch no checklist",
        "PASS",
        "Envio de TXT no FIAP ON, composicao do Grupo 16 e Pitch presencial permanecem honestamente abertos.",
    )


def check_internal_links(root: Path) -> CheckResult:
    files_to_scan = [
        root / "README.md",
        root / "docs" / "escopo.md",
        root / "docs" / "plano-trabalho.md",
        root / "docs" / "plano-sprint-2.md",
        root / "docs" / "checklist_entrega.md",
        root / "docs" / "requisitos.md",
    ]
    broken: list[str] = []
    checked = 0
    for md in files_to_scan:
        if not md.exists():
            continue
        text = md.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            checked += 1
            resolved = (md.parent / clean).resolve()
            if not resolved.exists():
                broken.append(f"{md.relative_to(root)} -> {target}")
    if broken:
        return CheckResult("LNK-01", "#1/#9/#15", "Integridade de links relativos internos", "FAIL", f"Links quebrados: {broken}")
    return CheckResult(
        "LNK-01",
        "#1/#9/#15",
        "Integridade de links relativos internos",
        "PASS",
        f"{checked} links relativos verificados nos documentos centrais; 0 quebrados.",
    )


# ---------------------------------------------------------------------------
# Simulacao independente de cenarios de fronteira do fluxo arquitetural (#9)
# ---------------------------------------------------------------------------

def avaliar_fluxo_arquitetural(
    ativo: dict[str, Any],
    eventos: list[dict[str, Any]],
    *,
    agora_utc: datetime,
    limite_atraso_min: int = 60,
    versao_regras: str = "verif-indep-0.3",
) -> dict[str, Any]:
    """Modelo independente de verificacao do contrato de camadas da arquitetura (#9).

    Alinhado ao contrato negociado via ORCA com Davi (msg_ec70870cb445), Lorenzo
    (msg_7f99c506d144) e matriz final de #5/#11 (PR #22, msg_e87fdc2422a1):
    janela de 60 min, atraso > 60 min, pesos 60/40 (indisponibilidade/falhas),
    cortes sem arredondar (normal >= 80, atencao [50, 80), critica < 50),
    ausencia de dados em criticidade alta -> P3 inspecionar + alerta central,
    e prevalencia de falha funcional confirmada por inspecao.
    """
    # 1. Deduplicacao por evento_id
    vistos: set[str] = set()
    unicos: list[dict[str, Any]] = []
    duplicados = 0
    for ev in eventos:
        eid = ev.get("evento_id")
        if eid in vistos:
            duplicados += 1
            continue
        vistos.add(eid)
        unicos.append(ev)

    # 2. Validacao estrutural e temporal
    validos: list[dict[str, Any]] = []
    rejeitados: list[str] = []
    for ev in unicos:
        indisp = ev.get("indisponibilidade_min")
        prev = ev.get("verificacoes_previstas")
        val = ev.get("verificacoes_validas")
        fal = ev.get("verificacoes_falhas")
        if indisp is not None and not (0 <= indisp <= 60):
            rejeitados.append(f"{ev.get('evento_id')}:indisponibilidade_fora_faixa")
            continue
        if None not in (prev, val, fal) and not (0 <= fal <= val <= prev):
            rejeitados.append(f"{ev.get('evento_id')}:inconsistencia_verificacoes")
            continue
        validos.append(ev)

    # 3. Selecao da janela mais recente e gate de qualidade de dado
    telemetria = [e for e in validos if e.get("tipo_evento") == "telemetria"]
    telemetria.sort(key=lambda e: e["data_hora"])
    evento_ids = [e["evento_id"] for e in validos]

    # Evidencia funcional direta (inspecao/teste confirmando perda da funcao)
    falha_funcional_confirmada = any(
        e.get("tipo_evento") == "inspecao_funcional" and e.get("perda_funcao_confirmada") is True
        for e in validos
    )

    if not telemetria:
        qualidade = "sem_dados"
        janela_ref = None
        ultima_valida = None
    else:
        ultima = telemetria[-1]
        janela_ref = ultima["data_hora"]
        dt_ev = datetime.fromisoformat(ultima["data_hora"]).astimezone(timezone.utc)
        idade_min = (agora_utc - dt_ev).total_seconds() / 60.0
        campos_essenciais = (
            ultima.get("indisponibilidade_min"),
            ultima.get("verificacoes_previstas"),
            ultima.get("verificacoes_validas"),
            ultima.get("verificacoes_falhas"),
        )
        if any(v is None for v in campos_essenciais) or ultima.get("verificacoes_validas", 0) == 0:
            qualidade = "incompleta"
        elif idade_min > limite_atraso_min:
            qualidade = "desatualizada"
        else:
            qualidade = "valida"
        ultima_valida = ultima

    criticidade = ativo["criticidade"]

    # 4. Prevalencia de falha funcional confirmada mesmo sem telemetria (msg_7f99c506d144)
    if falha_funcional_confirmada and qualidade != "valida":
        acao = "priorizar_atendimento" if criticidade in ("alta", "media") else "programar_manutencao"
        return {
            "ativo_id": ativo["ativo_id"],
            "janela_referencia": janela_ref,
            "evento_ids": evento_ids,
            "duplicados_ignorados": duplicados,
            "rejeitados": rejeitados,
            "versao_regras": versao_regras,
            "qualidade_dado": qualidade,
            "indice_saude": None,
            "condicao": "critica",
            "criticidade": criticidade,
            "acao_recomendada": acao,
            "motivo": f"Inspecao funcional confirmou perda da funcao (prevalece sobre qualidade={qualidade}; indice permanece nulo).",
            "confirmacao_humana": "pendente",
        }

    # 5. Bifurcacao arquitetural explicita (qualidade != valida NUNCA vira saudavel)
    # Conforme matriz final (PR #22 / msg_e87fdc2422a1): ausencia em criticidade alta -> P3 inspecionar + aviso central
    if qualidade != "valida":
        aviso_central = criticidade == "alta"
        return {
            "ativo_id": ativo["ativo_id"],
            "janela_referencia": janela_ref,
            "evento_ids": evento_ids,
            "duplicados_ignorados": duplicados,
            "rejeitados": rejeitados,
            "versao_regras": versao_regras,
            "qualidade_dado": qualidade,
            "indice_saude": None,
            "condicao": "indeterminada",
            "criticidade": criticidade,
            "prioridade": "P3" if criticidade == "alta" else "P4",
            "acao_recomendada": "inspecionar",
            "aviso_central": aviso_central,
            "motivo": f"Gate de qualidade bloqueou calculo de indice ({qualidade}); ausencia/atraso nao equivale a ativo saudavel.",
            "confirmacao_humana": "pendente",
        }

    # 6. Indice de saude alinhado a PR #22 (pesos 60% indisponibilidade / 40% falhas)
    # Cortes avaliados sobre valor NAO arredondado: normal >= 80, atencao [50, 80), critica < 50
    assert ultima_valida is not None
    pen_indisp = 100.0 * (ultima_valida["indisponibilidade_min"] / 60.0)
    pen_falhas = 100.0 * (ultima_valida["verificacoes_falhas"] / ultima_valida["verificacoes_validas"])
    indice_exato = max(0.0, min(100.0, 100.0 - 0.60 * pen_indisp - 0.40 * pen_falhas))

    # 7. Diagnostico separado da priorizacao
    if indice_exato >= 80.0 and ultima_valida.get("estado_operacional") == "operante":
        condicao = "normal"
    elif indice_exato >= 50.0:
        condicao = "atencao"
    else:
        condicao = "critica"

    indice = round(indice_exato, 2)

    # 8. Priorizacao combinando condicao + criticidade (sem contar alarmes cegamente)
    if condicao == "critica":
        acao = "priorizar_atendimento" if criticidade in ("alta", "media") else "programar_manutencao"
        rank_prioridade = 1 if criticidade == "alta" else 2
    elif condicao == "atencao":
        acao = "programar_manutencao" if criticidade == "alta" else "inspecionar"
        rank_prioridade = 3 if criticidade == "alta" else 4
    else:
        acao = "monitorar"
        rank_prioridade = 5 if criticidade == "alta" else 6

    return {
        "ativo_id": ativo["ativo_id"],
        "janela_referencia": janela_ref,
        "evento_ids": evento_ids,
        "duplicados_ignorados": duplicados,
        "rejeitados": rejeitados,
        "versao_regras": versao_regras,
        "qualidade_dado": qualidade,
        "indice_saude": indice,
        "condicao": condicao,
        "criticidade": criticidade,
        "rank_prioridade": rank_prioridade,
        "acao_recomendada": acao,
        "motivo": f"indice_exato={indice_exato:.4f}, condicao={condicao}, criticidade={criticidade}, estado={ultima_valida.get('estado_operacional')}",
        "confirmacao_humana": "pendente",
    }


def run_boundary_suite() -> list[CheckResult]:
    agora = datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc)
    results: list[CheckResult] = []

    cftv = {"ativo_id": "CFTV-SIM-01", "tipo": "CFTV", "criticidade": "media"}
    pmv = {"ativo_id": "PMV-SIM-01", "tipo": "PMV", "criticidade": "alta"}
    sat = {"ativo_id": "SAT-SIM-01", "tipo": "SAT", "criticidade": "alta"}

    # C1: CFTV normal (0/0/10/10)
    r1 = avaliar_fluxo_arquitetural(
        cftv,
        [{
            "evento_id": "EV-001", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "operante",
            "indisponibilidade_min": 0, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 0,
        }],
        agora_utc=agora,
    )
    ok1 = r1["indice_saude"] == 100.0 and r1["condicao"] == "normal" and r1["acao_recomendada"] == "monitorar"
    results.append(CheckResult("SIM-01", "#9", "Cenario nominal CFTV-SIM-01 (0/0/10/10)", "PASS" if ok1 else "FAIL", json.dumps(r1, ensure_ascii=False)))

    # C2: PMV atencao (12/3/10/10) -> pen_indisp=20 (x0.6=12), pen_falhas=30 (x0.4=12) -> indice=76.0 (PR #22)
    r2 = avaliar_fluxo_arquitetural(
        pmv,
        [{
            "evento_id": "EV-002", "ativo_id": "PMV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "degradado",
            "indisponibilidade_min": 12, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 3,
        }],
        agora_utc=agora,
    )
    ok2 = r2["indice_saude"] == 76.0 and r2["condicao"] == "atencao" and r2["acao_recomendada"] == "programar_manutencao"
    results.append(CheckResult("SIM-02", "#9", "Cenario atencao PMV-SIM-01 (12/3/10/10, H=76.0 com pesos 60/40)", "PASS" if ok2 else "FAIL", json.dumps(r2, ensure_ascii=False)))

    # C3: SAT critico com apenas 1 alarme (54/9/10/10) -> pen_indisp=90, pen_falhas=90 -> indice=10.0
    r3 = avaliar_fluxo_arquitetural(
        sat,
        [
            {
                "evento_id": "EV-003", "ativo_id": "SAT-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
                "tipo_evento": "telemetria", "estado_operacional": "indisponivel",
                "indisponibilidade_min": 54, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 9,
            },
            {
                "evento_id": "EV-003A", "ativo_id": "SAT-SIM-01", "data_hora": "2026-12-01T14:05:00Z",
                "tipo_evento": "alarme", "estado_operacional": "indisponivel",
                "indisponibilidade_min": None, "verificacoes_previstas": None, "verificacoes_validas": None, "verificacoes_falhas": None,
            },
        ],
        agora_utc=agora,
    )
    ok3 = r3["indice_saude"] == 10.0 and r3["condicao"] == "critica" and r3["acao_recomendada"] == "priorizar_atendimento"
    results.append(CheckResult("SIM-03", "#9", "Cenario critico SAT-SIM-01 com 1 unico alarme (54/9/10/10)", "PASS" if ok3 else "FAIL", json.dumps(r3, ensure_ascii=False)))

    # C4: Fronteira sem_dados (0 alarmes, nenhuma telemetria) -> P3 inspecionar + aviso central (PR #22)
    r4 = avaliar_fluxo_arquitetural(pmv, [], agora_utc=agora)
    ok4 = (
        r4["qualidade_dado"] == "sem_dados"
        and r4["indice_saude"] is None
        and r4["condicao"] == "indeterminada"
        and r4["prioridade"] == "P3"
        and r4["acao_recomendada"] == "inspecionar"
        and r4["aviso_central"] is True
    )
    results.append(CheckResult("SIM-04", "#9", "Fronteira sem_dados PMV alta gera P3 inspecionar + aviso central (nunca saudavel)", "PASS" if ok4 else "FAIL", json.dumps(r4, ensure_ascii=False)))

    # C5: Fronteira janela incompleta (verificacoes_validas = None)
    r5 = avaliar_fluxo_arquitetural(
        pmv,
        [{
            "evento_id": "EV-005", "ativo_id": "PMV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "desconhecido",
            "indisponibilidade_min": None, "verificacoes_previstas": 10, "verificacoes_validas": None, "verificacoes_falhas": None,
        }],
        agora_utc=agora,
    )
    ok5 = r5["qualidade_dado"] == "incompleta" and r5["indice_saude"] is None and r5["acao_recomendada"] == "inspecionar"
    results.append(CheckResult("SIM-05", "#9", "Fronteira janela lacunar (incompleta) aciona inspecao sem indice ficticio", "PASS" if ok5 else "FAIL", json.dumps(r5, ensure_ascii=False)))

    # C6: Fronteira dado desatualizado (>60 min, regra confirmada em msg_7f99c506d144)
    r6 = avaliar_fluxo_arquitetural(
        cftv,
        [{
            "evento_id": "EV-006", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T13:59:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "operante",
            "indisponibilidade_min": 0, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 0,
        }],
        agora_utc=agora,
    )
    ok6 = r6["qualidade_dado"] == "desatualizada" and r6["indice_saude"] is None and r6["condicao"] == "indeterminada"
    results.append(CheckResult("SIM-06", "#9", "Fronteira dado desatualizado (>60 min, idade=61 min) bloqueia indice", "PASS" if ok6 else "FAIL", json.dumps(r6, ensure_ascii=False)))

    # C7: Desempate por criticidade (mesmo indice 76.0 / condicao atencao, criticidade alta vs media)
    r7_media = avaliar_fluxo_arquitetural(
        cftv,
        [{
            "evento_id": "EV-007", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "degradado",
            "indisponibilidade_min": 12, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 3,
        }],
        agora_utc=agora,
    )
    ok7 = (
        r2["indice_saude"] == r7_media["indice_saude"] == 76.0
        and r2["condicao"] == r7_media["condicao"] == "atencao"
        and r2["rank_prioridade"] < r7_media["rank_prioridade"]
    )
    results.append(
        CheckResult(
            "SIM-07",
            "#9",
            "Separacao condicao vs criticidade no desempate de prioridade",
            "PASS" if ok7 else "FAIL",
            f"PMV(alta): rank={r2.get('rank_prioridade')}, acao={r2['acao_recomendada']} | CFTV(media): rank={r7_media.get('rank_prioridade')}, acao={r7_media['acao_recomendada']}",
        )
    )

    # C8: Deduplicacao de evento_id + rejeicao de registro inconsistente (falhas > validas)
    r8 = avaliar_fluxo_arquitetural(
        cftv,
        [
            {
                "evento_id": "EV-DUP", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
                "tipo_evento": "telemetria", "estado_operacional": "operante",
                "indisponibilidade_min": 0, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 0,
            },
            {
                "evento_id": "EV-DUP", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
                "tipo_evento": "telemetria", "estado_operacional": "operante",
                "indisponibilidade_min": 0, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 0,
            },
            {
                "evento_id": "EV-BAD", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:30:00Z",
                "tipo_evento": "telemetria", "estado_operacional": "operante",
                "indisponibilidade_min": 5, "verificacoes_previstas": 10, "verificacoes_validas": 8, "verificacoes_falhas": 9,
            },
        ],
        agora_utc=agora,
    )
    ok8 = r8["duplicados_ignorados"] == 1 and "EV-BAD:inconsistencia_verificacoes" in r8["rejeitados"] and r8["confirmacao_humana"] == "pendente"
    results.append(CheckResult("SIM-08", "#9", "Deduplicacao de evento_id, rejeicao de dominio invalido e confirmacao humana pendente", "PASS" if ok8 else "FAIL", json.dumps(r8, ensure_ascii=False)))

    # C9: Prevalencia de falha funcional confirmada por inspecao mesmo sem telemetria (msg_7f99c506d144)
    r9 = avaliar_fluxo_arquitetural(
        pmv,
        [{
            "evento_id": "EV-INSP-01", "ativo_id": "PMV-SIM-01", "data_hora": "2026-12-01T14:50:00Z",
            "tipo_evento": "inspecao_funcional", "perda_funcao_confirmada": True,
        }],
        agora_utc=agora,
    )
    ok9 = r9["qualidade_dado"] == "sem_dados" and r9["indice_saude"] is None and r9["condicao"] == "critica" and r9["acao_recomendada"] == "priorizar_atendimento"
    results.append(CheckResult("SIM-09", "#9/#7", "Inspecao funcional confirmando perda prevalece com critica e indice nulo", "PASS" if ok9 else "FAIL", json.dumps(r9, ensure_ascii=False)))

    # C10: Fronteira sem arredondamento (60/40: indisp=16.01 min -> 0.6*26.6833=16.01, falhas=1/10 -> 0.4*10=4.0 -> indice_exato=79.99 < 80 -> atencao)
    r10 = avaliar_fluxo_arquitetural(
        cftv,
        [{
            "evento_id": "EV-LIM-80", "ativo_id": "CFTV-SIM-01", "data_hora": "2026-12-01T14:00:00Z",
            "tipo_evento": "telemetria", "estado_operacional": "operante",
            "indisponibilidade_min": 16.01, "verificacoes_previstas": 10, "verificacoes_validas": 10, "verificacoes_falhas": 1,
        }],
        agora_utc=agora,
    )
    ok10 = r10["condicao"] == "atencao" and r10["indice_saude"] == 79.99
    results.append(CheckResult("SIM-10", "#9/#7", "Fronteira de corte nao arredondada (<80 permanece atencao)", "PASS" if ok10 else "FAIL", json.dumps(r10, ensure_ascii=False)))

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificacao independente das issues #1, #9 e #15 (frente Guilherme).")
    parser.add_argument("--repo", default=".", help="Caminho raiz do repositorio (padrao: diretorio atual).")
    parser.add_argument("--json", action="store_true", help="Emite saida em JSON estruturado.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    checks: list[CheckResult] = []
    checks.append(check_repositorio_txt(root))
    checks.extend(check_readme_team_and_sections(root))
    checks.extend(check_architecture_artifacts(root))
    checks.append(check_portal_safeguards(root))
    checks.append(check_internal_links(root))
    checks.extend(run_boundary_suite())

    summary = {
        "repo": str(root),
        "total": len(checks),
        "pass": sum(1 for c in checks if c.status == "PASS"),
        "warn": sum(1 for c in checks if c.status == "WARN"),
        "fail": sum(1 for c in checks if c.status == "FAIL"),
        "checks": [asdict(c) for c in checks],
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"=== Verificacao Independente — Issues #1, #9, #15 ({root.name}) ===")
        for c in checks:
            print(f"[{c.status:4s}] {c.id} ({c.issue}) {c.titulo}: {c.detalhes}")
        print(f"\nResumo: {summary['pass']} PASS | {summary['warn']} WARN | {summary['fail']} FAIL (total {summary['total']})")

    return 1 if summary["fail"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
