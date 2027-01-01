# GitHub Actions CI — manual add (owner step)
The Muse GitHub App cannot push `.github/workflows/*` (403, no workflows
permission). The workflow file already exists locally at
`.github/workflows/ci.yml` (compileall + pytest, Python 3.12).
To enable: github.com/saisiddartha21/sera-ai-assistant -> Add file ->
Create new file -> name `.github/workflows/ci.yml` -> paste the local
file content -> Commit to main -> Actions tab shows CI runs.
