from flask import request, jsonify
from services.chat_service import get_next_question

def chat_controller():
    data = request.get_json()
    pergunta_atual = data.get('pergunta_atual_key')
    resposta = data.get('message', '')
    response_text, next_key, sugestoes = get_next_question(pergunta_atual, resposta)
    return jsonify({'response_text': response_text, 'next_question_key': next_key, 'sugestoes': sugestoes})
