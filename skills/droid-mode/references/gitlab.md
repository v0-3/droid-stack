# GitLab projects

The playbooks name GitHub's `gh pr` commands. On a project whose code host is GitLab, a PR is a merge request, and these are the equivalents. Name an MR by its id or its branch.

| The playbook says | On GitLab |
|---|---|
| `gh pr create`, opened ready | `glab mr create --title "<title>" --description-file <file> --target-branch <trunk> --yes`. Leave out `--draft`. |
| Stack a follow-up on another PR's branch | The same command with `--target-branch <parent branch>`. |
| `gh pr view <pr> --json state,mergedAt,baseRefName` | `glab mr view <id> -F json`. Read `state`, `merged_at`, `target_branch`, `detailed_merge_status`, and `has_conflicts`. |
| Review threads | `glab mr view <id> --comments --unresolved`. Reply with `glab mr note <id> -m "<reply>"`. |
| CI status | `glab ci status` on the MR's branch. |
| `gh pr edit <pr> --base <trunk>` | `glab mr update <id> --target-branch <trunk>`. |
| `gh pr merge <pr> --squash` | `glab mr merge <id> --squash --sha <verified sha> --auto-merge=false --yes`. |
| Arm auto-merge | `glab mr merge <id> --squash --sha <verified sha> --yes`. |
| `scripts/watch-pr/watch-pr` | GitHub only. Poll with `glab mr view <id> -F json` and `glab ci status`. |
| Bugbot triage | Not on GitLab. Judge human and bot notes the same way, and skip the Bugbot steps. |

Two differences matter:

- `glab mr merge` arms auto-merge by default while a pipeline runs. Pass `--auto-merge=false` unless the playbook arms it, because an armed merge lands whatever head is ready.
- `--sha` merges only when the branch head is the commit that was verified. That is the Shipping playbook's rule that a verdict covers one patch.

For a flag not listed here, run `glab mr <command> --help`.
