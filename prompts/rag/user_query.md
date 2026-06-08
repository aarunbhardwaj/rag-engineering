# RAG User Query Template — v1.0.0

{% if history %}
## Conversation history
{{ history }}

{% endif %}
## Context documents

{{ context }}

---

**Question:** {{ query }}

**Answer** (cite [N] for each claim):
