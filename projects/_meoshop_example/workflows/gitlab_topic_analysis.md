---
description: Systematic analysis of a cohesive topic in GitLab with implementation planning.
---

# Workflow: Topic Analysis & Implementation Planning

This workflow enables a structured analysis of all tickets related to a specific topic (e.g., customer, feature, epic) in GitLab and creates a comprehensive implementation plan.

## Prerequisites

- GitLab Integration Skill loaded
- Topic/Search term known (e.g., "TÜV", "Pronova", "Reporting")
- Optional: Master ticket ID known

## Steps

### 1. Identify Tickets

Search for all relevant tickets regarding the topic:

```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issues "<SearchTerm>"
```

**Example**:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issues "TÜV"
```

**Document Results**: Note the number of tickets found.

---

### 2. Identify/Create Master Ticket

**Option A**: Master ticket already exists
- Note the ticket ID (e.g., #1225)

**Option B**: Create master ticket
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py create_issue "Master Ticket <Topic>" "Overview of all <Topic>-related requirements"
```

---

### 3. Perform Detailed Analysis

Retrieve details for each critical/important ticket:

```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py get_issue <iid>
```

**Focus**:
- Acceptance criteria
- Dependencies (linked tickets)
- Status (open, Testing, On Hold)
- Priority (labels)
- Open questions/missing specifications

---

### 4. Create Implementation Plan

Create a structured plan according to the following **standard template**:

#### Template Structure (see "Template" section below)

**Filename**: `docs/plans/YYYY-MM-DD_<topic>-requirements-analysis.md`

**Content**:
1. Overview (number of tickets, scope)
2. User Review Required (critical points, missing info)
3. Categorization by Priority
4. Core Functionalities & Dependencies
5. Identified Gaps & Contradictions
6. Phase-based Implementation Plan
7. Overall Overview by Status
8. Recommended Immediate Actions

---

### 5. Link Tickets

Link all analyzed tickets with the master ticket:

**Individually**:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py link_issues <ticket_iid> <master_ticket_iid>
```

**Batch** (recommended for >10 tickets):
Create a Bash script:

```bash
#!/bin/bash
TICKETS=(1234 1235 1236 ...)  # All ticket IIDs
TARGET="<master_ticket_iid>"

for ticket in "${TICKETS[@]}"; do
    python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py link_issues "$ticket" "$TARGET"
done
```

---

### 6. Finalize Documentation

- [ ] Copy Implementation Plan to `docs/plans/`
- [ ] Create Walkthrough (optional)
- [ ] Commit changes:

```bash
# Main Project
git add docs/plans/YYYY-MM-DD_<topic>-requirements-analysis.md
git commit -m "docs(<topic>): add comprehensive requirements analysis

- Analyzed X <topic>-related GitLab tickets
- Categorized by priority
- Identified dependencies and blockers
- Created Y-phase implementation plan
- Linked all tickets to #<master_ticket_iid>" --author="Masri <masri@aureon.de>"
```

---

## Template: Implementation Plan

Use this standard template for each implementation plan:

```markdown
# <Topic>: Requirements Analysis & Implementation Plan

## Overview

The <Topic> system comprises **X open tickets** in GitLab. This analysis identifies core functionalities, dependencies, and a prioritized implementation plan.

## User Review Required

> [!IMPORTANT]
> **Critical Point 1**: Description

> [!WARNING]
> **Missing Specifications**: Description

---

## <Topic> Tickets: Categorization

### 🔴 Prio Blocker (X Tickets)
- **#XXXX** - Title

### 🟠 Prio Critical (X Tickets)
- **#XXXX** - Title

### 🟡 Prio Normal (X Tickets)
- **#XXXX** - Title

### 🟢 Prio Low (X Tickets)
- **#XXXX** - Title

### ⚪ Other (X Tickets)
- **#XXXX** - Title

---

## Core Functionalities & Dependencies

### 1. <Functional Area 1>

#### #XXXX - <Ticket Title>
**Status**: <Status>  
**Prio**: <Priority>  
**Dependencies**: 
- ✅ #YYYY - <Title> (completed)
- ⏳ #ZZZZ - <Title> (open)

**Description**: Short summary

**Acceptance Criteria**:
- Criterion 1
- Criterion 2

**Impact**: Why is this ticket important?

---

### 2. <Functional Area 2>

[Repeat structure as above]

---

## Identified Gaps & Contradictions

### 🔴 Critical Gaps

1. **#XXXX - <Title>**: Description of the gap
2. **#YYYY - <Title>**: Description of the gap

### 🟡 Missing Specifications

1. **#XXXX - <Title>**: What is missing
2. **#YYYY - <Title>**: What is missing

### 🟢 Open Questions

1. ❌ "Question from ticket" - unresolved
2. ❌ "Further question" - unresolved

---

## Implementation Plan

### Phase 1: <Phase Name> (<Functional Area>)
**Goal**: Short description of the goal

1. **#XXXX** - <Title> ✅ (Status)
2. **#YYYY** - <Title>
3. **#ZZZZ** - <Title>

**Estimated Duration**: X-Y weeks

---

### Phase 2: <Phase Name>
[Repeat structure]

---

## Overall Overview: Tickets by Status

### ✅ Testing (X Tickets)
- #XXXX, #YYYY, #ZZZZ

### 🔨 Doing (X Tickets)
- #XXXX, #YYYY

### ⏸️ On Hold (X Tickets)
- #XXXX, #YYYY

### 📋 Open (X Tickets)
- All others

---

## Recommended Immediate Actions

1. **#XXXX - <Title>**: Action - **BLOCKER!**
2. **#YYYY - <Title>**: Action
3. **#ZZZZ - <Title>**: Action

---

## Verification Plan

### Automated Tests
Description of automated tests (if applicable)

### Manual Verification

1. **Check overview**: Ben checks categorization
2. **Validate dependencies**: Ben confirms dependencies
3. **Review implementation plan**: Ben provides feedback
4. **Gaps & contradictions**: Ben confirms/complements
```

---

## Checklist

Use this checklist for every topic analysis:

- [ ] GitLab Integration Skill loaded
- [ ] All tickets for the topic identified (Count: ___)
- [ ] Master ticket identified/created (#___)
- [ ] Detailed analysis performed for critical tickets
- [ ] Dependencies documented
- [ ] Gaps & contradictions identified
- [ ] Implementation plan created according to template
- [ ] Plan copied to `docs/plans/`
- [ ] All tickets linked with master ticket (___/___ successful)
- [ ] Changes committed
- [ ] Walkthrough created (optional)

---

## Example Application

**Topic**: TÜV Ordering System  
**Search Term**: "TÜV"  
**Result**: 34 tickets  
**Master Ticket**: #1225  
**Linked**: 32/33 tickets  
**Phases**: 7  
**Duration**: 20-30 weeks  

**Reference**: [`docs/plans/2026-02-06_tuev-requirements-analysis.md`](file:///var/www/html/meoshop/docs/plans/2026-02-06_tuev-requirements-analysis.md)

---

## Tips & Best Practices

### Prioritization
- **Blocker**: Prevents production/Go-Live
- **Critical**: Fundamental for core functionality
- **Normal**: Important, but not blocking
- **Low**: Nice-to-have

### Phase Planning
- Phase 1: Always foundations/basic functionality
- Phase 2-N: Group by logical dependencies
- Last Phase: Fine-tuning & Nice-to-have features

### Time Estimation
- S (Small): 1-2 days
- M (Medium): 3-5 days
- L (Large): 1-2 weeks
- XL (Extra Large): 2-4 weeks

### Mark Dependencies
- ✅ Completed
- ⏳ In Progress/Open
- ⚠️ Must be implemented in parallel
- 🔴 Blocker

---

## Extensions

If you gain new insights from a topic analysis, update:
- This workflow (new steps)
- The template (new sections)
- The best practices
