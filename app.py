from flask import Flask, render_template, request, send_file
from rembg import remove, new_session
from PIL import Image
import io
import base64
import os

app = Flask(__name__)

# Load the accurate model once when the server starts
session = new_session(model_name="isnet-general-use")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/remove-bg', methods=['POST'])
def remove_bg():
    image_file = request.files['image']
    input_image = Image.open(image_file).convert("RGBA")
    
    # Use the more accurate model
    output_image = remove(input_image, session=session)

    buffered = io.BytesIO()
    output_image.save(buffered, format="PNG")
    buffered.seek(0)

    img_base64 = base64.b64encode(buffered.read()).decode('utf-8')
    return {
        'preview': f"data:image/png;base64,{img_base64}"
    }

@app.route('/download', methods=['POST'])
def download():
    image_file = request.files['image']
    input_image = Image.open(image_file).convert("RGBA")

    # Remove background
    output_image = remove(input_image, session=session)

    # Get original filename (without extension)
    original_name = os.path.splitext(image_file.filename)[0]
    download_name = f"removebg-{original_name}.png"

    # Save to buffer
    buffered = io.BytesIO()
    output_image.save(buffered, format="PNG")
    buffered.seek(0)

    return send_file(
        buffered,
        as_attachment=True,
        download_name=download_name,
        mimetype='image/png'
    )

if __name__ == '__main__':
    app.run(debug=True)
