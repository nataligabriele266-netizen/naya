class User:
    def __init__(self, email, password, role, redirect_url):
        self.email = email
        self.password = password
        self.role = role
        self.redirect_url = redirect_url
