# Release checklist

Create an empty **private** GitHub repository named `HeteroTrain-Explorer` (no generated README or license). Review all files, especially metrics and identifiers, and confirm rights before making it public. This package contains no historical training source snapshots, raw corpus, private archive or model weights.

```bash
python -m unittest discover -s tests -v
git init -b main
git add .gitignore README.md README.zh-CN.md LICENSE NOTICE pyproject.toml heterotrain_explore.py data demo examples tests skills docs references .github
git diff --cached --check
git diff --cached --stat
git status --short
# after human approval:
git commit -m "Add HeteroTrain explorer and agent skill"
# git remote add origin <actual-repository-url>
# git push -u origin main
```

No automatic push. Do not add private evidence, server directories or secrets. The training source candidate is reviewed and committed separately. Original Explorer code and documentation use the Non-Commercial Research and Portfolio License; third-party terms remain unchanged.
