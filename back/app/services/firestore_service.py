from config import db
from models.medication_model import Medication

def get_medication_suggestions(descricao):
    if not db or not descricao:
        return []

    palavras = [s.lower() for s in descricao.split() if len(s) > 2]
    suggestions = []
    try:
        docs = db.collection("medicamentos").stream()
        for doc in docs:
            data = doc.to_dict()
            nome = data.get("nome", "").lower()
            desc = data.get("descricao", "").lower()
            if any(p in nome or p in desc for p in palavras):
                suggestions.append({
                    "nome": data["nome"],
                    "base64_image": data.get("base64_image"),
                    "mime_type": data.get("mime_type")
                })
        return suggestions
    except:
        return []
