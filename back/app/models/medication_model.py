class Medication:
    def __init__(self, nome, descricao, base64_image=None, mime_type='image/jpg'):
        self.nome = nome
        self.descricao = descricao
        self.base64_image = base64_image
        self.mime_type = mime_type
