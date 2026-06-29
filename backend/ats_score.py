import re
import datetime

# ── Category keyword banks ────────────────────────────────────────────────────
CATEGORY_KEYWORDS = {
    "Data Science": ["python","machine learning","deep learning","tensorflow","keras",
        "pytorch","pandas","numpy","scikit-learn","sql","statistics","data analysis",
        "nlp","computer vision","data visualization","tableau","power bi","spark",
        "hadoop","aws","azure","docker","git","jupyter","r"],
    "Java Developer": ["java","spring","spring boot","hibernate","maven","gradle","junit",
        "rest api","microservices","docker","kubernetes","sql","git","agile","tomcat",
        "jvm","multithreading","design patterns","mysql","mongodb"],
    "Python Developer": ["python","django","flask","fastapi","rest api","sql","postgresql",
        "git","docker","pytest","celery","redis","aws","microservices","agile","numpy",
        "pandas","linux","ci/cd","mongodb"],
    "Web Designing": ["html","css","javascript","react","angular","vue","figma","photoshop",
        "ui/ux","responsive design","bootstrap","sass","webpack","git","typescript",
        "tailwind","illustrator","wireframe"],
    "DevOps Engineer": ["docker","kubernetes","jenkins","ci/cd","aws","azure","gcp",
        "terraform","ansible","linux","bash","git","monitoring","grafana","prometheus",
        "nginx","helm","python"],
    "HR": ["recruitment","talent acquisition","onboarding","payroll","employee relations",
        "performance management","hris","workday","sap","compensation","benefits",
        "training","compliance","labor law","interviewing","sourcing"],
    "Testing": ["selenium","test automation","manual testing","jira","agile","api testing",
        "postman","junit","testng","cucumber","bdd","regression testing",
        "performance testing","jmeter","sql"],
    "Automation Testing": ["selenium","python","java","testng","junit","cucumber","bdd",
        "api testing","rest assured","postman","jira","ci/cd","jenkins","maven","git",
        "appium","mobile testing"],
    "Blockchain": ["solidity","ethereum","smart contracts","web3","defi","nft",
        "hyperledger","bitcoin","cryptography","node.js","react","truffle","hardhat",
        "metamask","ipfs"],
    "Business Analyst": ["requirements analysis","use cases","uml","business process",
        "sql","excel","tableau","power bi","agile","scrum","stakeholder management",
        "gap analysis","documentation","jira"],
    "Civil Engineer": ["autocad","structural design","construction","project management",
        "revit","ms project","concrete","steel","foundation","surveying","estimation",
        "quality control","safety"],
    "Database": ["sql","mysql","postgresql","oracle","mongodb","redis","database design",
        "normalization","indexing","stored procedures","performance tuning","backup",
        "replication","nosql","etl"],
    "ETL Developer": ["etl","informatica","ssis","talend","sql","data warehouse","python",
        "spark","hadoop","oracle","data modeling","data pipeline","unix",
        "shell scripting","mysql"],
    "Electrical Engineering": ["autocad","matlab","circuit design","plc","scada",
        "power systems","embedded systems","c","microcontroller","pcb design",
        "solidworks","proteus"],
    "Hadoop": ["hadoop","hive","pig","spark","hdfs","mapreduce","hbase","kafka","sqoop",
        "oozie","yarn","java","python","scala","aws","azure"],
    "Health and fitness": ["fitness","nutrition","personal training","coaching","anatomy",
        "physiology","cpr","first aid","wellness","exercise science","diet planning"],
    "Mechanical Engineer": ["autocad","solidworks","catia","ansys","matlab","manufacturing",
        "thermodynamics","fluid mechanics","project management","quality control",
        "lean","six sigma"],
    "Network Security Engineer": ["network security","firewall","vpn","ids/ips",
        "penetration testing","cissp","ceh","linux","python","siem","tcp/ip",
        "wireshark","vulnerability assessment","encryption"],
    "Operations Manager": ["operations management","process improvement","lean","six sigma",
        "supply chain","kpi","team leadership","budgeting","project management",
        "pmp","erp","sap"],
    "PMO": ["project management","pmp","prince2","agile","scrum","risk management",
        "budget","stakeholder management","ms project","jira","resource planning",
        "governance"],
    "SAP Developer": ["sap","abap","fiori","hana","s/4hana","btp","odata","bapi","idoc",
        "smartforms","workflow","customization","basis","mm","sd"],
    "Sales": ["sales","crm","salesforce","negotiation","lead generation",
        "account management","b2b","b2c","revenue","quota","pipeline","cold calling",
        "customer acquisition","upselling"],
    "Advocate": ["litigation","legal research","contract drafting","compliance","court",
        "legal advisory","arbitration","negotiation","corporate law","criminal law",
        "civil law"],
    "Arts": ["design","illustration","photoshop","illustrator","indesign","typography",
        "branding","creative direction","portfolio","color theory","layout","print",
        "digital art"],
    "DotNet Developer": ["c#",".net","asp.net","mvc","web api","entity framework",
        "sql server","azure","docker","rest api","git","microservices","linq",
        "visual studio","agile"],
}

DEFAULT_KEYWORDS = ["communication","leadership","teamwork","project management",
                    "problem solving","analytical","microsoft office","excel"]

ACTION_VERBS = [
    "achieved","administered","analyzed","architected","automated","built",
    "collaborated","created","debugged","delivered","deployed","designed",
    "developed","directed","enhanced","established","evaluated","executed",
    "generated","implemented","improved","increased","initiated","integrated",
    "launched","led","managed","migrated","optimized","orchestrated","planned",
    "reduced","refactored","resolved","scaled","spearheaded","streamlined",
    "trained","transformed","utilized",
]

TECH_CATEGORIES = {
    "Data Science","Python Developer","Java Developer","Web Designing",
    "DevOps Engineer","Blockchain","DotNet Developer","Database","ETL Developer",
    "Hadoop","Automation Testing","Testing","Network Security Engineer",
}

# Vocabulary for JD skill extraction
TECH_SKILLS_VOCAB = sorted([
    # Languages
    "python","java","javascript","typescript","c++","c#","go","golang","rust","swift",
    "kotlin","ruby","php","scala","r","matlab","bash","sql","html","css","dart",
    # Frontend
    "react","angular","vue","svelte","next.js","tailwind","bootstrap","sass","webpack","vite",
    # Backend
    "django","flask","fastapi","spring","spring boot","node.js","express","rails",
    "asp.net","nestjs","graphql","rest api","grpc","laravel","fastify",
    # Cloud
    "aws","azure","gcp","google cloud","ec2","s3","lambda","cloudformation",
    # DevOps
    "docker","kubernetes","jenkins","terraform","ansible","github actions","gitlab ci",
    "ci/cd","prometheus","grafana","nginx","linux","helm",
    # Data & ML
    "tensorflow","pytorch","keras","scikit-learn","pandas","numpy","spark","hadoop",
    "kafka","airflow","dbt","tableau","power bi","machine learning","deep learning",
    "nlp","computer vision","data science",
    # Databases
    "mysql","postgresql","mongodb","redis","elasticsearch","oracle","dynamodb",
    "cassandra","sqlite","snowflake","bigquery","neo4j",
    # Tools & practices
    "git","jira","figma","postman","swagger","datadog","sentry","agile","scrum",
    "microservices","devops","ci/cd","tdd","bdd","rest","graphql",
], key=len, reverse=True)  # longest-first avoids partial matches

SOFT_SKILLS_VOCAB = [
    "communication","leadership","teamwork","collaboration","problem solving",
    "analytical","management","initiative","presentation","negotiation",
    "adaptability","mentoring","decision making","time management","critical thinking",
]


# ── ATS Score ─────────────────────────────────────────────────────────────────
def calculate_ats_score(text: str, category: str) -> tuple:
    lower = text.lower()
    breakdown = {}

    # 1. Contact Info — 10 pts
    c = 0
    if re.search(r'\b[\w.+-]+@[\w-]+\.[\w.]+\b', text):       c += 4
    if re.search(r'(\+?\d[\d\s\-(). ]{7,}\d)', text):          c += 3
    if "linkedin" in lower:                                     c += 2
    if "github" in lower:                                       c += 1
    breakdown["Contact Info"] = {"score": c, "max": 10}

    # 2. Key Sections — 20 pts
    weights = {"experience": 6, "education": 5, "skills": 4,
               "projects": 3, "summary": 1, "objective": 1}
    s, missing = 0, []
    for sec, pts in weights.items():
        if sec in lower: s += pts
        else: missing.append(sec.title())
    breakdown["Key Sections"] = {"score": min(s, 20), "max": 20, "missing": missing}

    # 3. Keyword Match — 25 pts
    kws = CATEGORY_KEYWORDS.get(category, DEFAULT_KEYWORDS)
    found_kw = [k for k in kws if k in lower]
    miss_kw  = [k for k in kws if k not in lower]
    k = min(int(len(found_kw) / max(len(kws), 1) * 25), 25)
    breakdown["Keyword Match"] = {"score": k, "max": 25,
                                   "found": found_kw[:8], "missing": miss_kw[:8]}

    # 4. Content Length — 15 pts
    words = len(text.split())
    l = 15 if words >= 400 else (11 if words >= 300 else (7 if words >= 200 else (3 if words >= 100 else 0)))
    breakdown["Content Length"] = {"score": l, "max": 15, "words": words}

    # 5. Action Verbs — 15 pts
    found_av = [v for v in ACTION_VERBS if v in lower]
    a = min(len(found_av) * 2, 15)
    breakdown["Action Verbs"] = {"score": a, "max": 15, "found": found_av[:5]}

    # 6. Quantified Results — 15 pts
    quants = re.findall(r'\d+\s*%|\$\s*[\d,]+|\d+\+|\b\d+x\b', text, re.I)
    q = min(len(quants) * 4, 15)
    breakdown["Quantified Results"] = {"score": q, "max": 15, "count": len(quants)}

    return sum(v["score"] for v in breakdown.values()), breakdown


def generate_improvements(text: str, category: str, breakdown: dict) -> list:
    lower = text.lower()
    tips  = []
    score = sum(v["score"] for v in breakdown.values())

    if   score >= 80: tips.append(("success", f"ATS Score {score}/100 — Excellent! You're in the top 15% of applicants for automated screening."))
    elif score >= 60: tips.append(("info",    f"ATS Score {score}/100 — Good. Targeted improvements below will push you past 80 and increase callback rates."))
    elif score >= 40: tips.append(("warning", f"ATS Score {score}/100 — Below average. Most ATS systems auto-reject under 60. Fix the issues below."))
    else:             tips.append(("critical", f"ATS Score {score}/100 — High auto-rejection risk. Immediate revision needed across all sections."))

    if not re.search(r'\b[\w.+-]+@[\w-]+\.[\w.]+\b', text):
        tips.append(("critical", "No email address found — recruiters cannot contact you. Add it to the header."))
    if not re.search(r'(\+?\d[\d\s\-(). ]{7,}\d)', text):
        tips.append(("warning",  "No phone number detected — required field in most ATS systems."))
    if "linkedin" not in lower:
        tips.append(("warning",  "LinkedIn URL missing — 87% of recruiters verify candidates on LinkedIn before shortlisting."))
    if "github" not in lower and category in TECH_CATEGORIES:
        tips.append(("warning",  "GitHub profile missing — tech recruiters expect a live portfolio of your code."))

    for sec in breakdown.get("Key Sections", {}).get("missing", []):
        prio = "critical" if sec.lower() in ("experience", "skills") else "warning"
        tips.append((prio, f"'{sec}' section not found — ATS treats this as a major gap. Add it even if brief."))

    miss_kw = breakdown.get("Keyword Match", {}).get("missing", [])
    if miss_kw:
        tips.append(("warning", f"Missing role-specific keywords: {', '.join(miss_kw[:6])}"))

    if breakdown.get("Action Verbs", {}).get("score", 0) < 8:
        tips.append(("info", "Weak verbs — replace with: Led, Architected, Optimised, Scaled, Delivered, Reduced, Launched."))

    if breakdown.get("Quantified Results", {}).get("score", 0) < 8:
        tips.append(("warning", "No quantified achievements. Add numbers: 'Increased throughput 40%', 'Managed 8-person team', 'Cut costs by $20K'."))

    words = breakdown.get("Content Length", {}).get("words", 0)
    if words < 250:
        tips.append(("critical", f"Resume too thin ({words} words). ATS needs 350–600 words to rank you accurately."))
    elif words > 850:
        tips.append(("info",    f"Resume long ({words} words). Trim to ~600 words — recruiters average 7 seconds on first read."))

    return tips


# ── JD Match Score ────────────────────────────────────────────────────────────
def _extract_skills(text: str) -> list:
    lower = text.lower()
    return [s for s in TECH_SKILLS_VOCAB if s in lower]


def _years_required(text: str) -> int:
    for pat in [
        r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:relevant\s+)?(?:work\s+)?experience',
        r'experience\s*(?:of\s*)?(\d+)\+?\s*years?',
        r'minimum\s+(?:of\s+)?(\d+)\s+years?',
        r'at\s+least\s+(\d+)\s+years?',
    ]:
        m = re.search(pat, text.lower())
        if m: return int(m.group(1))
    return 0


def _estimate_exp(text: str) -> int:
    curr = datetime.datetime.now().year
    ranges = re.findall(
        r'(20\d{2})\s*[-–—]\s*(20\d{2}|[Pp]resent|[Cc]urrent|[Tt]ill)', text)
    if ranges:
        total = 0
        for s, e in ranges:
            total += max(0, (curr if not e[:2].isdigit() else int(e)) - int(s))
        return min(total, 25)
    years = re.findall(r'20\d{2}', text)
    if years:
        ys = [int(y) for y in years]
        return min(max(ys) - min(ys), 15)
    return 0


def _edu_score(resume: str, jd: str) -> int:
    rl, jl = resume.lower(), jd.lower()
    needs_phd  = any(t in jl for t in ["phd","ph.d","doctorate"])
    needs_ms   = any(t in jl for t in ["master's","masters","m.s.","m.tech","mba"])
    needs_deg  = any(t in jl for t in ["bachelor's","bachelors","b.s.","b.tech","degree","b.e."])
    has_phd    = any(t in rl for t in ["phd","ph.d","doctorate"])
    has_ms     = any(t in rl for t in ["master's","masters","m.s.","m.tech","mba","m.e."])
    has_deg    = any(t in rl for t in ["bachelor's","bachelors","b.s.","b.tech","b.e.","b.sc","degree"])
    if needs_phd:  return 10 if has_phd else (7 if has_ms else (4 if has_deg else 0))
    if needs_ms:   return 10 if (has_phd or has_ms) else (6 if has_deg else 2)
    if needs_deg:  return 10 if (has_phd or has_ms or has_deg) else 4
    return 10


def calculate_jd_match_score(resume_text: str, jd_text: str) -> tuple:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    rl, jl = resume_text.lower(), jd_text.lower()
    breakdown = {}

    # 1. Skills Match — 40 pts
    jd_skills  = _extract_skills(jd_text)
    matched    = [s for s in jd_skills if s in rl]
    missing    = [s for s in jd_skills if s not in rl]
    sk_score   = min(int(len(matched) / max(len(jd_skills), 1) * 40), 40) if jd_skills else 20
    breakdown["Skills Match"] = {"score": sk_score, "max": 40,
                                  "matched": matched[:8], "missing": missing[:8]}

    # 2. TF-IDF Semantic Similarity — 25 pts  (real cosine distance)
    sim_val = 0.0
    try:
        tfidf  = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
        matrix = tfidf.fit_transform([resume_text, jd_text])
        sim_val = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except Exception:
        pass
    sim_score = min(int(sim_val * 60), 25)
    breakdown["Content Similarity"] = {"score": sim_score, "max": 25,
                                        "pct": round(sim_val * 100)}

    # 3. Experience Level — 15 pts
    req  = _years_required(jd_text)
    est  = _estimate_exp(resume_text)
    if   req == 0:           exp_s = 12
    elif est >= req:         exp_s = 15
    elif est >= req * 0.75:  exp_s = 10
    elif est >= req * 0.5:   exp_s = 6
    else:                    exp_s = 2
    breakdown["Experience Level"] = {"score": exp_s, "max": 15,
                                      "required": req, "estimated": est}

    # 4. Education — 10 pts
    breakdown["Education"] = {"score": _edu_score(resume_text, jd_text), "max": 10}

    # 5. Soft Skills — 10 pts
    jd_soft  = [s for s in SOFT_SKILLS_VOCAB if s in jl]
    res_soft = [s for s in jd_soft if s in rl]
    ss_score = min(int(len(res_soft) / max(len(jd_soft), 1) * 10), 10) if jd_soft else 8
    breakdown["Soft Skills"] = {"score": ss_score, "max": 10,
                                 "matched": res_soft,
                                 "missing": [s for s in jd_soft if s not in rl]}

    return sum(v["score"] for v in breakdown.values()), breakdown


def generate_jd_improvements(resume_text: str, jd_text: str, breakdown: dict) -> list:
    rl, jl = resume_text.lower(), jd_text.lower()
    tips  = []
    score = sum(v["score"] for v in breakdown.values())

    if   score >= 80: tips.append(("success", f"JD Match {score}/100 — Strong fit! You meet or exceed most requirements for this role."))
    elif score >= 65: tips.append(("info",    f"JD Match {score}/100 — Good fit. A few keyword additions and you stand out significantly."))
    elif score >= 50: tips.append(("warning", f"JD Match {score}/100 — Moderate fit. Tailor your resume specifically for this JD before applying."))
    else:             tips.append(("critical", f"JD Match {score}/100 — Weak fit. Significant gaps between your profile and this role's requirements."))

    missing_sk = breakdown.get("Skills Match", {}).get("missing", [])
    if missing_sk:
        tips.append(("warning", f"JD requires skills not on your resume: {', '.join(missing_sk[:6])}. Add them if you have any experience."))

    exp = breakdown.get("Experience Level", {})
    req, est = exp.get("required", 0), exp.get("estimated", 0)
    if req > 0 and est < req:
        tips.append(("warning", f"JD asks for {req}+ years; resume suggests ~{est} years. Highlight more accomplishments to close the gap."))

    sim_pct = breakdown.get("Content Similarity", {}).get("pct", 0)
    if sim_pct < 25:
        tips.append(("warning", "Low content overlap with JD. Mirror the JD's exact wording for key responsibilities and skills in your resume."))

    if breakdown.get("Education", {}).get("score", 10) < 7:
        tips.append(("info", "Education requirement may not be met. Highlight certifications, bootcamps, or relevant projects to compensate."))

    miss_soft = breakdown.get("Soft Skills", {}).get("missing", [])
    if miss_soft:
        tips.append(("info", f"Add soft skills from the JD: {', '.join(miss_soft[:4])} — these boost ATS ranking for this role."))

    return tips
