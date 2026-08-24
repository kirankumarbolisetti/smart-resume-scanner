import json
import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db, ResumeModel, JobDescriptionModel, EvaluationModel
from ..llm.llm_service import llm_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/demo", tags=["Demo Seed"])

SAMPLE_JOBS = [
    {
        "title": "Senior Full-Stack Engineer (Python & React)",
        "company": "Nexus Scale Technologies",
        "department": "Core Platform",
        "min_experience_years": 5,
        "required_skills": ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "REST API", "Git"],
        "nice_to_have_skills": ["Kubernetes", "Redis", "GraphQL", "AWS", "CI/CD"],
        "raw_text": """Position: Senior Full-Stack Engineer (Python & React)
Location: Remote / Hybrid
Company: Nexus Scale Technologies

About the Role:
We are looking for a Senior Full-Stack Engineer to architect, build, and scale our high-throughput enterprise SaaS platform. You will build modular backend services in Python (FastAPI/Django) and modern, responsive frontend interfaces with React and TypeScript.

Key Responsibilities:
- Design, develop, and maintain robust RESTful & GraphQL APIs using Python (FastAPI/PostgreSQL).
- Build state-of-the-art web dashboards in React, TypeScript, and modern styling libraries.
- Optimize database queries, indexing, and connection pools in PostgreSQL and Redis.
- Package and deploy containerized services using Docker and CI/CD pipelines.
- Collaborate with product designers and mentor junior/mid-level engineers.

Prerequisites & Requirements:
- 5+ years of software engineering experience.
- Strong proficiency in Python, FastAPI or Django, and asynchronous programming.
- Advanced proficiency in React, TypeScript, state management, and modern component design.
- Hands-on expertise with PostgreSQL schema design and SQL query optimization.
- Solid understanding of Docker containerization and Git version control workflows.
- Nice to have: Experience with Kubernetes, AWS, Redis caching, and automated testing."""
    },
    {
        "title": "Lead AI / ML & LLM Engineer",
        "company": "Cognitive Frontiers AI",
        "department": "Applied Research",
        "min_experience_years": 4,
        "required_skills": ["Python", "PyTorch", "TensorFlow", "Generative AI", "LLMs", "NLP", "FastAPI", "Docker"],
        "nice_to_have_skills": ["LangChain", "LlamaIndex", "MLOps", "Kubernetes", "Vector Databases", "GCP"],
        "raw_text": """Position: Lead AI / ML & LLM Engineer
Company: Cognitive Frontiers AI
Location: San Francisco, CA / Remote

About the Role:
Join our Applied AI research team to build cutting-edge Generative AI agents, fine-tune open-weight models, and develop production-grade NLP pipelines.

Key Responsibilities:
- Build and fine-tune large language models and multi-modal models using PyTorch and HuggingFace.
- Implement Retrieval-Augmented Generation (RAG) systems with vector databases (Pinecone, Qdrant, Milvus).
- Deploy scalable low-latency model inference APIs using FastAPI, Triton, and Docker.
- Implement evaluation frameworks, guardrails, and automated prompt engineering benchmarks.

Requirements:
- Master's or Ph.D. in Computer Science, Data Science, or related quantitative discipline.
- 4+ years building and deploying Machine Learning & NLP systems in production.
- Deep expertise in PyTorch, Python, Hugging Face Transformers, and modern LLM techniques.
- Demonstrated experience with fine-tuning, embeddings, and RAG architectures."""
    },
    {
        "title": "Cloud DevOps & Platform Engineer",
        "company": "Vanguard Cloud Systems",
        "department": "Infrastructure",
        "min_experience_years": 4,
        "required_skills": ["AWS", "Docker", "Kubernetes", "Terraform", "CI/CD", "Linux", "Python", "Bash"],
        "nice_to_have_skills": ["Prometheus", "Grafana", "Helm", "Ansible", "PostgreSQL", "Go"],
        "raw_text": """Position: Cloud DevOps & Platform Engineer
Company: Vanguard Cloud Systems
Location: New York, NY / Remote

About the Role:
We need a seasoned Cloud DevOps & Infrastructure Engineer to maintain multi-region cloud environments, automate deployment pipelines, and guarantee 99.99% system availability.

Requirements:
- 4+ years experience in DevOps, SRE, or Cloud Platform Engineering.
- Deep hands-on expertise in AWS (EKS, ECS, RDS, IAM, VPC, CloudWatch).
- Strong command of Kubernetes container orchestration, Helm charts, and ingress controllers.
- Infrastructure as Code (IaC) mastery with Terraform.
- Scripting proficiency in Python and Bash for infrastructure automation."""
    }
]

SAMPLE_RESUMES = [
    {
        "filename": "Alex_Chen_Senior_FullStack_Resume.txt",
        "name": "Alex Chen",
        "email": "alex.chen.dev@example.com",
        "phone": "+1 (415) 555-0192",
        "structured_data": {
            "name": "Alex Chen",
            "email": "alex.chen.dev@example.com",
            "phone": "+1 (415) 555-0192",
            "linkedin": "https://linkedin.com/in/alexchen-fullstack",
            "github": "https://github.com/alexchen-dev",
            "summary": "Senior Full-Stack Engineer with 6+ years of experience architecting high-performance web applications and distributed APIs using Python, FastAPI, React, and TypeScript.",
            "skills": ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "Redis", "Git", "REST API", "GraphQL", "AWS", "CI/CD"],
            "skills_by_category": {
                "languages": ["Python", "TypeScript", "JavaScript", "SQL"],
                "frameworks": ["FastAPI", "React", "Node.js", "Express", "TailwindCSS"],
                "cloud_devops": ["Docker", "AWS", "CI/CD", "GitHub Actions"],
                "databases_tools": ["PostgreSQL", "Redis", "Git", "Postman"],
                "other": ["Microservices", "REST API", "System Architecture", "Agile"]
            },
            "experience": [
                {
                    "title": "Senior Software Engineer",
                    "company": "Apex Cloud Platforms",
                    "dates": "Mar 2021 - Present",
                    "description": [
                        "Architected asynchronous microservices in FastAPI serving 15,000 requests/sec with p99 latency under 45ms.",
                        "Re-engineered frontend application using React 18, TypeScript, and modern component design, boosting Lighthouse performance by 40%.",
                        "Configured PostgreSQL database read-replicas and Redis caching layer to handle 10x traffic spikes during product launches."
                    ]
                },
                {
                    "title": "Full-Stack Developer",
                    "company": "Starlight Interactive",
                    "dates": "Jun 2018 - Feb 2021",
                    "description": [
                        "Built customer onboarding dashboards using React and Python backend services.",
                        "Implemented automated CI/CD deployment pipelines using Docker and GitHub Actions."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "B.S. in Computer Science",
                    "institution": "University of California, Berkeley",
                    "year": "2018"
                }
            ]
        },
        "raw_text": """ALEX CHEN
San Francisco, CA | alex.chen.dev@example.com | +1 (415) 555-0192 | linkedin.com/in/alexchen-fullstack | github.com/alexchen-dev

PROFESSIONAL SUMMARY
Senior Full-Stack Software Engineer with 6+ years of experience building resilient distributed backend architectures and responsive user interfaces. Proven track record in Python (FastAPI/Django), React, TypeScript, and PostgreSQL.

CORE SKILLS
- Languages: Python, TypeScript, JavaScript, SQL, HTML5, CSS3
- Frameworks & Libraries: FastAPI, React, Node.js, Express, TailwindCSS, Redux Toolkit
- Databases & Caching: PostgreSQL, Redis, MongoDB
- Cloud & DevOps: Docker, AWS (EC2, S3, RDS), GitHub Actions CI/CD, Linux
- Architecture: RESTful APIs, GraphQL, Microservices, Event-Driven Architecture

WORK EXPERIENCE
Senior Software Engineer | Apex Cloud Platforms | Mar 2021 – Present
- Architected asynchronous microservices in FastAPI serving 15,000 req/sec with p99 latency <45ms.
- Built interactive analytics dashboards with React and TypeScript.
- Optimized relational queries in PostgreSQL reducing query execution time by 55%.
- Implemented Docker containerization and automated end-to-end testing pipelines.

Full-Stack Developer | Starlight Interactive | Jun 2018 – Feb 2021
- Developed user-facing portals in React and REST API endpoints in Python.
- Managed database schemas and migrations in PostgreSQL.
- Collaborated across Agile sprints with product management and UX design teams.

EDUCATION
B.S. in Computer Science | University of California, Berkeley | 2014 – 2018"""
    },
    {
        "filename": "Dr_Sophia_Vance_AI_NLP_Resume.txt",
        "name": "Dr. Sophia Vance",
        "email": "sophia.vance.ai@example.com",
        "phone": "+1 (617) 555-0841",
        "structured_data": {
            "name": "Dr. Sophia Vance",
            "email": "sophia.vance.ai@example.com",
            "phone": "+1 (617) 555-0841",
            "linkedin": "https://linkedin.com/in/sophiavance-ai",
            "github": "https://github.com/sophiavance-ml",
            "summary": "AI Research Scientist and Machine Learning Engineer specializing in Large Language Models, PyTorch, RAG architectures, and NLP optimization.",
            "skills": ["Python", "PyTorch", "TensorFlow", "Generative AI", "LLMs", "NLP", "FastAPI", "Docker", "LangChain", "LlamaIndex", "Vector Databases", "GCP"],
            "skills_by_category": {
                "languages": ["Python", "C++", "SQL", "R"],
                "frameworks": ["PyTorch", "TensorFlow", "Hugging Face", "LangChain", "FastAPI", "LlamaIndex"],
                "cloud_devops": ["Docker", "GCP", "Kubernetes", "MLflow"],
                "databases_tools": ["PostgreSQL", "Milvus", "Pinecone", "Git"],
                "other": ["Large Language Models", "Deep Learning", "NLP", "RAG Systems", "Model Quantization"]
            },
            "experience": [
                {
                    "title": "Lead AI Research Scientist",
                    "company": "NeuralMind Systems",
                    "dates": "Jan 2022 - Present",
                    "description": [
                        "Led team of 6 researchers developing custom LLM fine-tuning pipelines using PyTorch and LoRA.",
                        "Engineered low-latency enterprise RAG platform with FastAPI and vector search indexing over 50M documents.",
                        "Published 4 papers at NeurIPS and ACL on generative model hallucination reduction."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "Ph.D. in Computer Science (Artificial Intelligence)",
                    "institution": "Massachusetts Institute of Technology (MIT)",
                    "year": "2021"
                }
            ]
        },
        "raw_text": """DR. SOPHIA VANCE
Boston, MA | sophia.vance.ai@example.com | +1 (617) 555-0841 | github.com/sophiavance-ml

PROFESSIONAL SUMMARY
Lead AI & NLP Research Engineer with 5+ years of specialized experience in Generative AI, PyTorch, Transformer models, and high-throughput model deployment.

TECHNICAL EXPERTISE
- ML & AI: PyTorch, TensorFlow, Hugging Face, LLMs, NLP, RAG, LangChain, LlamaIndex
- Languages: Python, C++, SQL, R
- Deployment & Infra: FastAPI, Docker, Kubernetes, Triton Inference Server, GCP
- Vector DBs: Pinecone, Milvus, Qdrant, ChromaDB

PROFESSIONAL EXPERIENCE
Lead AI Research Scientist | NeuralMind Systems | Jan 2022 – Present
- Spearheaded development of production LLM agents using PyTorch and parameter-efficient fine-tuning (LoRA/QLoRA).
- Deployed real-time inference microservices with FastAPI and Docker.
- Reduced model inference latency by 60% through 4-bit/8-bit quantization and tensor parallelism.

Machine Learning Engineer | OmniVision Analytics | Aug 2019 – Dec 2021
- Developed NLP classification models and entity extraction systems with PyTorch.
- Created data pipelines processing 2TB daily streaming logs.

EDUCATION
Ph.D. in Computer Science (AI & NLP) | MIT | 2017 – 2021
B.S. in Mathematics and Computer Science | Stanford University | 2013 – 2017"""
    },
    {
        "filename": "Marcus_Brody_DevOps_Resume.txt",
        "name": "Marcus Brody",
        "email": "m.brody.ops@example.com",
        "phone": "+1 (206) 555-0329",
        "structured_data": {
            "name": "Marcus Brody",
            "email": "m.brody.ops@example.com",
            "phone": "+1 (206) 555-0329",
            "linkedin": "https://linkedin.com/in/marcusbrody-cloud",
            "github": "https://github.com/mbrody-infra",
            "summary": "Senior Cloud DevOps Engineer with 7 years of experience in AWS, Kubernetes, Terraform, CI/CD automation, and infrastructure reliability.",
            "skills": ["AWS", "Docker", "Kubernetes", "Terraform", "CI/CD", "Linux", "Python", "Bash", "Prometheus", "Grafana", "Ansible", "Git"],
            "skills_by_category": {
                "languages": ["Python", "Bash", "Go"],
                "frameworks": ["Terraform", "Ansible", "Helm"],
                "cloud_devops": ["AWS", "Kubernetes", "Docker", "Linux", "CI/CD", "GitLab CI"],
                "databases_tools": ["PostgreSQL", "Redis", "Prometheus", "Grafana", "Git"],
                "other": ["Site Reliability", "IaC", "Observability", "Security"]
            },
            "experience": [
                {
                    "title": "Lead DevOps & SRE Engineer",
                    "company": "Vortex Media Cloud",
                    "dates": "May 2020 - Present",
                    "description": [
                        "Maintained 45-node Kubernetes (EKS) clusters across multi-region AWS environments with 99.99% uptime.",
                        "Authored 25+ reusable Terraform modules managing cloud infrastructure.",
                        "Built zero-downtime CI/CD pipelines reducing release cycles from 2 hours to 8 minutes."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "B.S. in Information Systems",
                    "institution": "University of Washington",
                    "year": "2017"
                }
            ]
        },
        "raw_text": """MARCUS BRODY
Seattle, WA | m.brody.ops@example.com | +1 (206) 555-0329 | github.com/mbrody-infra

SUMMARY
Cloud Infrastructure & DevOps Engineer with 7 years of experience in AWS, Kubernetes, Terraform, and high-availability architecture design.

SKILLS
- Cloud & Containers: AWS (EKS, EC2, RDS, VPC), Docker, Kubernetes, Helm
- IaC & Automation: Terraform, Ansible, Python, Bash Scripting
- CI/CD & Tooling: GitLab CI, GitHub Actions, Jenkins, Git
- Monitoring: Prometheus, Grafana, ELK Stack

EXPERIENCE
Lead DevOps Engineer | Vortex Media Cloud | May 2020 – Present
- Architected multi-region AWS EKS clusters hosting 120+ microservices.
- Automated complete AWS infrastructure provisioning via Terraform.
- Implemented robust monitoring and alerting with Prometheus and Grafana.

DevOps Engineer | CloudCraft Solutions | Jul 2017 – Apr 2020
- Built automated Docker container build and test pipelines in Jenkins.
- Administered Linux server fleets and PostgreSQL database backups.

EDUCATION
B.S. in Information Systems | University of Washington | 2013 – 2017"""
    },
    {
        "filename": "Emily_Watson_Frontend_Resume.txt",
        "name": "Emily Watson",
        "email": "emily.watson.design@example.com",
        "phone": "+1 (512) 555-0144",
        "structured_data": {
            "name": "Emily Watson",
            "email": "emily.watson.design@example.com",
            "phone": "+1 (512) 555-0144",
            "linkedin": "https://linkedin.com/in/emilywatson-frontend",
            "github": "https://github.com/emilyw-ui",
            "summary": "Creative Frontend Engineer with 3+ years experience building sleek React web applications, responsive component design systems, and modern UI/UX.",
            "skills": ["React", "JavaScript", "TypeScript", "HTML5", "CSS3", "TailwindCSS", "Figma", "Git", "REST API"],
            "skills_by_category": {
                "languages": ["JavaScript", "TypeScript", "HTML", "CSS"],
                "frameworks": ["React", "Next.js", "Tailwind", "Bootstrap"],
                "cloud_devops": ["Git", "Vercel"],
                "databases_tools": ["Figma", "Postman", "Git"],
                "other": ["UI/UX Design", "Responsive Layouts", "Accessibility"]
            },
            "experience": [
                {
                    "title": "Frontend Developer",
                    "company": "PixelCraft Digital",
                    "dates": "Aug 2021 - Present",
                    "description": [
                        "Crafted responsive UI components using React, TypeScript, and CSS3.",
                        "Collaborated with UX designers to translate Figma mockups into interactive web apps."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "B.A. in Digital Media & Web Design",
                    "institution": "University of Texas at Austin",
                    "year": "2021"
                }
            ]
        },
        "raw_text": """EMILY WATSON
Austin, TX | emily.watson.design@example.com | +1 (512) 555-0144 | github.com/emilyw-ui

SUMMARY
Frontend Developer with 3+ years of experience specializing in React, TypeScript, modern CSS styling, and responsive UI/UX implementation.

SKILLS
- Frontend: React, JavaScript (ES6+), TypeScript, Next.js, HTML5, CSS3, Tailwind CSS
- Design Tools: Figma, Adobe XD
- Version Control & APIs: Git, GitHub, RESTful APIs

EXPERIENCE
Frontend Developer | PixelCraft Digital | Aug 2021 – Present
- Built modern single-page applications in React and TypeScript.
- Created reusable UI design systems and theme configurations.
- Integrated REST API endpoints with frontend state management.

Junior Web Developer | LoneStar Media | Jan 2020 – Jul 2021
- Created responsive landing pages using HTML5, CSS3, and JavaScript.

EDUCATION
B.A. in Digital Media & Web Design | University of Texas at Austin | 2017 – 2021"""
    },
    {
        "filename": "David_Miller_Junior_Dev_Resume.txt",
        "name": "David Miller",
        "email": "david.miller99@example.com",
        "phone": "+1 (312) 555-0188",
        "structured_data": {
            "name": "David Miller",
            "email": "david.miller99@example.com",
            "phone": "+1 (312) 555-0188",
            "linkedin": "https://linkedin.com/in/davidmiller-junior",
            "github": "https://github.com/dmiller-code",
            "summary": "Enthusiastic Junior Software Developer with 1 year experience in Python programming, basic API design, and SQL.",
            "skills": ["Python", "Flask", "SQLite", "Git", "HTML", "CSS"],
            "skills_by_category": {
                "languages": ["Python", "SQL", "HTML", "CSS"],
                "frameworks": ["Flask"],
                "cloud_devops": ["Git"],
                "databases_tools": ["SQLite", "Git"],
                "other": ["Algorithms", "Object-Oriented Programming"]
            },
            "experience": [
                {
                    "title": "Junior Python Developer",
                    "company": "Midwest Software Labs",
                    "dates": "Jun 2023 - Present",
                    "description": [
                        "Assisted in developing internal automation scripts and basic Flask API routes.",
                        "Wrote unit test cases and bug fixes under senior developer mentorship."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "B.S. in Computer Science",
                    "institution": "University of Illinois Chicago",
                    "year": "2023"
                }
            ]
        },
        "raw_text": """DAVID MILLER
Chicago, IL | david.miller99@example.com | +1 (312) 555-0188 | github.com/dmiller-code

SUMMARY
Junior Python Developer eager to contribute backend programming skills and learn scalable software engineering best practices.

SKILLS
- Languages: Python, SQL, HTML, CSS, Basic JavaScript
- Frameworks: Flask, Basic Django
- Databases & Tools: SQLite, Git, GitHub, VS Code

EXPERIENCE
Junior Python Developer | Midwest Software Labs | Jun 2023 – Present
- Built data extraction scripts in Python.
- Maintained REST endpoints using Flask and SQLite.
- Participated in weekly code reviews and sprint planning.

EDUCATION
B.S. in Computer Science | University of Illinois Chicago | 2019 – 2023"""
    },
    {
        "filename": "Sarah_Jenkins_Marketing_Resume.txt",
        "name": "Sarah Jenkins",
        "email": "sarah.j.growth@example.com",
        "phone": "+1 (212) 555-0177",
        "structured_data": {
            "name": "Sarah Jenkins",
            "email": "sarah.j.growth@example.com",
            "phone": "+1 (212) 555-0177",
            "linkedin": "https://linkedin.com/in/sarahjenkins-marketing",
            "github": "",
            "summary": "Senior Growth Marketing Manager with 6+ years driving customer acquisition campaigns, SEO strategies, and content marketing funnels.",
            "skills": ["Digital Marketing", "SEO", "Google Analytics", "Content Strategy", "Social Media", "Email Marketing"],
            "skills_by_category": {
                "languages": [],
                "frameworks": [],
                "cloud_devops": [],
                "databases_tools": ["Google Analytics", "Tableau", "HubSpot"],
                "other": ["SEO", "Growth Marketing", "Content Creation", "Copywriting"]
            },
            "experience": [
                {
                    "title": "Senior Growth Marketing Manager",
                    "company": "BrandWave Digital",
                    "dates": "Jan 2020 - Present",
                    "description": [
                        "Scaled organic search traffic by 180% across B2B SaaS product channels.",
                        "Managed $500k annual digital advertising budget on Google Ads and LinkedIn."
                    ]
                }
            ],
            "education": [
                {
                    "degree": "B.A. in Communications & Marketing",
                    "institution": "New York University (NYU)",
                    "year": "2018"
                }
            ]
        },
        "raw_text": """SARAH JENKINS
New York, NY | sarah.j.growth@example.com | +1 (212) 555-0177 | linkedin.com/in/sarahjenkins-marketing

PROFESSIONAL SUMMARY
Senior Growth Marketer and Content Strategist with 6+ years of experience leading multi-channel acquisition campaigns and customer retention.

CORE COMPETENCIES
- Digital Marketing, SEO, SEM, Content Strategy, Brand Storytelling
- Analytics: Google Analytics 4, Tableau, HubSpot, SEMrush

WORK EXPERIENCE
Senior Growth Marketing Manager | BrandWave Digital | Jan 2020 – Present
- Directed full-funnel marketing campaigns resulting in 40% YoY ARR expansion.
- Led content creation and customer lifecycle email marketing.

EDUCATION
B.A. in Communications & Marketing | New York University | 2014 – 2018"""
    }
]


@router.post("/seed")
async def seed_demo_data(db: Session = Depends(get_db)):
    """Seed the database with rich job descriptions, resumes, and automated evaluations."""
    created_jobs = []
    for job_data in SAMPLE_JOBS:
        existing = db.query(JobDescriptionModel).filter(JobDescriptionModel.title == job_data["title"]).first()
        if not existing:
            job = JobDescriptionModel(
                title=job_data["title"],
                company=job_data["company"],
                department=job_data["department"],
                raw_text=job_data["raw_text"],
                required_skills=json.dumps(job_data["required_skills"]),
                nice_to_have_skills=json.dumps(job_data["nice_to_have_skills"]),
                min_experience_years=job_data["min_experience_years"]
            )
            db.add(job)
            db.commit()
            db.refresh(job)
            created_jobs.append(job)
        else:
            created_jobs.append(existing)

    created_resumes = []
    for res_data in SAMPLE_RESUMES:
        existing = db.query(ResumeModel).filter(ResumeModel.filename == res_data["filename"]).first()
        if not existing:
            resume = ResumeModel(
                filename=res_data["filename"],
                file_type="text/plain",
                file_size=len(res_data["raw_text"].encode("utf-8")),
                raw_text=res_data["raw_text"],
                name=res_data["name"],
                email=res_data["email"],
                phone=res_data["phone"],
                structured_data=json.dumps(res_data["structured_data"])
            )
            db.add(resume)
            db.commit()
            db.refresh(resume)
            created_resumes.append(resume)
        else:
            created_resumes.append(existing)

    # Perform automated initial screening for Job 1 (Senior Full-Stack Engineer)
    primary_job = created_jobs[0]
    eval_count = 0
    for resume in created_resumes:
        eval_result = await llm_service.evaluate_candidate(
            resume_data=json.loads(resume.structured_data),
            raw_resume_text=resume.raw_text,
            job_title=primary_job.title,
            job_description_text=primary_job.raw_text,
            required_skills=json.loads(primary_job.required_skills)
        )

        fit_score = eval_result["fit_score"]
        status = "shortlisted" if fit_score >= 7.5 else ("under_review" if fit_score >= 4.5 else "rejected")

        existing_eval = db.query(EvaluationModel).filter(
            EvaluationModel.resume_id == resume.id,
            EvaluationModel.job_id == primary_job.id
        ).first()

        if not existing_eval:
            eval_record = EvaluationModel(
                resume_id=resume.id,
                job_id=primary_job.id,
                fit_score=fit_score,
                match_percentage=eval_result.get("match_percentage", fit_score * 10),
                status=status,
                verdict=eval_result.get("verdict", "Moderate Fit"),
                justification=eval_result.get("justification", ""),
                breakdown=json.dumps(eval_result.get("breakdown", {})),
                strengths=json.dumps(eval_result.get("strengths", [])),
                gaps=json.dumps(eval_result.get("gaps", [])),
                interview_questions=json.dumps(eval_result.get("interview_questions", [])),
                llm_provider=eval_result.get("llm_provider", "smart-engine")
            )
            db.add(eval_record)
            eval_count += 1

    db.commit()

    return {
        "status": "success",
        "message": "Demo data successfully loaded.",
        "jobs_seeded": len(created_jobs),
        "resumes_seeded": len(created_resumes),
        "evaluations_created": eval_count
    }
