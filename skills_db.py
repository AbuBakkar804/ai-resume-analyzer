"""
Skill database. Technical skills are mostly language-agnostic (written in
English even in non-English resumes). Section headers are multilingual.
"""

SKILLS_DB = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "c",
        "go", "golang", "rust", "ruby", "php", "swift", "kotlin", "scala",
        "r", "matlab", "perl", "dart", "objective-c", "bash", "shell",
    ],
    "web_frontend": [
        "react", "react native", "angular", "vue", "vue.js", "svelte",
        "next.js", "nuxt", "html", "css", "sass", "tailwind", "bootstrap",
        "redux", "jquery", "webpack", "vite",
    ],
    "web_backend": [
        "node.js", "node", "express", "django", "flask", "fastapi",
        "spring", "spring boot", "laravel", "rails", "asp.net", "nestjs",
        ".net", "graphql", "rest api", "grpc",
    ],
    "databases": [
        "sql", "mysql", "postgresql", "postgres", "mongodb", "redis",
        "sqlite", "oracle", "cassandra", "dynamodb", "firebase",
        "elasticsearch", "mariadb", "supabase",
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
        "k8s", "terraform", "jenkins", "ci/cd", "github actions",
        "ansible", "nginx", "cloudflare", "lambda", "ec2", "s3",
    ],
    "data_ml": [
        "machine learning", "deep learning", "nlp", "computer vision",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
        "pandas", "numpy", "opencv", "spacy", "hugging face", "llm",
        "data analysis", "data science", "tableau", "power bi",
    ],
    "mobile": [
        "android", "ios", "flutter", "react native", "swiftui",
        "jetpack compose", "xamarin", "ionic",
    ],
    "tools": [
        "git", "github", "gitlab", "jira", "figma", "postman", "linux",
        "agile", "scrum", "rest", "microservices", "websocket",
    ],
    "soft_skills": [
        "leadership", "communication", "teamwork", "problem solving",
        "project management", "time management", "critical thinking",
        "collaboration", "adaptability",
    ],
}

# Flatten into one lookup list, longest first so "react native" beats "react"
ALL_SKILLS = sorted(
    {skill for skills in SKILLS_DB.values() for skill in skills},
    key=len,
    reverse=True,
)

# Multilingual section headers -> normalized section name
SECTION_HEADERS = {
    "experience": [
        "experience", "work experience", "employment", "exp\u00e9rience",
        "erfahrung", "berufserfahrung", "experiencia", "esperienza",
        "\u062a\u062c\u0631\u0628\u0629", "\u062e\u0628\u0631\u0629",
        "\u7ecf\u9a8c", "\u5de5\u4f5c\u7ecf\u5386", "\u7d4c\u9a13",
        "\u043e\u043f\u044b\u0442", "\u0905\u0928\u0941\u092d\u0935",
    ],
    "education": [
        "education", "academic", "qualification", "\u00e9ducation", "formation",
        "ausbildung", "bildung", "educaci\u00f3n", "formazione",
        "\u062a\u0639\u0644\u064a\u0645", "\u6559\u80b2", "\u5b66\u5386",
        "\u5b66\u6b74", "\u043e\u0431\u0440\u0430\u0437\u043e\u0432\u0430\u043d\u0438\u0435",
        "\u0936\u093f\u0915\u094d\u0937\u093e",
    ],
    "skills": [
        "skills", "competencies", "expertise", "comp\u00e9tences",
        "f\u00e4higkeiten", "kenntnisse", "habilidades", "competenze",
        "\u0645\u0647\u0627\u0631\u0627\u062a", "\u6280\u80fd",
        "\u30b9\u30ad\u30eb", "\u043d\u0430\u0432\u044b\u043a\u0438",
        "\u0915\u094c\u0936\u0932",
    ],
    "projects": [
        "projects", "projets", "projekte", "proyectos", "progetti",
        "\u0645\u0634\u0627\u0631\u064a\u0639", "\u9879\u76ee",
        "\u30d7\u30ed\u30b8\u30a7\u30af\u30c8",
        "\u043f\u0440\u043e\u0435\u043a\u0442\u044b",
        "\u092a\u0930\u093f\u092f\u094b\u091c\u0928\u093e\u090f\u0902",
    ],
}
