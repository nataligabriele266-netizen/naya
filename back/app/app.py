from flask import Flask, render_template
from controllers.auth_controller import login_controller
from controllers.chat_controller import chat_controller
from controllers.case_controller import save_anamnesis_controller
from controllers.image_controller import upload_images_controller

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    return login_controller()

@app.route('/chat', methods=['POST'])
def chat():
    return chat_controller()

@app.route('/save_anamnesis', methods=['POST'])
def save_anamnesis():
    return save_anamnesis_controller()

@app.route('/api/upload_images/<case_id>', methods=['POST'])
def upload_images(case_id):
    return upload_images_controller(case_id)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
