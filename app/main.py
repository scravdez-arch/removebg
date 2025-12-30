from flask import Flask, render_template, request, send_file
from rembg import remove
from PIL import Image
import os
import io

app = Flask(__name__)

INPUT_DIR = "/data/input"
OUTPUT_DIR = "/data/output"

os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def white_bg(img):
    bg = Image.new("RGB", img.size, (255, 255, 255))
    bg.paste(img, mask=img.split()[3])
    return bg

@app.route("/", methods=["GET", "POST"])
def index():
    results = []
    if request.method == "POST":
        files = request.files.getlist("images")
        for f in files:
            input_path = os.path.join(INPUT_DIR, f.filename)
            f.save(input_path)

            with open(input_path, "rb") as i:
                output = remove(i.read(), alpha_matting=False)

            img = Image.open(io.BytesIO(output)).convert("RGBA")
            white = white_bg(img)

            name = os.path.splitext(f.filename)[0]
            t_path = os.path.join(OUTPUT_DIR, f"{name}_transparent.png")
            w_path = os.path.join(OUTPUT_DIR, f"{name}_white.jpg")

            img.save(t_path)
            white.save(w_path, "JPEG", quality=95)

            results.append((t_path, w_path))

    return render_template("index.html", results=results)

@app.route("/download")
def download():
    path = request.args.get("path")
    return send_file(path, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)