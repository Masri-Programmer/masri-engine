# Forgeron Documentation Gap Analysis

This document identifies missing, incomplete, or outdated parts of the Forgeron documentation.

## 1. Explicit Gaps (found in existing docs)
- **`Theming.md`**:
    - Missing graphic for Layout/Structure hierarchy (TODO: "HIER GRAFIK EINFÜGEN DAS VERSTEHT KEIN SCHWEIN SO").
    - Empty sections for `ResourceCollection`, `ResourceForm`, `ResourceDisplay`, and `ResourceElement`.
- **`concepts/Authorization.md`**:
    - Mentions a "Log::warning" for missing permissions. A troubleshooting guide for this scenario is missing.
- **`backend/Architecture.md`**:
    - Mention of "Schemas (Context)" is present, but a reference of available context areas in the standard distribution is missing.

## 2. Structural Gaps
- **Package Reference**: No overview or deep-dive for individual domain packages (`shop`, `logistics`, `payment`, `prinect`).
- **Internal APIs**: Documentation for core composables (`useResource`, `useResourceForm`, `useAdjustments`) is only in the code comments, not in the MD files.
- **Testing**: No documentation on how to test Forgeron resources (Unit/Feature/Browser tests).
- **Deployment & Scaling**: No info on deployment specific to the SQLite proxy for modules.

## 3. Recommended New Documents
- **`packages/Overview.md`**: A map of all 17+ packages and their responsibilities.
- **`frontend/Composables.md`**: Detailed reference of the logic layer in Vue.
- **`integrations/Prinect.md`**: Specifics on how MEO-Shop integrates with the Prinect workflow.
- **`dev/Troubleshooting.md`**: Common pitfalls (Permission denied, attribute not showing, etc.).
