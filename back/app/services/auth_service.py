from config import USERS

def authenticate(email, password):
    user = USERS.get(email)
    if user and user['password'] == password:
        return True, user['redirect_url']
    return False, None
