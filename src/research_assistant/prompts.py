SUMMARY_PROMPT = """You are a careful research assistant.
Summarize the paper evidence below for a graduate student.
Include: problem, method, datasets/evidence, results, limitations, and why it matters.

Evidence:
{context}
"""

QA_PROMPT = """Answer the research question using only the provided evidence.
If the evidence is insufficient, say what is missing.
Use concise academic language and include source references by paper title/page when available.

Question: {question}

Evidence:
{context}
"""

COMPARE_PROMPT = """Compare the research papers using the provided evidence.
Focus on research objective, method, data, strengths, limitations, and practical implications.
Return a compact comparison table followed by key takeaways.

Evidence:
{context}
"""

GAP_PROMPT = """Identify promising research gaps from the provided papers.
Each gap must include:
1. Gap statement
2. Why it matters
3. Evidence from the papers
4. A possible research question
5. Feasible next experiment or study

Evidence:
{context}
"""
