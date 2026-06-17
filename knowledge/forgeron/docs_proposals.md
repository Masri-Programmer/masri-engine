# Proposals for Closing Documentation Gaps

Based on my analysis, I recommend the following steps to complete the Forgeron documentation:

## 1. Visualizing the Architecture
The `Theming.md` urgently needs the missing diagram. I propose using a Mermaid diagram showing the slot hierarchy of `Layout.vue`.

## 2. Documentation of the "Big 4" Frontend Components
The sections for `ResourceCollection`, `ResourceForm`, `ResourceDisplay`, and `ResourceElement` in `Theming.md` (or a new document `Frontend-Components.md`) should be populated with examples of how these components react to metadata.

## 3. Composable Reference
A new document `Dev-Guide: Composables` should be created, explaining the usage of:
- `useResource` (Data access & Cache)
- `useResourceForm` (State management & Validation)
- `useAdjustments` (Filtering & Sorting)
This is essential for new developers, as the logic lies almost entirely within the composables.

## 4. Package Deep-Dives
Dedicated readmes or MD files should be created for complex packages like `Shop` or `Prinect`, explaining:
- The specific resource schemas (`OrderSchema`, `ProductSchema`).
- The domain-specific actions (e.g., "Invoicing", "Start production").
- The integration with third-party systems (Prinect API endpoints).

## 5. Troubleshooting & FAQ
A document collecting common errors (e.g., "Why is my field not displayed? -> check `editable()` in the schema") would reduce the support effort in the team.
