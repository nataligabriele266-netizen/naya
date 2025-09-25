import base64
from io import BytesIO
from PIL import Image
import numpy as np
from config import db
from services.ia_service import apply_ia_filter

def save_images(case_id, rosto_file, lesao_file):
    rosto_data = rosto_file.read()
    lesao_data = lesao_file.read()

    rosto_base64 = base64.b64encode(rosto_data).decode('utf-8')
    lesao_base64 = base64.b64encode(lesao_data).decode('utf-8')

    rosto_doc_ref = db.collection('casos').document(case_id).collection('images').document()
    lesao_doc_ref = db.collection('casos').document(case_id).collection('images').document()

    rosto_doc_ref.set({'case_id': case_id, 'base64': rosto_base64, 'image_type': 'rosto'})
    lesao_doc_ref.set({'case_id': case_id, 'base64': lesao_base64, 'image_type': 'lesao'})

  
    img_pil = Image.open(BytesIO(lesao_data)).convert('RGB')
    img_np = np.array(img_pil)
    processed_np = apply_ia_filter(img_np)
    processed_pil = Image.fromarray(processed_np)
    buffer = BytesIO()
    processed_pil.save(buffer, format='PNG')
    processed_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    lesao_doc_ref.update({'processed_base64': processed_base64})
    return True
