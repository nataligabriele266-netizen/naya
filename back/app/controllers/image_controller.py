from flask import request, jsonify
from services.image_service import save_images

def upload_images_controller(case_id):
    rosto = request.files.get('foto_rosto')
    lesao = request.files.get('foto_lesao')
    if not rosto or not lesao:
        return jsonify({'success': False, 'message': 'As duas imagens são obrigatórias.'}), 400
    save_images(case_id, rosto, lesao)
    return jsonify({'success': True, 'message':'Imagens salvas e processadas'})
