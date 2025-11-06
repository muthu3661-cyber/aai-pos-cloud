from flask import Flask, request, render_template_string, send_from_directory
from werkzeug.utils import secure_filename
import os, datetime

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ADMIN_PASS = os.environ.get("REPORT_PASS", "speed123")

@app.route("/")
def index():
    files = sorted(os.listdir(UPLOAD_FOLDER), reverse=True)
    table = "".join(
        f"<tr><td>{f}</td>"
        f"<td><a href='/file/{f}' target='_blank'>View</a></td>"
        f"<td><a href='/file/{f}?dl=1'>Download</a></td></tr>"
        for f in files
    )
    return render_template_string(f"""
        <h2>AAI Wrapping POS Reports</h2>
        <table border=1 cellpadding=6>{table}</table>
    """)

@app.route("/upload", methods=["POST"])
def upload():
    token = request.form.get("token")
    if token != ADMIN_PASS:
        return "Unauthorized", 403
    file = request.files.get("file")
    if not file:
        return "No file", 400
    fname = secure_filename(file.filename)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_")
    savepath = os.path.join(UPLOAD_FOLDER, timestamp + fname)
    file.save(savepath)
    return "OK"

@app.route("/file/<path:fname>")
def serve_file(fname):
    dl = request.args.get("dl")
    return send_from_directory(UPLOAD_FOLDER, fname, as_attachment=bool(dl))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
