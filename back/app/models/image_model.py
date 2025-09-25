class Image:
    def __init__(self, case_id, base64_data, image_type, processed_base64=None):
        self.case_id = case_id
        self.base64_data = base64_data
        self.image_type = image_type
        self.processed_base64 = processed_base64
