from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Physics GuardRail API",
    version="1.0.0",
    description="""
## Physics GuardRail — Deterministic Quantum Feasibility Engine

**Physics GuardRail** is a deterministic, auditable decision engine that evaluates  
whether **quantum computing should be adopted, rejected, or limited to research**  
for a given problem.

This API enforces **hard physical, computational, economic, and temporal constraints**
to prevent premature or unjustified quantum adoption.

---

### 🔍 What this API does
- Accepts **30–100+ constraint-rich inputs** as JSON
- Evaluates **9 independent constraint domains**
- Applies **sequential constraint closure**
- Produces **fully explainable, traceable verdicts**

---

### 🧠 Verdict States
- **NO_GO**  
  Quantum is invalid under current physical or business constraints.

- **RESEARCH_TRACK**  
  Quantum is not production-ready, but is valid for controlled research.

- **STRATEGIC_QUANTUM_SHIFT**  
  Quantum adoption is technically and economically justified.

---

### 🏗️ Designed for
- QSaaS platforms
- CTO / CIO decision systems
- Research governance & funding review
- Policy, compliance, and audit workflows

---

⚠️ **This system does not recommend optimism.  
It enforces feasibility.**
""",
    docs_url="/docs",
    redoc_url="/reference",
    openapi_url="/openapi.json",
)

app.include_router(router)
