import re
import fitz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = ["python","java","javascript","typescript","c++","c#","html","css","react","angular","vue","node.js","express","flask","django","fastapi","sql","mysql","postgresql","mongodb","sqlite","machine learning","deep learning","natural language processing","nlp","artificial intelligence","data science","pandas","numpy","scikit-learn","tensorflow","pytorch","opencv","power bi","tableau","excel","git","github","docker","kubernetes","aws","azure","linux","rest api","problem solving","data structures","algorithms","object oriented programming","oop","communication","teamwork","agile","testing","selenium","cybersecurity","networking","bootstrap","tailwind"]

SECTION_TERMS={
 "summary":["summary","profile","objective","career objective"],
 "education":["education","academic background","qualifications"],
 "experience":["experience","work experience","internship","employment"],
 "projects":["projects","personal projects","academic projects"],
 "skills":["skills","technical skills","core competencies"],
 "certifications":["certifications","certificates","courses"]
}

def extract_pdf_text(path):
    doc=fitz.open(path)
    try: return "\n".join(page.get_text("text") for page in doc)
    finally: doc.close()

def extract_skills(text):
    low=text.lower(); found=[]
    for skill in SKILLS:
        pattern=r"(?<![a-z0-9+#.])"+re.escape(skill)+r"(?![a-z0-9+#.])"
        if re.search(pattern,low): found.append(skill)
    return sorted(set(found))

def extract_contact(text):
    email=re.search(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",text,re.I)
    phone=re.search(r"(?<!\d)(?:\+?91[-\s]?)?[6-9]\d{9}(?!\d)",text)
    return {"email":email.group(0) if email else "Not detected","phone":phone.group(0) if phone else "Not detected"}

def extract_name(text):
    for line in text.splitlines()[:8]:
        s=re.sub(r"[^A-Za-z .'-]","",line).strip()
        if 2<=len(s.split())<=4 and s.lower() not in {"resume","curriculum vitae"} and not any(x in s.lower() for x in ["email","phone","linkedin"]):
            return s
    return "Not confidently detected"

def analyze_resume(resume,jd):
    resume=re.sub(r"\s+"," ",resume).strip()
    jd=re.sub(r"\s+"," ",jd).strip()
    rs=set(extract_skills(resume)); js=set(extract_skills(jd))
    matched=sorted(rs&js); missing=sorted(js-rs)
    skill_score=(len(matched)/len(js)*100) if js else 0
    vec=TfidfVectorizer(stop_words="english",ngram_range=(1,2),max_features=4000)
    mat=vec.fit_transform([resume,jd])
    text_score=round(float(cosine_similarity(mat[0:1],mat[1:2])[0][0])*100,1)
    low=resume.lower()
    sections={k:any(term in low for term in terms) for k,terms in SECTION_TERMS.items()}
    section_score=sum(sections.values())/len(sections)*100
    score=round(skill_score*.65+text_score*.25+section_score*.10)
    contact=extract_contact(resume)
    tips=[]
    if contact["email"]=="Not detected": tips.append("Add a professional email address.")
    if contact["phone"]=="Not detected": tips.append("Add a reachable phone number.")
    labels={"summary":"professional summary or career objective","education":"education section","experience":"experience or internship section","projects":"projects section","skills":"technical skills section"}
    for key,label in labels.items():
        if not sections[key]: tips.append("Consider adding a clearly labelled "+label+".")
    if missing: tips.append("If you genuinely have these skills, highlight them with evidence: "+", ".join(missing[:8])+".")
    if len(resume.split())<180: tips.append("Your resume is short. Add project details, technical responsibilities and measurable outcomes.")
    if not tips: tips.append("Good structure detected. Add measurable results and tailor project descriptions to this role.")
    return {"name":extract_name(resume),"contact":contact,"overall_score":max(0,min(100,score)),"skill_score":round(skill_score),"text_score":text_score,"section_score":round(section_score),"resume_skills":sorted(rs),"job_skills":sorted(js),"matched_skills":matched,"missing_skills":missing,"sections":sections,"suggestions":tips,"word_count":len(resume.split())}
