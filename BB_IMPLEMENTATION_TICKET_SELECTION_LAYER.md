# BB Implementation Ticket: Post-Ranking Selection Layer (parse -> retrieve -> rank -> select -> format)

## Objective
Add an additive, query-mode-aware `selection.py` stage to reduce same-family sibling spam while preserving useful clustering for narrow queries.

## Scope constraints
- No interface drift for existing pipeline entrypoints.
- No archive-core refactor.
- No semantic search expansion in this pass.
- Keep changes minimal and additive.
- Selection layer runs **after rank** and **before format** only.

## Target pipeline
1. parse
2. retrieve
3. rank
4. **select (new)**
5. format

## New file
- `selection.py`

## Required responsibilities in `selection.py`
1. Detect broad vs narrow query mode.
2. Derive stable family key from source/conversation stem.
3. Group ranked items by family.
4. Select one best conversation representative per family.
5. Select one best episode representative per family.
6. Enforce family saturation caps in broad-query mode only.
7. Allow tighter sibling clustering in narrow-query mode.
8. Return selected items only; formatter consumes this reduced set.

## Suggested API (minimal)
```python
@dataclass
class SelectionConfig:
    broad_family_cap: int = 2
    narrow_family_cap: int = 4
    top_n: int = 10


def detect_query_mode(query: str) -> str:  # "broad" | "narrow"
    ...


def family_key(item) -> str:
    ...


def select_results(query: str, ranked_items: list, cfg: SelectionConfig) -> list:
    ...
```

## Selection policy

### Broad queries
- Conversation-first strategy:
  1) best conversation representative for family
  2) one strong episode representative for same family
  3) move to next distinct family
- Cap same-family saturation aggressively.
- Prioritize diversity across families in top-N.

### Narrow/specific queries
- Looser caps.
- Allow siblings when specificity indicates user intent requires local cluster context.

## Heuristic guidance

### Broad-mode indicators
- Short, generic intent (e.g., "book series", "galaxy search upgrades").
- Fewer constraining entities/qualifiers.
- No explicit episode/chapter/time slice anchors.

### Narrow-mode indicators
- High specificity (IDs, exact titles, versions, episode markers, quoted phrases).
- Requests that imply tight local context.

Use lightweight heuristics only (no new external model calls).

## Integration points
- Insert `select_results(...)` in existing retrieval path after ranking output and before formatter input.
- Keep formatter contract unchanged except selected-set source.
- Update GUI broad-query display grouping to:
  - Top Conversations
  - Top Episodes

## Tests to add/update
1. `test_detect_query_mode_broad`
2. `test_detect_query_mode_narrow`
3. `test_family_key_stability`
4. `test_broad_mode_limits_same_family_saturation`
5. `test_broad_mode_prefers_conversation_then_episode`
6. `test_narrow_mode_allows_tighter_clustering`
7. `test_formatter_receives_selected_subset_only`
8. `test_no_interface_drift_existing_entrypoints`

## Validation
- Keep `benchmark_harness.py` green.
- Compare before/after top-10 for diversity reduction on:
  - book series
  - active memory for local AI
  - galaxy search upgrades
- Confirm visible reduction in repeated siblings for broad queries.

## Rollout checklist
- [ ] add `selection.py`
- [ ] wire rank -> select -> format
- [ ] add tests
- [ ] run benchmark harness
- [ ] capture before/after snapshots for top-10 diversity
- [ ] verify no regression in existing contracts

## Risks
- Over-aggressive caps may hide useful same-family context.
- Weak family-key derivation may split/merge families incorrectly.
- Broad/narrow misclassification can reduce relevance.

## Rollback
- Revert selection integration commit only.
- Preserve ranking and formatting behavior as pre-pass fallback.
