# Project Status (Handover)

> [!IMPORTANT]
> This file is the **Single Source of Truth** for the current progress. Every agent must read it at startup and update it with every progress.

## 🎯 NEXT ENTRY POINT
- [ ] Greet user according to their preferences

## 1. Current Progress (Snapshot)
- **Timestamp**: 2026-02-16 18:57
- **Status**: Order Limit (#15 / #1442) implemented and refactored. Commits pushed, MRs created.
- **Current Branch**: `feature/#1442-order-limit` (Main) & `feature/#15-order-limit` (Shop)

## 2. Milestones
- [x] Onboarding & Context Load (Completed)
- [x] Setup Refinement & Team Analysis (Completed)
- [x] Audit Ticket #1249 (Completed)
- [x] Optimization of Internal Processes (Standards & Workflows) (Completed)
- [x] Permission System Optimization (Phase 1) (Completed)
- [x] Order Limit Implementation (Shop #15 / Main #1442) (Completed - Testing)

## 3. Todo List
- [x] `LESSONS_LEARNED.md` corrected.
- [x] Order Limit (Shop) - Migration, Model, Config, Validation, Permissions implemented.
- [x] Order Limit (Main) - `App\Models\Order` Hook implemented.

## 4. Context & Decisions
- `STATUS.md` is the Single Source of Truth.
- Knowledge about the team was consolidated in `.agent/knowledge/users/`.
- OrderLimit uses explicit price calculation in validation instead of `price_gross`.
- `OrderLimitConfiguration` now inherits correctly from `OrderLimitDefinition`.
