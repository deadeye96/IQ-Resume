import os, uuid
from flask import Flask, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename
from analyzer import analyze_resume, extract_pdf_text

BASE = os.path.abspath(os.path.dirname(__file__))
UPLOADS = os.path.join(BASE, "uploads")
os.makedirs(UPLOADS, exist_ok=True)
app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY","change-this-secret"), MAX_CONTENT_LENGTH=5*1024*1024)

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        f=request.files.get("resume")
        jd=request.form.get("job_description","").strip()
        if not f or not f.filename:
            flash("Please select a PDF resume.","error"); return redirect(url_for("index"))
        if not f.filename.lower().endswith(".pdf"):
            flash("Only PDF files are supported.","error"); return redirect(url_for("index"))
        if not jd:
            flash("Please paste a job description.","error"); return redirect(url_for("index"))
        path=os.path.join(UPLOADS, uuid.uuid4().hex+"_"+secure_filename(f.filename))
        try:
            f.save(path)
            text=extract_pdf_text(path)
            if len(text.strip())<40:
                flash("Not enough readable text. Please use a text-based PDF, not a scanned image.","error")
                return redirect(url_for("index"))
            result=analyze_resume(text,jd)
            result["filename"]=secure_filename(f.filename)
            return render_template("result.html",result=result)
        except Exception:
            app.logger.exception("Analysis error")
            flash("Could not read this PDF. Please try another valid PDF.","error")
            return redirect(url_for("index"))
        finally:
            if os.path.exists(path): os.remove(path)
    return render_template("index.html")

@app.errorhandler(413)
def too_large(e):
    flash("File is too large. Maximum size is 5 MB.","error")
    return redirect(url_for("index"))

@app.route("/health")
def health():
    return {"status":"ok","app":"ResumeIQ"}

if __name__=="__main__":
    app.run(debug=True)
