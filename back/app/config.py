import firebase_admin
from firebase_admin import credentials, firestore

# Inicializa o Firebase
cred = credentials.Certificate('serviceAccountKey.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

USERS = {
    'paciente@naya.com': {'password': 'paciente123', 'role': 'paciente', 'redirect_url': '/paciente'},
    'hospital@naya.com': {'password': 'hospital123', 'role': 'hospital', 'redirect_url': '/hospital'},
    'medico@naya.com': {'password': 'medico123', 'role': 'medico', 'redirect_url': '/medico'}
}

PERGUNTAS = {
    "cumprimento": "Olá! Eu sou o assistente virtual do Naya! Seja bem-vindo! Vamos começar com a triagem. Vou te fazer algumas perguntas, responda com o máximo de sinceridade que conseguir.",
    "nome": "Qual o seu nome completo?",
    "idade": "Quantos anos você tem?",
    "queixa_principal": "Qual a sua principal queixa ou problema de pele hoje?",
    "localizacao_lesoes": "Onde as lesões ou alterações na pele estão localizadas?",
    "inicio_sintomas": "Quando os sintomas começaram e como eles evoluíram?",
    "caracteristicas_lesoes": "Poderia descrever as lesões? (Ex: cor, forma, tamanho, se coça ou dói)",
    "fatores_desencadeantes": "Você notou algo que parece piorar ou melhorar o problema? (Ex: produtos, sol, estresse)",
    "exposicao_solar": "Com que frequência você se expõe ao sol e usa protetor solar?",
    "historico_familiar": "Há algum histórico de doenças de pele na sua família? (Sim/Não)",
    "historico_familiar_quais": "Quais doenças de pele ou problemas os familiares tiveram?",
    "doencas_pre_existentes": "Você tem alguma doença crônica ou preexistente? (Ex: diabetes, hipertensão) (Sim/Não)",
    "doencas_pre_existentes_quais": "Quais doenças você tem?",
    "alergias": "Você tem alguma alergia conhecida (a medicamentos, alimentos, etc.)? (Sim/Não)",
    "alergias_quais": "Quais são suas alergias?",
    "medicamentos_continuos": "Você toma algum medicamento de uso contínuo? (Sim/Não)",
    "medicamentos_continuos_quais": "Poderia listar os medicamentos de uso contínuo que você toma?",
    "medicamentos_recentes": "Tomou algum medicamento hoje ou nos últimos dias para o seu problema? (Sim/Não)",
    "medicamentos_recentes_quais": "Poderia listar quais medicamentos tomou recentemente? Caso não se lembre, pode descrevê-lo.",
    "selecao_remedio": "O remédio que você ingeriu é algum desses?",
    "tentar_novamente": "Não encontrei sugestões para a sua descrição. Por favor, tente descrever o medicamento novamente.",
    "tomou_mais_algum": "Você tomou mais algum medicamento?",
    "finalizado": "Triagem médica finalizada! Por favor, siga as instruções abaixo para continuar."
}

FLUXO = [
    "nome", "idade", "queixa_principal", "localizacao_lesoes", "inicio_sintomas",
    "caracteristicas_lesoes", "fatores_desencadeantes", "exposicao_solar",
    "historico_familiar", "historico_familiar_quais",
    "doencas_pre_existentes", "doencas_pre_existentes_quais",
    "alergias", "alergias_quais",
    "medicamentos_continuos", "medicamentos_continuos_quais",
    "medicamentos_recentes", "medicamentos_recentes_quais",
    "finalizado"
]
