from flask import Flask, render_template, request, send_file
from PyPDF2 import PdfReader
from gtts import gTTS
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

LANGUAGES = {
    'fr': 'French',
    'en': 'English',
    'es': 'Spanish',
    'de': 'German',
    'it': 'Italian',
    'ar': 'Arabic',
    'pt': 'Portuguese',
    'zh-cn': 'Chinese',
    'hi': 'Hindi',
    'ja': 'Japanese'
}

def pdf_to_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content + "\n"
    return text

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        pdf_file = request.files['pdf_file']
        lang = request.form['lang']
        if pdf_file and lang in LANGUAGES:
            filename = secure_filename(pdf_file.filename)
            pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            pdf_file.save(pdf_path)

            # Extraction texte
            text = pdf_to_text(pdf_path)

            if not text.strip():
                return "⚠️ Le fichier PDF ne contient pas de texte."

            # Génération audio
            audio_path = 'static/output_audio.mp3'
            tts = gTTS(text=text, lang=lang)
            tts.save(audio_path)

            return render_template('index.html', audio_path=audio_path, languages=LANGUAGES)

    return render_template('index.html', audio_path=None, languages=LANGUAGES)

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    app.run(debug=True)
