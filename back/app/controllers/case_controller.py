from flask import request, jsonify
from config import db
from datetime import datetime
from firebase_admin import firestore  

def save_anamnesis_controller():
    data = request.get_json()
    anamnesis = data.get('anamnesis')
    if not anamnesis:
        return jsonify({'error': 'Dados obrigatórios'}), 400

    nome = anamnesis.get('nome','anonimo').lower().replace(' ','_')
    case_id = f"{nome}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    doc_ref = db.collection('casos').document(case_id)
    doc_ref.set({
        'anamnese': anamnesis,
        'timestamp_criacao': firestore.SERVER_TIMESTAMP, 
        'status': 'pendente'
    })
    return jsonify({'message':'Anamnese salva','case_id': case_id}), 201
