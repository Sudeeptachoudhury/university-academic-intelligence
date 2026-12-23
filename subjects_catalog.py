"""Popular CSE subjects offered as one-click additions on the Profile page.

Subject/topic names for DBMS, OS and Computer Networks intentionally match
bank.py exactly where practice questions exist, so adding them from this
catalog keeps Practice/Exam/Flashcards working for those topics.
"""
from bank import BANK

POPULAR_CSE_SUBJECTS = [
    ("Data Structures & Algorithms", ["Arrays & Strings", "Linked Lists", "Stacks & Queues", "Trees & Graphs", "Sorting & Searching", "Dynamic Programming", "Greedy Algorithms"]),
    ("Object-Oriented Programming", ["Classes & Objects", "Inheritance", "Polymorphism", "Encapsulation & Abstraction", "Exception Handling", "Design Patterns"]),
    ("Database Management Systems", ["Normalization", "Transactions", "SQL Joins", "ER Model", "Indexing", "Query Processing"]),
    ("Operating Systems", ["Process Scheduling", "Deadlocks", "Memory Management", "Process Synchronization", "Virtual Memory", "File Systems"]),
    ("Computer Networks", ["OSI and TCP/IP", "IP Addressing", "Transport Layer", "DNS & HTTP", "Routing Algorithms", "Network Security Basics"]),
    ("Theory of Computation", ["Finite Automata", "Regular Expressions", "Context-Free Grammars", "Pushdown Automata", "Turing Machines", "Decidability & Complexity"]),
    ("Compiler Design", ["Lexical Analysis", "Parsing", "Syntax-Directed Translation", "Intermediate Code Generation", "Code Optimization", "Runtime Environments"]),
    ("Computer Organization & Architecture", ["Number Systems & Boolean Algebra", "CPU Organization", "Instruction Pipelining", "Cache Memory", "I/O Organization", "RISC vs CISC"]),
    ("Discrete Mathematics", ["Set Theory", "Propositional Logic", "Relations & Functions", "Graph Theory", "Combinatorics", "Group Theory"]),
    ("Probability & Statistics", ["Probability Basics", "Random Variables", "Distributions", "Hypothesis Testing", "Regression", "Bayesian Inference"]),
    ("Machine Learning", ["Linear & Logistic Regression", "Decision Trees & Random Forests", "Support Vector Machines", "Clustering", "Neural Networks", "Model Evaluation"]),
    ("Artificial Intelligence", ["Search Algorithms", "Knowledge Representation", "Reasoning & Inference", "Planning", "Natural Language Processing", "Expert Systems"]),
    ("Web Development", ["HTML & CSS", "JavaScript", "React", "REST APIs", "Authentication & Security", "Deployment"]),
    ("Software Engineering", ["SDLC Models", "Requirements Engineering", "Software Design", "Testing", "Agile & Scrum", "Version Control"]),
    ("Cyber Security", ["Cryptography Basics", "Network Security", "Web Application Security", "Malware & Threats", "Access Control", "Security Auditing"]),
    ("Cloud Computing", ["Cloud Service Models", "Virtualization", "Containers & Kubernetes", "AWS Fundamentals", "Serverless Computing", "Cloud Security"]),
    ("Data Science", ["Data Cleaning", "Exploratory Data Analysis", "Data Visualization", "Feature Engineering", "Statistical Modelling", "Big Data Tools"]),
    ("System Design", ["Scalability Basics", "Load Balancing", "Caching", "Database Sharding", "Message Queues", "Microservices"]),
]


def popular_subjects():
    """Catalog payload with practice-question availability per subject/topic."""
    out = []
    for name, topics in POPULAR_CSE_SUBJECTS:
        bank_topics = BANK.get(name, {})
        question_topics = [t for t in topics if t in bank_topics]
        out.append({
            "name": name,
            "topics": topics,
            "question_topics": question_topics,
            "has_questions": bool(question_topics),
        })
    return {"subjects": out}
