import re
from typing import Dict, List, Any, Optional

# Comprehensive technical skills lexicon for intelligent categorization
TECH_SKILLS_DB = {
    "languages": [
        "python", "javascript", "typescript", "java", "c++", "c#", "c", "golang", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "dart", "sql", "html", "css", "bash", "shell"
    ],
    "frameworks_and_libraries": [
        "react", "react.js", "next.js", "nextjs", "vue", "vue.js", "angular", "node.js", "nodejs",
        "express", "express.js", "fastapi", "flask", "django", "spring boot", "spring", "asp.net",
        ".net core", "tailwind", "tailwindcss", "bootstrap", "graphql", "rest api", "redux",
        "pytorch", "tensorflow", "keras", "scikit-learn", "pandas", "numpy", "opencv", "langchain", "llamaindex"
    ],
    "cloud_and_devops": [
        "aws", "amazon web services", "azure", "microsoft azure", "gcp", "google cloud",
        "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins", "github actions", "gitlab ci",
        "ci/cd", "linux", "nginx", "helm", "prometheus", "grafana"
    ],
    "databases_and_tools": [
        "postgresql", "postgres", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
        "cassandra", "dynamodb", "git", "github", "jira", "kafka", "rabbitmq", "postman",
        "figma", "tableau", "power bi", "snowflake", "bigquery"
    ],
    "concepts_and_domains": [
        "machine learning", "deep learning", "nlp", "computer vision", "llms", "generative ai",
        "microservices", "distributed systems", "system architecture", "data engineering",
        "agile", "scrum", "devops", "mlops", "cybersecurity", "restful apis", "test-driven development", "tdd"
    ]
}

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_PATTERN = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
LINKEDIN_PATTERN = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+", re.IGNORECASE)
GITHUB_PATTERN = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+", re.IGNORECASE)


def extract_contact_info(text: str) -> Dict[str, Any]:
    """Extract candidate contact information using regex."""
    emails = EMAIL_PATTERN.findall(text)
    phones = PHONE_PATTERN.findall(text)
    linkedin = LINKEDIN_PATTERN.findall(text)
    github = GITHUB_PATTERN.findall(text)

    email = emails[0] if emails else ""
    phone = phones[0] if phones else ""
    linkedin_url = linkedin[0] if linkedin else ""
    github_url = github[0] if github else ""

    return {
        "email": email,
        "phone": phone,
        "linkedin": linkedin_url,
        "github": github_url,
    }


def extract_candidate_name(text: str, filename: str = "") -> str:
    """Heuristically extract candidate name from top lines or filename."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if not lines:
        if filename:
            # Fallback to filename without extension
            cleaned = re.sub(r"[_\-\.]resume.*", "", filename, flags=re.IGNORECASE)
            cleaned = re.sub(r"[\-_]", " ", cleaned).strip()
            return cleaned.title()
        return "Unknown Candidate"

    # Inspect top 5 lines for a candidate name (2-4 words, capitalized, no punctuation/email/phone)
    for line in lines[:5]:
        # Skip headers or common labels
        if any(keyword in line.lower() for keyword in ["resume", "curriculum", "cv", "page", "email:", "phone:", "http", "@"]):
            continue
        words = line.split()
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z\.\'-]+$", w) for w in words):
            return line.title()

    # Fallback to the first non-empty line if reasonably short
    first_line = lines[0]
    if len(first_line.split()) <= 4 and len(first_line) < 40 and not any(c in first_line for c in ["@", ":", "/", "\\"]):
        return first_line.title()

    if filename:
        cleaned = re.sub(r"([a-z])([A-Z])", r"\1 \2", filename)
        cleaned = re.sub(r"[_\-\.]resume.*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\.(pdf|txt|docx)$", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"[\-_]", " ", cleaned).strip()
        if cleaned:
            return cleaned.title()

    return "Candidate"


def extract_skills_heuristic(text: str) -> Dict[str, List[str]]:
    """Extract and categorize skills found within the resume text."""
    lower_text = " " + text.lower() + " "
    # Replace common separators with spaces for word boundary matching
    cleaned_for_search = re.sub(r"[,/|()•\-\n\r\t]", " ", lower_text)
    
    extracted: Dict[str, List[str]] = {
        "technical_skills": [],
        "languages": [],
        "frameworks": [],
        "cloud_devops": [],
        "databases_tools": [],
        "all_skills": []
    }

    found_skills_set = set()

    for category, skills in TECH_SKILLS_DB.items():
        for skill in skills:
            # Pattern matching with word boundary
            pattern = r"(?:^|\s|\W)" + re.escape(skill) + r"(?:$|\s|\W)"
            if re.search(pattern, cleaned_for_search):
                formatted_skill = skill.capitalize() if len(skill) > 3 else skill.upper()
                # Specific casing standardizations
                overrides = {
                    "javascript": "JavaScript", "typescript": "TypeScript", "c++": "C++", "c#": "C#",
                    "react": "React", "react.js": "React", "next.js": "Next.js", "vue": "Vue.js",
                    "fastapi": "FastAPI", "mongodb": "MongoDB", "postgresql": "PostgreSQL", "mysql": "MySQL",
                    "aws": "AWS", "gcp": "GCP", "ci/cd": "CI/CD", "html": "HTML5", "css": "CSS3",
                    "pytorch": "PyTorch", "tensorflow": "TensorFlow", "scikit-learn": "Scikit-Learn",
                    "power bi": "Power BI", "graphql": "GraphQL", "docker": "Docker", "kubernetes": "Kubernetes",
                    "node.js": "Node.js", "nodejs": "Node.js", "django": "Django", "flask": "Flask"
                }
                display_name = overrides.get(skill, formatted_skill)
                if display_name not in found_skills_set:
                    found_skills_set.add(display_name)
                    extracted["all_skills"].append(display_name)
                    if category == "languages":
                        extracted["languages"].append(display_name)
                    elif category == "frameworks_and_libraries":
                        extracted["frameworks"].append(display_name)
                    elif category == "cloud_and_devops":
                        extracted["cloud_devops"].append(display_name)
                    elif category == "databases_and_tools":
                        extracted["databases_tools"].append(display_name)
                    else:
                        extracted["technical_skills"].append(display_name)

    return extracted


def extract_sections(text: str) -> Dict[str, str]:
    """Break resume down into sections (Experience, Education, Projects, Summary)."""
    section_headers = [
        ("summary", r"(?:professional summary|summary|about me|profile|objective)"),
        ("experience", r"(?:work experience|professional experience|employment history|experience)"),
        ("education", r"(?:education|academic background|qualifications)"),
        ("skills", r"(?:technical skills|skills & expertise|skills|technologies|core competencies)"),
        ("projects", r"(?:projects|key projects|personal projects)"),
        ("certifications", r"(?:certifications|certificates|licenses)"),
    ]

    header_regexes = [(name, re.compile(rf"^(?:[0-9\.\s]*){pattern}[:\s]*$", re.IGNORECASE | re.MULTILINE)) for name, pattern in section_headers]

    matches = []
    for name, regex in header_regexes:
        for match in regex.finditer(text):
            matches.append((match.start(), name, match.group(0)))

    matches.sort(key=lambda x: x[0])

    sections: Dict[str, str] = {name: "" for name, _ in section_headers}
    
    if not matches:
        # Fallback: whole text is general
        sections["summary"] = text[:500]
        sections["experience"] = text
        return sections

    for i, (start_idx, name, header_str) in enumerate(matches):
        content_start = start_idx + len(header_str)
        content_end = matches[i + 1][0] if i + 1 < len(matches) else len(text)
        section_content = text[content_start:content_end].strip()
        sections[name] = section_content

    return sections


def extract_experience_timeline(exp_text: str) -> List[Dict[str, Any]]:
    """Parse work experience entries (title, company, dates, description)."""
    if not exp_text.strip():
        return []

    lines = exp_text.split("\n")
    experiences = []
    current_entry: Optional[Dict[str, Any]] = None

    date_regex = re.compile(r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)?\s*\d{4}\s*[-–—to]+\s*(?:present|current|\d{4}))", re.IGNORECASE)

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue

        date_match = date_regex.search(line_clean)
        # Check if line looks like a job header (contains date or title keywords)
        if date_match or (len(line_clean) < 80 and any(keyword in line_clean.lower() for keyword in ["engineer", "developer", "lead", "manager", "architect", "intern", "consultant", "analyst", "specialist"])):
            if current_entry:
                experiences.append(current_entry)
            
            dates = date_match.group(1) if date_match else "N/A"
            header_without_date = date_regex.sub("", line_clean).strip(" -|,")
            
            # Try splitting by common company separators: at, -, |, @, ,
            parts = re.split(r"\s+(?:at|-|\||@|,)\s+", header_without_date, maxsplit=1)
            title = parts[0].strip() if parts else header_without_date
            company = parts[1].strip() if len(parts) > 1 else ""

            current_entry = {
                "title": title or "Software Professional",
                "company": company or "Technology Company",
                "dates": dates,
                "description": []
            }
        else:
            if current_entry:
                bullet = line_clean.lstrip("•-* ").strip()
                if bullet:
                    current_entry["description"].append(bullet)

    if current_entry:
        experiences.append(current_entry)

    return experiences


def extract_education_entries(edu_text: str) -> List[Dict[str, Any]]:
    """Parse education entries (degree, institution, year)."""
    if not edu_text.strip():
        return []

    lines = [line.strip() for line in edu_text.split("\n") if line.strip()]
    education_list = []
    
    degree_keywords = ["bachelor", "master", "phd", "b.s", "m.s", "b.tech", "m.tech", "b.e", "m.e", "associate", "bba", "mba", "computer science"]
    year_regex = re.compile(r"\b(19\d{2}|20\d{2})\b")

    for line in lines:
        if any(kw in line.lower() for kw in degree_keywords) or "university" in line.lower() or "institute" in line.lower() or "college" in line.lower():
            years = year_regex.findall(line)
            year = years[-1] if years else ""
            education_list.append({
                "degree_or_institution": line,
                "year": year
            })

    if not education_list and lines:
        education_list.append({"degree_or_institution": lines[0], "year": ""})

    return education_list


def parse_resume_heuristics(text: str, filename: str = "") -> Dict[str, Any]:
    """Combine all extraction steps into a rich structured resume dictionary."""
    contact = extract_contact_info(text)
    name = extract_candidate_name(text, filename)
    skills = extract_skills_heuristic(text)
    sections = extract_sections(text)
    experience = extract_experience_timeline(sections.get("experience", ""))
    education = extract_education_entries(sections.get("education", ""))

    summary = sections.get("summary", "").strip()
    if not summary and text:
        # Grab first paragraph as summary
        summary = text.split("\n\n")[0].strip()

    return {
        "name": name,
        "email": contact["email"],
        "phone": contact["phone"],
        "linkedin": contact["linkedin"],
        "github": contact["github"],
        "summary": summary[:600],
        "skills": skills["all_skills"],
        "skills_by_category": {
            "languages": skills["languages"],
            "frameworks": skills["frameworks"],
            "cloud_devops": skills["cloud_devops"],
            "databases_tools": skills["databases_tools"],
            "other": skills["technical_skills"]
        },
        "experience": experience,
        "education": education,
        "raw_text_length": len(text)
    }
