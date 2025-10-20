# Intelligent Constraint Solver Framework (CSP Agent)

This repository provides a competitive and modular **Artificial Intelligence framework** for solving the **Graph Coloring Problem (GCP)** under dynamic, **Partially Observable** environments.  
It is a dual-purpose system: a **development template** and a showcase of high-performance **Constraint Programming** techniques applicable to industrial scheduling and resource allocation.

| Status | 🟢 Fully Functional (Tested on 6+ levels) |
| :--- | :--- |
| **Core Technology** | Constraint Satisfaction Problem (CSP) / Backtracking Search |
| **Optimization Metrics** | Minimize **Reassignments** (Backtracks) and Moves |
| **Maturity Signal** | Structured Logging, Modular API, Persistence, Auditable Trace |

---

## 📘 Table of Contents
1. [🌟 Section 1: Algorithmic Deep Dive (The CSPAgent)]
2. [💼 Section 2: Industry Relevance and Value]
3. [⚙️ Section 3: Framework Architecture & Tooling]
4. [🧠 Section 4: Development & Benchmarking Guide]

---

## 🌟 Section 1: Algorithmic Deep Dive (The CSPAgent)

The core `CSPAgent` is engineered to minimize penalties associated with backtracking by leveraging intelligent search and advanced conflict analysis.

### 1️⃣ Heuristics for Search Space Optimization
The agent employs optimized variable and value ordering to manage the complexity of NP-hard problems:

* **Minimum Remaining Values (MRV):**  
  *Accelerates failure detection* by prioritizing the most constrained variables (nodes with the smallest domains) first.

* **Least Constraining Value (LCV):**  
  *Maximizes future viability* by choosing the value (color) that removes the fewest options from the domains of neighboring, unassigned variables.

---

### 2️⃣ Dependency-Directed Backjumping (Intelligent Conflict Resolution)

The agent replaces inefficient chronological backtracking with a superior conflict-resolution mechanism:

1. **Antecedent Analysis:** Upon encountering a dead end, the system traces the **assignment history** (`self.color_assignment_order`).
2. **Targeted Rollback:** It identifies the **root cause antecedent** (the earliest assignment responsible for the conflict) and executes a precise **backjump** to that node.
3. **Result:** This dramatically reduces unnecessary trial-and-error steps, directly minimizing the highly penalized *reassignment count*—a key differentiator for performance.

---

### 3️⃣ Constraint Propagation

* **AC-3 (Arc Consistency 3):**  
  This technique runs continually to enforce **local consistency**.  
  It eliminates inconsistent domain values across the known graph after every assignment or observation, ensuring the search space is always maximally pruned before the next decision.

---

## 💼 Section 2: Industry Relevance and Value

This project translates abstract AI concepts into quantifiable business value, directly applicable to high-value optimization sectors.

* **Resource Scheduling (Aviation / Manufacturing):**  
  The CSP structure allocates time slots (colors) or machinery to interdependent tasks (nodes), minimizing conflicts and **optimizing utilization**.

* **Time & Cost Minimization:**  
  Success metrics (**low moves / low reassignments**) model the industrial goal of **reducing operational costs**  
  → *Moves = travel cost*, *Reassignments = wasted production time/rework.*

* **Auditable Planning:**  
  Structured logging ensures every planning decision is recorded, creating an **auditable trace** for post-mortem analysis and refinement — vital for mission-critical systems.

---

## ⚙️ Section 3: Framework Architecture & Tooling

The repository is built as an open-source **template** to encourage contribution and benchmarking.

### 🧩 1. Modular Structure

| Component | Path | Function |
| :--- | :--- | :--- |
| **API Contract** | `core/base_agent.py` | Abstract class enforcing `__init__`, `get_move`, `get_color` interface for all agents. |
| **CLI Manager** | `core/runner.py` | Handles **dynamic agent loading**, persistence, and multi-level testing. |
| **Agent Logic** | `agents/` | Directory for all implementations (e.g., `CSPAgent.py`, `TemplateAgent.py`). |
| **Logs/Data** | `runs/` & `.config.json` | **Auditable record** of every move/reassignment. `.config.json` provides agent persistence. |

---

### 🧮 2. Professional Tooling & Traceability

* **Structured Logging:**  
  All detailed step-by-step trace information is stored in timestamped files under **`runs/`**.  
  → Terminal remains clean, while developers can inspect full histories for debugging.

* **Beautified Terminal Output:**  
  Only the executive summary and final coloring map are shown, enhancing readability.

* **Agent Persistence:**  
  The system remembers your last agent run, simplifying iterative testing.

---

### ⚡ 3. Getting Started

Run the full suite and observe the **CSPAgent** in action:

```bash
# 1. Clone the repository
git clone https://github.com/Astro-Phile/Intelligent-CSP-Agent-Dev
cd Intelligent-CSP-Agent-Dev

# 2. Run the default agent across all levels
python core/runner.py

# 3. View the menu and commands
python core/runner.py help

# 4. View detailed logs
cat runs/CSPAgent_level_X.json_LOG.txt
````

---

## 🧠 Section 4: Development & Benchmarking Guide

This section serves as a **hands-on companion** for developers building, testing, or benchmarking their own agents within this framework.

---

### 🏗️ How to Build Your Own Agent

1. **Clone and Set Up**

   ```bash
   git clone https://github.com/Astro-Phile/Intelligent-CSP-Agent-Dev
   cd Intelligent-CSP-Agent-Dev
   ```

2. **Create a New Agent**

   ```bash
   cp agents/TemplateAgent.py agents/MyNewAgent.py
   ```

3. **Implement the Core Contract**

   ```python
   def get_next_move(self, state): ...
   def get_color_for_node(self, node): ...
   ```

4. **Run Your Agent**

   ```bash
   python core/runner.py MyNewAgent
   ```

5. **Resume Automatically**

   ```bash
   python core/runner.py
   ```

   (System uses `.config.json` to persist agent state)

---

### ⚙️ Benchmarking and Performance Tuning

| Metric                | Description                                | Optimization Focus                                      |
| :-------------------- | :----------------------------------------- | :------------------------------------------------------ |
| **Moves (X)**         | Number of transitions between graph nodes. | Optimize `get_next_move()` for shorter traversal paths. |
| **Reassignments (Y)** | Number of color changes due to conflicts.  | Strengthen MRV/LCV heuristics and AC-3 propagation.     |
| **Backtracks**        | Number of rollbacks.                       | Add smarter conflict detection and backjumping.         |

---

### 🧩 Testing Levels & Logs

```bash
# Run all test levels
python core/runner.py

# View logs
cat runs/CSPAgent_level_X.json_LOG.txt
```

Each log includes:

* Assignment sequence
* Propagation actions
* Conflict trace
* Backtrack metrics

This enables **trace-based debugging**, reproducible results, and **fair benchmarking**.

---

### 🏁 Contribution & Benchmark Submission

1. Submit your agent via pull request.
2. Include your **Moves**, **Reassignments**, and **Backtracks** metrics in the PR description.
3. Compare results against `CSPAgent` baseline.
4. Keep your file naming consistent:
   `agents/{YourAgentName}.py`

---

### 📊 Example: Experimental Setup for Reports / Publications

| Experiment             | Parameter                          | Value     |
| :--------------------- | :--------------------------------- | :-------- |
| **Graph Type**         | Sparse Random                      | 200 nodes |
| **Constraint Density** | 0.3 – 0.7                          |           |
| **Evaluation Metric**  | Total Cost = Moves + Reassignments |           |
| **Baseline Agent**     | `CSPAgent`                         |           |

This structured, auditable design guarantees **reproducibility**, **clarity**, and **comparative analysis** — ready for research or enterprise-grade deployment.

---

### 🧭 Closing Note

This framework aims to bridge **academic rigor** and **industrial practicality** — offering a battle-tested architecture for real-world constraint-solving and intelligent planning systems.

> *“Constraint solving is not just about assigning colors — it’s about learning how to reason under pressure.”*


