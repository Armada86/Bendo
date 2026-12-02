# General skills (usable in any repo)

| Skill | Use when |
|---|---|
| `artifact-to-streamlit-port` | moving a Claude artifact to Streamlit + Neon + GitHub |
| `streamlit-component-testing` | testing / debugging a Streamlit app that hosts an HTML component |
| `artifact-streamlit-sync` | keeping an artifact and its Streamlit port identical in logic/dashboard |

## Using them in other projects
Copy a skill folder into `.claude/skills/` of another repo (that repo only), or into
`~/.claude/skills/` on a computer (all projects on that computer). Cloud sessions run in
temporary containers, so a skill kept only there is lost – keep a copy in a repo (or package them
as a plugin) to carry them everywhere.
