import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RESUMES_DIR = BASE_DIR / "resumes"
JOBS_DIR = BASE_DIR / "jobs"
RESUMES_DIR.mkdir(parents=True, exist_ok=True)
JOBS_DIR.mkdir(parents=True, exist_ok=True)

# 1. Senior Fullstack Resume
(RESUMES_DIR / "Alex_Chen_Senior_FullStack.txt").write_text("""ALEX CHEN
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

EDUCATION
B.S. in Computer Science | University of California, Berkeley | 2014 – 2018
""", encoding="utf-8")

# 2. AI / ML Resume
(RESUMES_DIR / "Dr_Sophia_Vance_AI_Engineer.txt").write_text("""DR. SOPHIA VANCE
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
B.S. in Mathematics and Computer Science | Stanford University | 2013 – 2017
""", encoding="utf-8")

# 3. DevOps Resume
(RESUMES_DIR / "Marcus_Brody_Cloud_DevOps.txt").write_text("""MARCUS BRODY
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

EDUCATION
B.S. in Information Systems | University of Washington | 2013 – 2017
""", encoding="utf-8")

# Sample Job 1
(JOBS_DIR / "Senior_FullStack_Engineer.txt").write_text("""Position: Senior Full-Stack Engineer (Python & React)
Location: Remote / Hybrid
Company: Nexus Scale Technologies

About the Role:
We are looking for a Senior Full-Stack Engineer to architect, build, and scale our high-throughput enterprise SaaS platform. You will build modular backend services in Python (FastAPI/Django) and modern, responsive frontend interfaces with React and TypeScript.

Key Responsibilities:
- Design, develop, and maintain robust RESTful & GraphQL APIs using Python (FastAPI/PostgreSQL).
- Build state-of-the-art web dashboards in React, TypeScript, and modern styling libraries.
- Optimize database queries, indexing, and connection pools in PostgreSQL and Redis.
- Package and deploy containerized services using Docker and CI/CD pipelines.

Requirements:
- 5+ years of software engineering experience.
- Strong proficiency in Python, FastAPI or Django.
- Advanced proficiency in React, TypeScript, and state management.
- Hands-on expertise with PostgreSQL schema design.
- Solid understanding of Docker containerization and Git.
""", encoding="utf-8")

print("Created sample resumes and job files.")
