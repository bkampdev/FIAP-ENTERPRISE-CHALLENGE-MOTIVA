#!/usr/bin/env python3
"""Confere os arquivos da Sprint 1 e as fronteiras documentais do CMA."""

import argparse
import csv
import re
import unicodedata
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote


CADASTRO = (
    "ativo_id tipo rodovia_simulada trecho_simulado km_simulado "
    "criticidade justificativa_criticidade origem"
).split()
HISTORICO = (
    "evento_id ativo_id data_hora registrado_em tipo_evento origem estado_operacional "
    "indisponibilidade_min verificacoes_previstas verificacoes_validas verificacoes_falhas "
    "codigo_evento descricao"
).split()
ESTADOS = {"operante", "degradado", "indisponivel", "desconhecido"}
TIPOS_EVENTO = {"telemetria", "alarme", "inspecao", "manutencao"}
LOCAIS = {
    "CFTV-SIM-01": ("CFTV", "Alfa", "12", "media"),
    "PMV-SIM-01": ("PMV", "Beta", "28", "alta"),
    "SAT-SIM-01": ("SAT", "Gama", "43", "alta"),
}
MEDIDAS = {
    "PMV-TEL-0800": ("PMV", 8, 6, 10, 0, 94),
    "CFTV-TEL-0900": ("CFTV", 9, 12, 10, 3, 76),
    "PMV-TEL-0900": ("PMV", 9, 6, 10, 2, 86),
    "CFTV-TEL-1000": ("CFTV", 10, 0, 10, 0, 100),
    "PMV-TEL-1000": ("PMV", 10, 12, 10, 3, 76),
    "SAT-TEL-1000": ("SAT", 10, 54, 10, 9, 10),
    "PMV-TEL-1100": ("PMV", 11, None, 0, None, None),
}
LINK = re.compile(r"(!?)\[[^\]]*\]\(([^)]+)\)")
HORARIO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)")
URL = "https://github.com/bkampdev/FIAP-ENTERPRISE-CHALLENGE-MOTIVA"
LIMITE_IDADE = timedelta(hours=1)


def exigir(aceito, mensagem):
    if not aceito:
        raise ValueError(mensagem)


def instante(texto):
    exigir(HORARIO.fullmatch(texto), f"Horário sem formato ou offset válido: {texto!r}")
    # O RFC 3339 usa -00:00 para indicar offset local desconhecido.
    exigir(not texto.endswith("-00:00"), f"Horário com offset desconhecido: {texto!r}")
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


def inteiro_opcional(texto):
    if texto == "":
        return None
    exigir(re.fullmatch(r"[0-9]+", texto), f"Esperado inteiro não negativo, obtido {texto!r}")
    return int(texto)


def ler_csv(caminho, colunas, quantidade):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.reader(arquivo, strict=True)
        exigir(next(leitor, None) == colunas, f"{caminho.name}: cabeçalho divergente")
        registros = []
        for linha in leitor:
            exigir(
                len(linha) == len(colunas),
                f"{caminho.name}, linha {leitor.line_num}: esperado {len(colunas)} campos, obtido {len(linha)}",
            )
            registros.append(dict(zip(colunas, linha)))
    exigir(len(registros) == quantidade, f"{caminho.name}: esperado {quantidade} registros")
    return registros


def validar_csvs(raiz):
    ativos = ler_csv(raiz / "dados/ativos_simulados.csv", CADASTRO, 3)
    eventos = ler_csv(raiz / "dados/historico_simulado.csv", HISTORICO, 10)
    ids_ativos = {a["ativo_id"] for a in ativos}
    exigir(ids_ativos == LOCAIS.keys(), "IDs do cadastro divergentes")
    for ativo in ativos:
        aid = ativo["ativo_id"]
        local = tuple(ativo[c] for c in ("tipo", "trecho_simulado", "km_simulado", "criticidade"))
        exigir(local == LOCAIS[aid], f"{aid}: localização ou criticidade divergente")
        exigir(ativo["rodovia_simulada"] == "SIM-01", f"{aid}: rodovia divergente")
        exigir(ativo["origem"] == "simulacao_cma", f"{aid}: origem divergente")
        exigir(ativo["justificativa_criticidade"].strip(), f"{aid}: justificativa ausente")

    chaves_janela = set()
    por_id = {}
    for evento in eventos:
        eid, aid, tipo = (evento[c] for c in ("evento_id", "ativo_id", "tipo_evento"))
        exigir(eid and eid not in por_id, f"ID de evento ausente ou repetido: {eid!r}")
        exigir(aid in ids_ativos, f"{eid}: ativo não cadastrado: {aid}")
        exigir(tipo in TIPOS_EVENTO, f"{eid}: tipo de evento inválido: {tipo}")
        exigir(evento["origem"] == "simulacao_cma", f"{eid}: origem divergente")
        exigir(evento["descricao"].strip(), f"{eid}: descrição ausente")
        try:
            evento["observado"] = instante(evento["data_hora"])
            evento["recebido"] = instante(evento["registrado_em"])
            exigir(evento["recebido"] >= evento["observado"], "recebimento anterior à observação")
            validar_medidas_evento(evento, chaves_janela)
        except ValueError as erro:
            raise ValueError(f"{eid}: {erro}") from erro
        por_id[eid] = evento
    return por_id


def validar_medidas_evento(evento, chaves_janela):
    estado = evento["estado_operacional"]
    tipo = evento["tipo_evento"]
    medidas = [inteiro_opcional(evento[c]) for c in HISTORICO[7:11]]
    exigir(estado == "" or estado in ESTADOS, "estado operacional inválido")
    if tipo != "telemetria":
        exigir(all(valor is None for valor in medidas), "evento pontual com campos de telemetria")
        exigir(evento["codigo_evento"].strip(), "evento pontual sem código")
        if tipo == "inspecao":
            exigir(estado in ESTADOS, "inspeção sem estado operacional")
        else:
            exigir(estado == "", "estado preenchido em alarme ou manutenção")
        return

    chave = (evento["ativo_id"], evento["observado"])
    exigir(chave not in chaves_janela, "fechamento de janela duplicado")
    chaves_janela.add(chave)
    minutos, previstas, validas, falhas = medidas
    exigir(estado in ESTADOS, "telemetria sem estado operacional")
    exigir(previstas == 10, f"janela deve prever 10 verificações, obtido {previstas}")
    exigir(validas is not None and validas <= previstas, "cobertura inválida")
    exigir(minutos is None or minutos <= 60, "indisponibilidade acima de 60 min")
    exigir(falhas is None or 0 < validas and falhas <= validas, "contagem de falhas inválida")
    evento["medidas"] = minutos, validas, falhas


def conhecido(evento, corte):
    return evento["observado"] <= corte and evento["recebido"] <= corte


def atual(evento, corte):
    return conhecido(evento, corte) and corte - evento["observado"] <= LIMITE_IDADE


def indice(evento):
    minutos, validas, falhas = evento["medidas"]
    if validas != 10 or minutos is None or falhas is None:
        return None
    # Com janela de 60 min e V=10, preserva exatamente o índice 60/40.
    return 100 - minutos - 4 * falhas


def condicao(h, falha_confirmada=False):
    if falha_confirmada:
        return "critica"
    if h is None:
        return "indeterminada"
    if h >= 80:
        return "normal"
    if h >= 50:
        return "atencao"
    return "critica"


def inspecao_vigente(inspecao, eventos, corte):
    confirmada = (
        inspecao["tipo_evento"] == "inspecao"
        and inspecao["codigo_evento"] == "FALHA_FUNCIONAL_CONFIRMADA"
        and inspecao["estado_operacional"] == "indisponivel"
    )
    if not confirmada or not atual(inspecao, corte):
        return False
    return not any(
        retorno["ativo_id"] == inspecao["ativo_id"]
        and retorno["tipo_evento"] == "inspecao"
        and retorno["codigo_evento"] == "TESTE_FUNCIONAL_APROVADO"
        and retorno["estado_operacional"] == "operante"
        and retorno["descricao"].strip()
        and retorno["observado"] > inspecao["observado"]
        and conhecido(retorno, corte)
        for retorno in eventos
    )


def conferir_cenarios(eventos):
    base = instante("2026-11-30T00:00:00-03:00")
    corte_1005 = base + timedelta(hours=10, minutes=5)
    corte_1105 = base + timedelta(hours=11, minutes=5)
    telemetrias = {eid: e for eid, e in eventos.items() if e["tipo_evento"] == "telemetria"}
    exigir(telemetrias.keys() == MEDIDAS.keys(), "IDs das janelas de telemetria divergentes")
    indices = {}
    for eid, (tipo, hora, u, v, f, esperado) in MEDIDAS.items():
        evento = telemetrias[eid]
        exigir(
            evento["ativo_id"] == f"{tipo}-SIM-01" and evento["observado"] == base + timedelta(hours=hora),
            f"{eid}: ativo ou fechamento divergente",
        )
        exigir(evento["medidas"] == (u, v, f), f"{eid}: medidas divergentes")
        indices[eid] = indice(evento)
        exigir(indices[eid] == esperado, f"{eid}: índice esperado {esperado}, obtido {indices[eid]}")

    principais = [telemetrias[f"{tipo}-TEL-1000"] for tipo in ("CFTV", "PMV", "SAT")]
    exigir(all(atual(e, corte_1005) for e in principais), "janela principal indisponível no corte de 10:05")
    estados_observados = [e["estado_operacional"] for e in principais]
    exigir(estados_observados == ["operante", "degradado", "indisponivel"], "estados operacionais divergentes")
    exigir(not atual(principais[0], corte_1105) and not atual(principais[2], corte_1105),
           "CFTV ou SAT ainda aparece com janela atual às 11:05")
    lacuna = telemetrias["PMV-TEL-1100"]
    exigir(not conhecido(lacuna, corte_1005) and atual(lacuna, corte_1105),
           "PMV-TEL-1100 fora do recorte em que se tornou conhecido")
    exigir(
        lacuna["codigo_evento"] == "CANAL_SEM_RESPOSTA" and lacuna["estado_operacional"] == "desconhecido",
        "PMV-TEL-1100 deve registrar perda de observabilidade",
    )

    inspecao = eventos.get("SAT-INSP-1000")
    exigir(inspecao is not None, "inspeção independente do SAT ausente")
    exigir(inspecao["ativo_id"] == "SAT-SIM-01" and inspecao["observado"] == principais[2]["observado"],
           "inspeção do SAT ligada ao ativo ou horário incorreto")
    exigir(inspecao_vigente(inspecao, eventos.values(), corte_1005), "inspeção do SAT inelegível às 10:05")
    exigir(not inspecao_vigente(inspecao, eventos.values(), corte_1105), "inspeção do SAT ainda vigente às 11:05")
    alarmes = [e for e in eventos.values() if e["tipo_evento"] == "alarme"]
    exigir([a["evento_id"] for a in alarmes] == ["SAT-ALR-1000"] and alarmes[0]["ativo_id"] == "SAT-SIM-01",
           "alarme do SAT ausente ou vínculo divergente")

    serie = [indices[f"PMV-TEL-{hora:02}00"] for hora in (8, 9, 10)]
    # Nos três instantes equidistantes, a inclinação OLS é determinada pelos extremos.
    inclinacao = Fraction(serie[-1] - serie[0], 2)
    exigir(inclinacao == -9, f"inclinação PMV divergente: {inclinacao} pontos/h")
    estados = [condicao(indice(e)) for e in principais]
    exigir(estados == ["normal", "atencao", "critica"], f"condições divergentes: {estados}")
    return f"CFTV/PMV/SAT H=100/76/10. Série PMV {serie}, {inclinacao} pontos/h. Às 11:05, sem H atual."


def conferir_fronteiras():
    limites = [(80, "normal"), (79.99, "atencao"), (50, "atencao"), (49.99, "critica"), (0, "critica"),
               (None, "indeterminada")]
    exigir(all(condicao(h) == esperado for h, esperado in limites), "corte de H bruto divergente")
    fim = instante("2026-11-30T10:00:00-03:00")
    janela = {"observado": fim, "recebido": fim + timedelta(minutes=2), "medidas": (0, 9, 0)}
    exigir(indice(janela) is None, "cobertura parcial calculou H")
    exigir(not atual(janela, fim - timedelta(seconds=1)), "janela futura aceita")
    exigir(not atual(janela, fim + timedelta(seconds=119)), "janela ainda não recebida aceita")
    exigir(atual(janela, fim + LIMITE_IDADE), "idade de 60 min deveria ser atual")
    exigir(not atual(janela, fim + LIMITE_IDADE + timedelta(seconds=1)), "idade de 60 min e 1 s deveria vencer")

    inspecao = {"ativo_id": "SAT-SIM-01", "observado": fim, "recebido": fim, "tipo_evento": "inspecao",
                "codigo_evento": "FALHA_FUNCIONAL_CONFIRMADA", "estado_operacional": "indisponivel"}
    hora_retorno = fim + timedelta(minutes=4)
    manutencao = {
        "ativo_id": "SAT-SIM-01",
        "observado": hora_retorno,
        "recebido": hora_retorno,
        "tipo_evento": "manutencao",
        "estado_operacional": "",
        "codigo_evento": "CONFERENCIA_POS_RETORNO",
        "descricao": "Troca de componente sem teste funcional posterior",
    }
    retorno = {
        **manutencao,
        "tipo_evento": "inspecao",
        "estado_operacional": "operante",
        "codigo_evento": "TESTE_FUNCIONAL_APROVADO",
        "descricao": "Nova passagem de teste gerou o registro de tráfego esperado no ponto de coleta",
    }
    corte_retorno = fim + timedelta(minutes=5)
    retorno_cftv = {**retorno, "ativo_id": "CFTV-SIM-01"}
    exigir(inspecao_vigente(inspecao, [manutencao], corte_retorno),
           "manutenção sem teste funcional invalidou a inspeção")
    exigir(inspecao_vigente(inspecao, [retorno_cftv], corte_retorno),
           "restabelecimento de outro ativo invalidou a inspeção")
    exigir(inspecao_vigente(inspecao, [retorno], fim), "inspeção perdeu precedência antes do restabelecimento")
    exigir(not inspecao_vigente(inspecao, [retorno], corte_retorno),
           "inspeção manteve precedência depois do restabelecimento conhecido")
    exigir(condicao(None, falha_confirmada=True) == condicao(100, falha_confirmada=True) == "critica",
           "inspeção confirmada deve prevalecer mesmo sem índice ou com H normal")

    # Tuplas representam prioridade, ordem de criticidade, abertura e ID.
    fila = [
        (3, 0, "2026-11-30T09:00:00-03:00", "Z"),
        (2, 1, "2026-11-30T08:00:00-03:00", "D"),
        (2, 0, "2026-11-30T12:50:00Z", "C"),
        (2, 0, "2026-11-30T09:30:00-03:00", "B"),
        (2, 0, "2026-11-30T12:30:00Z", "A"),
    ]
    ordem = sorted((p, c, instante(hora), aid) for p, c, hora, aid in fila)
    exigir([item[3] for item in ordem] == list("ABCDZ"), "desempate por prioridade, criticidade, abertura e ID")
    ancoras_teste = ancoras_markdown("## Referências\n## Fontes consultadas\n## Exemplo\n## Exemplo\n")
    exigir("referencias" not in ancoras_teste and "referências" in ancoras_teste,
           "âncora sem acento #referencias não deve casar com ## Referências")
    exigir("fontes-consultadas" in ancoras_teste, "âncora #fontes-consultadas ausente")
    exigir({"exemplo", "exemplo-1"} <= ancoras_teste and "exemplo-2" not in ancoras_teste,
           "âncoras de títulos duplicados divergentes")
    return "Cortes 80/50, idade, chegada, âncoras e desempate. Manutenção sem teste preserva inspeção; teste positivo encerra."


def slug_titulo(texto):
    limpo = re.sub(r"`([^`]*)`", r"\1", texto.strip())
    limpo = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", limpo)
    saida = []
    for ch in limpo.lower():
        if ch in {" ", "-"}:
            saida.append("-")
        elif ch == "_" or unicodedata.category(ch)[0] in {"L", "N"}:
            saida.append(ch)
    return "".join(saida)


def ancoras_markdown(texto):
    contagem = {}
    ancoras = set()
    em_bloco = False
    for linha in texto.splitlines():
        if linha.strip().startswith(("```", "~~~")):
            em_bloco = not em_bloco
            continue
        if em_bloco:
            continue
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", linha)
        if not match:
            continue
        base = slug_titulo(match.group(1))
        if not base:
            continue
        indice_dup = contagem.get(base, 0)
        ancoras.add(base if indice_dup == 0 else f"{base}-{indice_dup}")
        contagem[base] = indice_dup + 1
    return ancoras


def conferir_documentos(raiz, final):
    raiz = raiz.resolve()
    caminhos = [
        raiz / "README.md",
        raiz / "CONTRIBUTING.md",
        raiz / "dados/README.md",
        *(raiz / "docs").rglob("*.md"),
    ]
    imagens_no_readme = set()
    cache_ancoras = {}
    total = 0
    total_ancoras = 0
    for arquivo in caminhos:
        for imagem, alvo in LINK.findall(arquivo.read_text(encoding="utf-8")):
            alvo_bruto = alvo.strip()
            if not alvo_bruto or alvo_bruto.startswith(("https://", "http://", "mailto:")):
                continue
            caminho_rel, sep, fragmento = alvo_bruto.partition("#")
            destino = arquivo.resolve() if not caminho_rel else (arquivo.parent / caminho_rel).resolve()
            exigir(
                destino == raiz or raiz in destino.parents,
                f"{arquivo.relative_to(raiz)}: link fora do repositório {alvo_bruto}",
            )
            exigir(destino.exists(), f"{arquivo.relative_to(raiz)}: link quebrado {alvo_bruto}")
            total += 1
            if sep and destino.suffix.lower() == ".md":
                ancora = unquote(fragmento).lower()
                if destino not in cache_ancoras:
                    cache_ancoras[destino] = ancoras_markdown(destino.read_text(encoding="utf-8"))
                exigir(
                    ancora in cache_ancoras[destino],
                    f"{arquivo.relative_to(raiz)}: âncora #{fragmento} ausente em {destino.relative_to(raiz)}",
                )
                total_ancoras += 1
            if imagem and arquivo == caminhos[0]:
                imagens_no_readme.add(destino)

    print(f"[OK] {total} links relativos ({total_ancoras} âncoras) em {len(caminhos)} arquivos Markdown.")
    pasta = (raiz / "docs/diagramas").resolve()
    imagens = {p.resolve() for p in pasta.glob("arquitetura*") if p.suffix in {".png", ".svg"} and p.is_file()}
    exigir(imagens, "Imagem da arquitetura ausente em docs/diagramas (issue #9)")
    if imagens & imagens_no_readme:
        print("[OK] Imagem da arquitetura incorporada ao README.")
    else:
        exigir(not final, "Imagem da arquitetura ainda não incorporada ao README (issue #14)")
        print("[PENDENTE] Imagem da arquitetura ainda não incorporada ao README (issue #14).")


def conferir_txt(raiz):
    conteudo = (raiz / "repositorio_github.txt").read_bytes()
    url = URL.encode("utf-8")
    exigir(conteudo in {url, url + b"\n", url + b"\r\n"}, "O TXT deve conter somente a URL exata")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="Raiz dos arquivos a conferir.")
    parser.add_argument("--final", action="store_true", help="Exige imagem incorporada ao README.")
    args = parser.parse_args()
    raiz = args.repo_root.resolve()
    try:
        eventos = validar_csvs(raiz)
        print("[OK] Cadastro 3×8, histórico 10×13, chaves, domínios e horários.")
        print(f"[OK] {conferir_cenarios(eventos)}")
        print(f"[OK] {conferir_fronteiras()}")
        conferir_documentos(raiz, args.final)
        conferir_txt(raiz)
        print("[OK] TXT contém somente a URL do repositório.")
    except (OSError, ValueError, csv.Error) as erro:
        print(f"[FALHA] {erro}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
