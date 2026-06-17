# <Topic>: Requirements Analysis & Implementation Plan

## Overview

The <Topic> system comprises **X open tickets** in GitLab. This analysis identifies core functionalities, dependencies, and a prioritized implementation plan.

## User Review Required

> [!IMPORTANT]
> **Critical Point 1**: Description of the critical point requiring a user decision.

> [!WARNING]
> **Missing Specifications**: Description of missing information that must be clarified before implementation.

---

## <Topic> Tickets: Categorization

### 🔴 Prio Blocker (X Tickets)
- **#XXXX** - Ticket Title

### 🟠 Prio Critical (X Tickets)
- **#XXXX** - Ticket Title
- **#YYYY** - Ticket Title

### 🟡 Prio Normal (X Tickets)
- **#XXXX** - Ticket Title
- **#YYYY** - Ticket Title

### 🟢 Prio Low (X Tickets)
- **#XXXX** - Ticket Title

### ⚪ Other (X Tickets)
- **#XXXX** - Ticket Title (Status/Special notes)

---

## Core Functionalities & Dependencies

### 1. <Functional Area 1> (e.g., "Product Configuration", "Export & Logistics")

#### #XXXX - <Ticket Title>
**Status**: <Open/Testing/Doing/On Hold>  
**Prio**: <Blocker/Critical/Normal/Low>  
**Dependencies**: 
- ✅ #YYYY - <Title> (completed)
- ⏳ #ZZZZ - <Title> (open)
- ⚠️ #AAAA - <Title> (must be implemented in parallel)

**Description**: Short summary of the functionality (1-2 sentences)

**Acceptance Criteria**:
- Criterion 1
- Criterion 2
- Criterion 3

**Impact**: Why is this ticket important? What does it block?

---

#### #YYYY - <Other ticket in same functional area>
[Repeat structure as above]

---

### 2. <Functional Area 2>

[Repeat structure of Functional Area 1]

---

## Identified Gaps & Contradictions

### 🔴 Critical Gaps

1. **#XXXX - <Title>**: Description of the gap - e.g., "XML requirements from partner X are completely missing"
2. **#YYYY - <Title>**: Description of the gap

### 🟡 Missing Specifications

1. **#XXXX - <Title>**: What is missing - e.g., "No acceptance criteria defined"
2. **#YYYY - <Title>**: What is missing

### 🟢 Open Questions from Tickets

1. ❌ "Quote from ticket description" - unresolved
2. ❌ "Further open question" - unresolved
3. ✅ "Resolved question" - resolved in #ZZZZ

---

## Implementation Plan

### Phase 1: <Phase Name> (<Functional Area>)
**Goal**: Short description of the phase goal

1. **#XXXX** - <Title> ✅ (Testing)
2. **#YYYY** - <Title>
3. **#ZZZZ** - <Title>

**Estimated Duration**: X-Y weeks

---

### Phase 2: <Phase Name>
**Goal**: Description

1. **#XXXX** - <Title>
2. **#YYYY** - <Title>

**Estimated Duration**: X-Y weeks

---

### Phase 3: <Phase Name>
[Repeat structure]

---

## Overall Overview: Tickets by Status

### ✅ Testing (X Tickets)
- #XXXX, #YYYY, #ZZZZ

### 🔨 Doing (X Tickets)
- #XXXX, #YYYY

### ⏸️ On Hold (X Tickets)
- #XXXX, #YYYY, #ZZZZ

### 📋 Open (X Tickets)
- All others

---

## Recommended Immediate Actions

1. **#XXXX - <Title>**: Concrete action - **BLOCKER!**
2. **#YYYY - <Title>**: Concrete action
3. **#ZZZZ - <Title>**: Concrete action
4. **Master Ticket**: Outsource open points into separate tickets

---

## Proposed Changes

### <Component/Area> (if technical changes are required)

#### [MODIFY/NEW/DELETE] `filename`

Description of planned changes (if relevant for the analysis)

---

## Verification Plan

### Automated Tests
Description of automated tests (if applicable, otherwise: "No automated tests required - this is an analysis task.")

### Manual Verification

1. **Check overview**: Ben checks the categorization and prioritization of the X tickets
2. **Validate dependencies**: Ben confirms identified dependencies
3. **Review implementation plan**: Ben provides feedback on the proposed phase plan
4. **Gaps & contradictions**: Ben confirms identified problems and complements if necessary
5. **GitLab linking**: After implementation, link all tickets with the master ticket
