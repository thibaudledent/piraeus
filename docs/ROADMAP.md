# Roadmap

Do the steps in order. A step is finished when its "Done when" is true on the server.

- [ ] **1. GitLab access.** Let agents clone a project, push a branch and open a merge request,
      using a project access token that cannot merge into protected branches.
      *Done when* an agent has opened a merge request in a test project and could not merge it.

- [ ] **2. Workflow service.** Add a container with Microsoft Agent Framework (Python, MIT) that runs
      one workflow: receive a Jira key, read the story, write a short specification, wait for a person.
      Save its state so it survives a restart.
      *Done when* a workflow waiting for approval continues correctly after `./factory down` and `up`.

- [ ] **3. First full story.** After approval, the workflow starts an OpenHands conversation through its
      API, waits for it, opens the merge request, and reports the pipeline result on the Jira story.
      Needs `ATLASSIAN_READ_ONLY=false`, limited to one test project with `JIRA_PROJECTS`.
      *Done when* one small story goes from Jira to a reviewed merge request.

- [ ] **4. Separate roles.** Add architecture, test and security agents as workflow stages, each with
      its own instructions and, where useful, its own model.
      *Done when* a failing security or test stage sends the work back instead of onward.

- [ ] **5. Record of decisions.** Keep an append-only log: story, specification, who approved it, branch,
      merge request, pipeline result and model usage.
      *Done when* one command shows the full history of a story.

- [ ] **6. Ready for company use.** Replace the personal Copilot token with an organisation-owned GitHub
      App, restrict which websites agents can reach, and add single sign-on.
      *Done when* no personal credential is left in `.env`.
