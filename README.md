# Software factory

A small, rebuildable base for an agentic software factory on one server, no GPU needed.

| Part | What it does | Licence |
|---|---|---|
| [OpenHands](https://github.com/OpenHands/OpenHands) | Web page and sandbox where agents work | MIT |
| [GitHub Copilot CLI](https://github.com/github/copilot-cli) | The agent and its models, paid by your Copilot plan | Proprietary |
| [mcp-atlassian](https://github.com/sooperset/mcp-atlassian) | Jira and Confluence tools (optional) | MIT |

## Before you start

- A Linux server with a normal user that can use `sudo`. Plan for 8 GB of memory and 30 GB of free disk.
- A Copilot token: create a [fine-grained personal access token](https://github.com/settings/personal-access-tokens/new).
  Choose **your own account** as resource owner, then add the account permission **Copilot Requests**.
  If Copilot comes from your company, its admin must allow Copilot CLI.

## Install

```bash
./install.sh
./factory test
```

The web page is reachable only from the server itself. From your laptop:

```bash
ssh -N -L 8000:127.0.0.1:8000 <user>@<server>
```

Open <http://localhost:8000/canvas> and paste the key that `./factory key` prints.

## Let an agent build the rest

The agents have their own copy of this repository at `/projects/software-factory`.
Start a conversation in that folder with the `copilot` agent and send:

> Read `AGENTS.md` and `docs/ROADMAP.md`. Plan the first step that is not done, show me the plan, and wait for my answer before you change anything.

When it has committed its work:

```bash
./factory review              # which branches have new work
./factory review <branch>     # read the changes
git merge agent/<branch>
./factory up && ./factory test
git push
```

**Read the changes before you merge.** Agents cannot touch your server, but what you merge into `factory`, `install.sh`, `compose.yaml`, `docker/` or `scripts/` runs on it with your rights.

## Add a project

**A new project never needs a change in this repository.** The factory provides the agents, their limits and the network. A project brings the rest, in its own repository:

| The project provides | Why |
|---|---|
| `AGENTS.md` | what to build, the rules, and how work is done |
| One command that runs its checks | the agent runs it before it hands over its work. It also installs the languages and SDKs it needs, without `sudo`, in the agent's home folder |
| A CI workflow | the independent check that decides whether a change can be merged |
| Helper containers (optional) | for example a database. You start them, not the agents |

Agents can reach a helper container by its service name when the project's own compose file joins the factory's network:

```yaml
networks:
  default:
    name: software-factory_factory
    external: true
```

Tools in the agent's home folder disappear when the image is rebuilt, so the check command must be able to install them again.

## Jira and Confluence

Fill in the Atlassian lines in `.env`, then run `./factory up && ./factory test`.
Create the token at <https://id.atlassian.com/manage-profile/security/api-tokens>.
Agents can only read until you set `ATLASSIAN_READ_ONLY=false`.

## Backup

Git holds the setup. It does not hold `.env` or the agents' data, so copy those two yourself.

```bash
# old server
./factory backup

# new server, after git clone and after copying over .env and the backup file
./install.sh
./factory restore <backup file>
```

## Good to know

- Agents run commands inside their container without asking. They also have internet access and can read the AI provider token. Do not give them production credentials.
- To upgrade, change `versions.env`, then run `./factory backup && ./factory up && ./factory test`.
- To use the Claude API, set `ANTHROPIC_API_KEY` in `.env` and run `./factory up && ./factory test`. This adds a `claude` agent, billed per use by Anthropic. Choose between agents on the web page (pick the `default` agent for Claude and add an Anthropic key to it).
- To use AWS Bedrock, set `AWS_BEARER_TOKEN_BEDROCK`, `AWS_REGION` and `BEDROCK_MODEL_ID` in `.env` and run `./factory up && ./factory test`. This adds a `bedrock` agent, billed by AWS. It needs a recent LiteLLM inside OpenHands (see `./factory test`).
- `./factory help` lists every command.
