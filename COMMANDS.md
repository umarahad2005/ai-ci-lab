# Lab 07 Commands

Run everything from inside the `ai-ci-lab` folder. Use Git Bash on Windows.

## 1. Setup

```bash
cd ai-ci-lab
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run all local checks (Guided 1-3, Unguided 2 and 4)

```bash
bash run_local.sh
```

## 3. Create the GitHub repo (Guided Task 4)

```bash
git init -b main
git add .
git commit -m "Initial pipeline"
gh repo create ai-ci-lab --public --source=. --push
```

## 4. Branch protection: require risk, test, perf and 1 approval

```bash
gh api -X PUT "repos/{owner}/{repo}/branches/main/protection" --input - <<'EOF'
{
  "required_status_checks": {"strict": false, "contexts": ["risk", "test", "perf"]},
  "enforce_admins": false,
  "required_pull_request_reviews": {"required_approving_review_count": 1},
  "restrictions": null
}
EOF
```

## 5. LOW risk pull request (Guided 4.4, Unguided 3)

```bash
git switch main && git switch -c feature/small-change
echo "# small note" >> tests/test_orders.py
git commit -am "Small test note"
git push -u origin feature/small-change
gh pr create --fill
```

## 6. HIGH risk pull request (Guided 4.5, Unguided 3)

```bash
git switch main && git switch -c feature/big-change
for i in $(seq 1 40); do seq 1 30 > tests/bulk_$i.py; done
printf "requests\nflask\nnumpy\nrich\nclick\n" >> requirements.txt
git add . && git commit -m "Large change"
git push -u origin feature/big-change
gh pr create --fill
```

## 7. Re-run a workflow to show the comment is updated (Unguided 3)

```bash
gh run rerun $(gh run list --branch feature/small-change -L 1 --json databaseId -q '.[0].databaseId')
```

## 8. New feature PR and merge (Unguided Task 1)

```bash
git switch main && git switch -c feature/inventory
cp extras/task1/inventory.py app/
cp extras/task1/test_inventory.py tests/
python -m pytest tests -v
git add app/inventory.py tests/test_inventory.py
git commit -m "Add inventory module with tests"
git push -u origin feature/inventory
gh pr create --fill
gh pr checks --watch
gh pr merge --merge --admin
git switch main && git pull
```

## 9. Failing and passing performance PRs (Unguided Task 4)

```bash
git switch main && git switch -c feature/slow-parse
cp extras/task4/orders_slow.py app/orders.py
git commit -am "Slow down parse_orders"
git push -u origin feature/slow-parse
gh pr create --fill

git switch main && git switch -c feature/fast-parse
cp extras/task4/orders_fast.py app/orders.py
git commit -am "Optimise parse_orders"
git push -u origin feature/fast-parse
gh pr create --fill

git switch main
```

## 10. Jenkins (Guided Task 5, Unguided Task 5)

```bash
docker build -f Dockerfile.jenkins -t jenkins-python .
docker run -d --name jenkins -p 8080:8080 -v jenkins_home:/var/jenkins_home jenkins-python
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Open http://localhost:8080, paste the password, install suggested plugins.
New Item > `ai-ci-lab` > Multibranch Pipeline > Branch Sources > GitHub > your repo URL > Save.
Use the GitHub source (not plain Git) so pull requests show up as PR-1, PR-2 and so on.

Failing build: the PR for `feature/slow-parse`. Passing build: the PR for `feature/fast-parse` or `main`.
