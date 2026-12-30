# AgriSmart V3 — Three-member team

## Lead setup (once only)
1. Sign in at https://github.com/new and create a private repository named agrismart. Initialize it with a README, so main exists.
2. Under Settings → Collaborators, invite the other two members by their GitHub usernames. They must accept the invitation.
3. Send the actual GitHub HTTPS clone URL, the matching member ZIP and command text file to each member. All three should use the same repository, and their own accounts.
4. Do not upload the complete preview ZIP to GitHub. Only members' assigned code should enter via their feature branches.
5. Every member follows their command file in docs/. Review each PR and approve/merge when ready. Verify all three are merged before anyone tries to run main.

| Member | Branch | Responsibility |
| --- | --- | --- |
| 1 | feature/frontend | Frontend |
| 2 | feature/backend-database | Backend and SQLite |
| 3 | feature/devops | Integration, tests, Docker, documentation |

## Once all three PRs are merged
Each member runs the following from their own clone, in PowerShell (Docker Desktop must be running):

```powershell
git switch main
git pull --ff-only origin main
docker compose up -d --build
docker compose ps
docker compose logs app
```

Open http://localhost:8501. The first view is empty; choose Load sample farm for fictional examples. The three laptops use independent local SQLite volumes. GitHub shares the source code, not farm records. Do not commit data, virtual environments or secrets.

## Genuine collaboration and demo
Each member should understand, review, test and improve their assigned module. After merging, demonstrate their individual PR, commit, and running app, as well as the test checklist in README.md. To repeat development, pull main, create a new feature branch, edit assigned code in VS Code, stage changed files, commit, push, then open a PR. The Docker source bind mount allows saved ordinary code changes to appear on localhost; dependencies require rebuilding.

Stop without deleting data: docker compose down
