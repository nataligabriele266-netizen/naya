from datetime import datetime

class Case:
    def __init__(self, case_id, anamnesis, status='pendente', timestamp=None):
        self.case_id = case_id
        self.anamnesis = anamnesis
        self.status = status
        self.timestamp = timestamp or datetime.now()
