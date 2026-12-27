import os
from dotenv import load_dotenv

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, MCPTool

from openai.types.responses.response_input_param import (
    McpApprovalResponse,
    ResponseInputParam,
)


# ==========================================
# CONFIGURATION
# ==========================================

AGENT_NAME = "azure-mcp-agent"

MCP_SERVER_LABEL = "api-specs"
MCP_SERVER_URL = "https://learn.microsoft.com/api/mcp"

MAX_APPROVAL_ROUNDS = 5


# ==========================================
# DISPLAY RESPONSE DETAILS
# ==========================================

def show_response(response):

    print("\nResponse status:", response.status)

    item_types = [
        item.type for item in response.output or []
    ]

    print("Response item types:", item_types)

    if response.status == "failed":
        print("Response error:", response.error)


# ==========================================
# PROCESS MCP APPROVAL REQUESTS
# ==========================================

def process_approvals(
    openai_client,
    conversation_id,
    agent_name,
    response,
):

    for round_number in range(1, MAX_APPROVAL_ROUNDS + 1):

        print(f"\nMCP approval round: {round_number}")

        approvals: ResponseInputParam = []

        for item in response.output or []:

            if item.type != "mcp_approval_request":
                continue

            print("Approval requested:", item.id)
            print("Server:", item.server_label)

            if item.server_label == MCP_SERVER_LABEL and item.id:

                approvals.append(
                    McpApprovalResponse(
                        type="mcp_approval_response",
                        approval_request_id=item.id,
                        approve=True,
                    )
                )

        if not approvals:
            print("No more MCP approvals required.")
            return response

        print(f"Sending {len(approvals)} approvals...")

        response = openai_client.responses.create(
            conversation=conversation_id,
            input=approvals,
            extra_body={
                "agent_reference": {
                    "name": agent_name,
                    "type": "agent_reference",
                }
            },
        )

        show_response(response)

        if response.status == "failed":
            return response

    print("\nMaximum MCP approval rounds reached.")
    return response


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    load_dotenv()

    project_endpoint = os.getenv("PROJECT_ENDPOINT")
    model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")

    if not project_endpoint:
        print("ERROR: PROJECT_ENDPOINT missing in .env")
        return

    if not model_deployment:
        print("ERROR: MODEL_DEPLOYMENT_NAME missing in .env")
        return

    print("\n======================================")
    print("       AZURE MCP AI AGENT")
    print("======================================")

    print("\nConnecting to Microsoft Foundry...")

    try:

        with (
            DefaultAzureCredential() as credential,
            AIProjectClient(
                endpoint=project_endpoint,
                credential=credential,
            ) as project_client,
            project_client.get_openai_client() as openai_client,
        ):

            # ==================================
            # CREATE MCP TOOL
            # ==================================

            mcp_tool = MCPTool(
                server_label=MCP_SERVER_LABEL,
                server_url=MCP_SERVER_URL,
                require_approval="never",
            )

            print("MCP tool configured.")

            # ==================================
            # CREATE AGENT
            # ==================================

            agent = project_client.agents.create_version(
                agent_name=AGENT_NAME,
                definition=PromptAgentDefinition(
                    model=model_deployment,
                    instructions=(
                        "You are a helpful Azure documentation assistant. "
                        "Use the Microsoft Learn MCP tools to retrieve "
                        "accurate Azure documentation. "
                        "Do not invent Azure CLI commands. "
                        "Explain your answers clearly."
                    ),
                    tools=[mcp_tool],
                ),
            )

            print(
                f"Agent created: {agent.name}, "
                f"version: {agent.version}"
            )

            try:

                # ==============================
                # CREATE CONVERSATION
                # ==============================

                conversation = openai_client.conversations.create()

                print(
                    f"Conversation created: {conversation.id}"
                )

                # ==============================
                # SEND USER QUESTION
                # ==============================

                question = (
                "Use Microsoft Learn to explain what Azure Functions is "
                "in three simple sentences."
                )

                print("\nUSER:", question)

                response = openai_client.responses.create(
                    conversation=conversation.id,
                    input=question,
                    extra_body={
                        "agent_reference": {
                            "name": agent.name,
                            "type": "agent_reference",
                        }
                    },
                )

                show_response(response)

                # ==============================
                # HANDLE MCP APPROVALS
                # ==============================

                response = process_approvals(
                    openai_client=openai_client,
                    conversation_id=conversation.id,
                    agent_name=agent.name,
                    response=response,
                )

                # ==============================
                # DISPLAY FINAL ANSWER
                # ==============================

                print("\n======================================")
                print("             AGENT RESPONSE")
                print("======================================\n")

                if response.status == "failed":

                    print("Agent failed:", response.error)

                elif response.output_text:

                    print(response.output_text)

                else:

                    print(
                        "No final answer was returned.\n"
                        "The agent may still require MCP approvals."
                    )

                    print(
                        "Final response item types:",
                        [
                            item.type
                            for item in response.output or []
                        ],
                    )

            finally:

                # ==============================
                # DELETE TEMPORARY AGENT VERSION
                # ==============================

                print("\nCleaning up temporary agent...")

                try:

                    project_client.agents.delete_version(
                        agent_name=agent.name,
                        agent_version=agent.version,
                    )

                    print("Temporary agent version deleted.")

                except Exception as cleanup_error:

                    print(
                        "Cleanup error:",
                        cleanup_error
                    )

    except KeyboardInterrupt:

        print("\nApplication stopped by user.")

    except Exception as error:

        print("\nAPPLICATION ERROR")
        print(type(error).__name__)
        print(str(error))


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    main()