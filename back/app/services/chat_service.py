from config import PERGUNTAS, FLUXO
from services.firestore_service import get_medication_suggestions

def get_next_question(pergunta_atual_key, resposta_usuario):
    if not pergunta_atual_key:
        return PERGUNTAS["cumprimento"], "boas_vindas", []

    if pergunta_atual_key == "boas_vindas":
        return PERGUNTAS[FLUXO[0]], FLUXO[0], []

    # fluxo medicamentos
    if pergunta_atual_key == 'medicamentos_recentes_quais':
        sugestoes = get_medication_suggestions(resposta_usuario)
        if sugestoes:
            return PERGUNTAS["selecao_remedio"], "selecao_remedio", sugestoes
        else:
            return PERGUNTAS["tentar_novamente"], pergunta_atual_key, []

    # próximo no fluxo
    try:
        idx = FLUXO.index(pergunta_atual_key)
        if idx < len(FLUXO) - 1:
            proxima = FLUXO[idx + 1]
            return PERGUNTAS[proxima], proxima, []
    except ValueError:
        pass

    return PERGUNTAS["finalizado"], "finalizado", []
