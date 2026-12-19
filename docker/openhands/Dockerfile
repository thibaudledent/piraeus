# OpenHands (MIT) plus the GitHub Copilot CLI (proprietary, installed unmodified).
ARG OPENHANDS_VERSION
FROM ghcr.io/openhands/agent-canvas:${OPENHANDS_VERSION}

ARG COPILOT_CLI_VERSION
USER root
RUN npm install --global --no-fund --no-audit "@github/copilot@${COPILOT_CLI_VERSION}" \
 && git config --system user.name "Factory Agent" \
 && git config --system user.email "agent@factory.invalid" \
 && git config --system init.defaultBranch main
USER openhands
