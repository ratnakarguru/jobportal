
import re

COMMON_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript",
    "C++", "C#", "PHP", "HTML", "CSS",
    "Bootstrap", "Tailwind CSS", "React",
    "Angular", "Vue.js", "Node.js", "Express.js",
    "FastAPI", "Django", "Flask", "Spring Boot",
    "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "SQLite", "Redis", "Git", "GitHub", "Docker",
    "Kubernetes", "Linux", "AWS", "Azure",
    "Firebase", "Cloudflare", "REST API",
    "Machine Learning", "Deep Learning",
    "TensorFlow", "PyTorch", "Pandas", "NumPy",
    "Power BI", "Excel"
]

SKILL_PATTERNS = [
    (
        skill,
        re.compile(
            rf"(?<!\w){re.escape(skill)}(?!\w)",
            re.IGNORECASE
        )
    )
    for skill in COMMON_SKILLS
]


def parse_resume_text(text: str):
    text = text[:30000]

    email = re.search(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        text
    )

    phone = re.search(
        r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
        text
    )

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    skills = [
        skill
        for skill, pattern in SKILL_PATTERNS
        if pattern.search(text)
    ]

    return {
        "name": lines[0] if lines else None,
        "email": email.group(0) if email else None,
        "phone": phone.group(0) if phone else None,
        "skills": skills,
        "education": [],
        "experience": []
    }
