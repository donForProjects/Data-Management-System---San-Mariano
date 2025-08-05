from flask import Flask, render_template, request, redirect, url_for, send_file
from werkzeug.utils import secure_filename
import os, csv, uuid
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
CSV_FILE = 'documents.csv'

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Title', 'Filename', 'Schedule', 'Status', 'Upload Time'])

@app.route('/')
def index():
    documents = []
    with open(CSV_FILE, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            documents.append(row)
    return render_template('index.html', documents=documents)

@app.route('/upload', methods=['POST'])
def upload():
    title = request.form['title']
    schedule = request.form['schedule']
    file = request.files['document']
    if file:
        filename = secure_filename(file.filename)
        uid = str(uuid.uuid4())
        filepath = os.path.join(UPLOAD_FOLDER, uid + '_' + filename)
        file.save(filepath)
        with open(CSV_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([uid, title, filepath, schedule, 'Pending', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
    return redirect(url_for('index'))

@app.route('/admin')
def admin():
    documents = []
    with open(CSV_FILE, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            documents.append(row)
    return render_template('admin.html', documents=documents)

@app.route('/update_status', methods=['POST'])
def update_status():
    doc_id = request.form['doc_id']
    new_status = request.form['status']
    updated_rows = []
    with open(CSV_FILE, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['ID'] == doc_id:
                row['Status'] = new_status
            updated_rows.append(row)

    with open(CSV_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Title', 'Filename', 'Schedule', 'Status', 'Upload Time'])
        writer.writeheader()
        for row in updated_rows:
            writer.writerow(row)

    return redirect(url_for('admin'))

@app.route('/download/<path:filename>')
def download(filename):
    return send_file(os.path.join(UPLOAD_FOLDER, filename), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)