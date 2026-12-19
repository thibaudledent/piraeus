# mcp-atlassian (MIT): gives agents Jira and Confluence tools.
ARG PYTHON_IMAGE
FROM ${PYTHON_IMAGE}

ARG MCP_ATLASSIAN_VERSION
RUN pip install --no-cache-dir "mcp-atlassian==${MCP_ATLASSIAN_VERSION}" \
 && useradd --create-home --uid 10002 atlassian
USER atlassian
ENV HOME=/home/atlassian
CMD ["mcp-atlassian", "--transport", "streamable-http", "--host", "0.0.0.0", "--port", "9000"]
