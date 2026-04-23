def limitar(valor, minimo=0.0, maximo=1.0):
    return max(minimo, min(maximo, valor))


def estimar_parcela(valor_credito, prazo, taxa_admin_mensal):
    taxa_total = 1 + (taxa_admin_mensal * prazo)
    return (valor_credito * taxa_total) / prazo


def nota_renda(renda_mensal):
    return limitar(renda_mensal / 15000.0)


def nota_comprometimento(comprometimento):
    return limitar(1 - comprometimento)


def classificar_comprometimento(comprometimento):
    if comprometimento <= 0.30:
        return "Apto"
    if comprometimento <= 0.40:
        return "Em análise"
    return "Não recomendado"


def calcular_modelo(
    tipo_cliente,
    renda_mensal,
    valor_credito,
    prazo,
    taxa_admin_mensal,
    documentos_entregues,
    documentos_totais,
):
    parcela_mensal = estimar_parcela(valor_credito, prazo, taxa_admin_mensal)
    capacidade_pagamento = renda_mensal * 0.30
    comprometimento = parcela_mensal / renda_mensal if renda_mensal else 0.0
    status_comprometimento = classificar_comprometimento(comprometimento)
    score_documental = (documentos_entregues / documentos_totais) if documentos_totais else 0.0
    n_renda = nota_renda(renda_mensal)
    n_comp = nota_comprometimento(comprometimento)

    peso_renda = 0.40
    peso_comp = 0.35
    peso_doc = 0.25

    score_financeiro = (
        (peso_renda * n_renda)
        + (peso_comp * n_comp)
        + (peso_doc * score_documental)
    )

    if score_financeiro >= 0.75 and status_comprometimento == "Apto":
        recomendacao = "Proposta muito favorável"
    elif score_financeiro >= 0.55 and status_comprometimento != "Não recomendado":
        recomendacao = "Proposta viável com análise"
    else:
        recomendacao = "Proposta com alto risco"

    passos = [
        {
            "titulo": "Capacidade de pagamento",
            "formula": "capacidade_pagamento = renda_mensal × 0,30",
            "substituicao": f"capacidade_pagamento = {renda_mensal:.2f} × 0,30",
            "resultado": f"capacidade_pagamento = {capacidade_pagamento:.2f}",
            "interpretacao": "Valor máximo sugerido para a parcela mensal dentro de 30% da renda.",
        },
        {
            "titulo": "Parcela estimada",
            "formula": "parcela = (valor_credito × (1 + taxa_admin_mensal × prazo)) ÷ prazo",
            "substituicao": (
                f"parcela = ({valor_credito:.2f} × "
                f"(1 + {taxa_admin_mensal:.4f} × {prazo})) ÷ {prazo}"
            ),
            "resultado": f"parcela = {parcela_mensal:.2f}",
            "interpretacao": "Estimativa simplificada da parcela mensal considerando taxa administrativa.",
        },
        {
            "titulo": "Comprometimento de renda",
            "formula": "comprometimento = parcela_mensal ÷ renda_mensal",
            "substituicao": f"comprometimento = {parcela_mensal:.2f} ÷ {renda_mensal:.2f}",
            "resultado": f"comprometimento = {comprometimento:.4f} = {comprometimento*100:.2f}%",
            "interpretacao": f"Classificação automática: {status_comprometimento}.",
        },
        {
            "titulo": "Score documental",
            "formula": "score_documental = documentos_entregues ÷ documentos_totais",
            "substituicao": f"score_documental = {documentos_entregues} ÷ {documentos_totais}",
            "resultado": f"score_documental = {score_documental:.4f} = {score_documental*100:.2f}%",
            "interpretacao": "Mede o nível de completude da documentação enviada.",
        },
        {
            "titulo": "Nota da renda",
            "formula": "nota_renda = min(renda_mensal ÷ 15000, 1)",
            "substituicao": f"nota_renda = min({renda_mensal:.2f} ÷ 15000, 1)",
            "resultado": f"nota_renda = {n_renda:.4f}",
            "interpretacao": "Normalização da renda em uma escala de 0 a 1.",
        },
        {
            "titulo": "Nota do comprometimento",
            "formula": "nota_comprometimento = 1 - comprometimento",
            "substituicao": f"nota_comprometimento = 1 - {comprometimento:.4f}",
            "resultado": f"nota_comprometimento = {n_comp:.4f}",
            "interpretacao": "Quanto menor o comprometimento, maior a nota.",
        },
        {
            "titulo": "Score financeiro ponderado",
            "formula": (
                "score_financeiro = (0,40 × nota_renda) + "
                "(0,35 × nota_comprometimento) + (0,25 × score_documental)"
            ),
            "substituicao": (
                f"score_financeiro = (0,40 × {n_renda:.4f}) + "
                f"(0,35 × {n_comp:.4f}) + (0,25 × {score_documental:.4f})"
            ),
            "resultado": f"score_financeiro = {score_financeiro:.4f} = {score_financeiro*100:.2f}%",
            "interpretacao": f"Recomendação final: {recomendacao}.",
        },
    ]

    cenarios = []
    for p in [24, 36, 48, 60]:
        parcela_cenario = estimar_parcela(valor_credito, p, taxa_admin_mensal)
        comprometimento_cenario = parcela_cenario / renda_mensal if renda_mensal else 0.0
        n_comp_cenario = nota_comprometimento(comprometimento_cenario)
        score_cenario = (
            (peso_renda * n_renda)
            + (peso_comp * n_comp_cenario)
            + (peso_doc * score_documental)
        )
        cenarios.append(
            {
                "prazo": p,
                "parcela": round(parcela_cenario, 2),
                "comprometimento": round(comprometimento_cenario * 100, 2),
                "score": round(score_cenario * 100, 2),
                "status": classificar_comprometimento(comprometimento_cenario),
            }
        )

    melhor_cenario = max(cenarios, key=lambda x: x["score"])

    return {
        "entrada": {
            "tipo_cliente": tipo_cliente,
            "renda_mensal": renda_mensal,
            "valor_credito": valor_credito,
            "prazo": prazo,
            "taxa_admin_mensal": taxa_admin_mensal,
            "documentos_entregues": documentos_entregues,
            "documentos_totais": documentos_totais,
        },
        "parcela_mensal": parcela_mensal,
        "capacidade_pagamento": capacidade_pagamento,
        "comprometimento": comprometimento,
        "status_comprometimento": status_comprometimento,
        "score_documental": score_documental,
        "nota_renda": n_renda,
        "nota_comprometimento": n_comp,
        "score_financeiro": score_financeiro,
        "recomendacao": recomendacao,
        "passos": passos,
        "cenarios": cenarios,
        "melhor_cenario": melhor_cenario,
    }
