# Graphify Workflow - Updating Knowledge Graph After Commits

## Overview
This document explains how to maintain the knowledge graph (`graphify-out/`) after making code changes.

## Quick Commands

### Full Rebuild (after major changes)
```bash
cd /home/mateo/url_shortener
/home/mateo/.local/bin/graphify /home/mateo/url_shortener --code-only --force
```

### Incremental Update (after small changes)
```bash
cd /home/mateo/url_shortener
/home/mateo/.local/bin/graphify /home/mateo/url_shortener --code-only --update
```

### Just Re-cluster (after adding labels)
```bash
cd /home/mateo/url_shortener
/home/mateo/.local/bin/graphify /home/mateo/url_shortener --cluster-only
```

## Recommended Workflow

### After Each Commit
1. Run incremental update:
   ```bash
   graphify /home/mateo/url_shortener --code-only --update
   ```

2. If new communities appear or structure changes significantly:
   ```bash
   graphify /home/mateo/url_shortener --code-only --force
   ```

3. Regenerate report with labels:
   ```bash
   graphify /home/mateo/url_shortener --cluster-only
   ```

### Post-Commit Hook (Automatic)
Add to `.git/hooks/post-commit`:
```bash
#!/bin/bash
cd /home/mateo/url_shortener
/home/mateo/.local/bin/graphify /home/mateo/url_shortener --code-only --update > /dev/null 2>&1 &
```

Make executable:
```bash
chmod +x .git/hooks/post-commit
```

## Handling New Documentation Files

When you add new `.md` files (ADRs, docs), graphify will detect them as "docs" requiring semantic extraction. Options:

1. **Ignore them** (code-only):
   ```bash
   graphify /home/mateo/url_shortener --code-only --update
   ```

2. **Extract with LLM** (requires API key):
   ```bash
   export GEMINI_API_KEY=your_key
   graphify /home/mateo/url_shortener --update
   ```

3. **Move docs to separate folder** excluded from graphify:
   ```bash
   # graphify respects .gitignore and .graphifyignore
   echo "docs/" >> .graphifyignore
   ```

## Label Management

Community labels are stored in `graphify-out/.graphify_labels.json`. To update labels:

1. Edit the labels file:
   ```json
   {
     "0": "API Layer & Data Models",
     "1": "Test Suite",
     "2": "Application Core",
     ...
   }
   ```

2. Regenerate graph with labels:
   ```bash
   python3 -c "
   import json
   from pathlib import Path
   from graphify.build import build_from_json
   from graphify.export import to_json

   extraction = json.loads(Path('graphify-out/.graphify_extract.json').read_text())
   analysis = json.loads(Path('graphify-out/.graphify_analysis.json').read_text())
   labels = json.loads(Path('graphify-out/.graphify_labels.json').read_text())
   labels = {int(k): v for k, v in labels.items()}
   communities = {int(k): v for k, v in analysis['communities'].items()}

   INPUT_PATH = Path('graphify-out/.graphify_root').read_text().strip()
   G = build_from_json(extraction, root=INPUT_PATH, directed=False)
   to_json(G, communities, 'graphify-out/graph.json', community_labels=labels)
   print('Graph updated with labels')
   "
   ```

## Graph Querying

Explore the graph interactively:
```bash
# Natural language query
graphify query "How does URL shortening work?"

# Trace path between concepts
graphify path "URLMapping" "create_short_url"

# Explain a concept
graphify explain "RateLimiter"
```

## Output Files

| File | Purpose |
|------|---------|
| `graph.json` | Raw graph data (nodes, edges, communities) |
| `GRAPH_REPORT.md` | Human-readable analysis report |
| `.graphify_analysis.json` | Communities, cohesion, god nodes, surprises |
| `.graphify_labels.json` | Community ID → label mapping |
| `graph.html` | Interactive visualization (run `graphify export html`) |

## Troubleshooting

### "Graph is empty" error
```bash
# Force full rebuild
graphify /home/mateo/url_shortener --code-only --force
```

### "Refused to shrink graph" error
```bash
# Intentional shrink (files deleted)
graphify /home/mateo/url_shortener --code-only --force
```

### Cache issues
```bash
# Clear cache and rebuild
rm -rf graphify-out/cache
graphify /home/mateo/url_shortener --code-only --force
```

### Semantic extraction failures
```bash
# Use code-only mode
graphify /home/mateo/url_shortener --code-only --update
```

## Best Practices

1. **Run --update after every commit** - keeps graph current with minimal cost
2. **Run --force weekly** - catches any cache drift
3. **Update labels when communities change** - maintains human readability
4. **Commit graphify-out/ selectively** - commit GRAPH_REPORT.md, gitignore graph.json
5. **Use --code-only for code-only projects** - no API key needed, faster

## Integration with CI/CD

Add to your CI pipeline:
```yaml
# .github/workflows/graph.yml
name: Update Knowledge Graph
on:
  push:
    branches: [main]
jobs:
  update-graph:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv tool install graphifyy
      - run: graphify . --code-only --update
      - uses: actions/upload-artifact@v4
        with:
          name: graph-report
          path: graphify-out/GRAPH_REPORT.md
```

---

*Generated for URL Shortener project. Run `graphify query "help"` for more commands.*