Model Context Protocol (MCP)
----------------------------------------------------

1. What Did We Build?

Imagine you're working in a company as an Azure AI Support Engineer.

Employees frequently ask technical questions:

What is Azure Functions?
How do I create an Azure Container App?
What is Azure Storage?
How do managed identities work?

Instead of searching Microsoft documentation manually, you create an AI assistant that can retrieve relevant information and explain it.

That's exactly what your Azure MCP Agent does!

You built an AI assistant that can access Microsoft Learn documentation through an MCP server.

Why Did We Build This Project?

Normally, an AI model answers questions using knowledge learned during training.

But that knowledge may not contain the latest information.

For example:

User:

How do I create an Azure Container App?

Without access to documentation, the AI might provide outdated instructions.

With MCP, your agent can retrieve relevant information from Microsoft Learn.

This helps the agent provide answers grounded in documentation rather than relying only on its training.

3. What Technologies Did We Use?
Technology	Simple Explanation
Microsoft Foundry	Platform where we created our AI agent
GPT-5 Pro	AI model that understands questions
MCP	Standard for connecting AI to external tools
Microsoft Learn MCP Server	Provides documentation tools
Python	Runs our application
VS Code	Where we wrote the code
Azure CLI	Helps authenticate our Azure account
Think of it like a library
User: Student asking a question.
AI Agent: Teacher helping the student.
MCP Server: Library containing useful information.
Microsoft Learn: The documentation source.
Python: Connects everything together.

The teacher can use the library instead of guessing an answer.

How Does the Project Work?

Let's use your actual successful test.

You asked:

"Use Microsoft Learn to explain what Azure Functions is in three simple sentences."

Step 1: Python starts the application

You ran:

python agent.py

Python reads your configuration and connects to Microsoft Foundry.

Step 2: Microsoft Foundry creates the agent

Your terminal displayed:

Agent created: azure-mcp-agent

This means your AI agent was created successfully.

Step 3: The agent receives your question

Your Python application sends:

Use Microsoft Learn to explain what Azure Functions is in three simple sentences.

The AI understands that it needs information from Microsoft Learn.

Step 4: The agent discovers MCP tools

Your terminal displayed:

mcp_list_tools

This means the agent discovered tools available through the MCP server.

Step 5: The agent uses MCP tools

Your terminal displayed:

mcp_call

This indicates that the agent invoked MCP tools.

The MCP server provides access to Microsoft Learn documentation capabilities.

Step 6: The agent generates an answer

Your agent responded:

Azure Functions is a serverless solution that lets you run code in the cloud with less infrastructure and lower costs.

It also explained that Azure manages the infrastructure and that functions can respond to events.

Your agent successfully answered the question.

Step 7: Python cleans up the temporary agent

Your terminal displayed:

Temporary agent version deleted.
 

This means your Python application removed the temporary agent version after the test.


agent.py

This is the main application.

It tells Python:

Connect to Microsoft Foundry.
Create an AI agent.
Connect the agent to the MCP server.
Send a question.
Process the response.
Delete the temporary agent version.

Think of agent.py as the manager of the entire project.


💡 6. What Is the Most Important Code?


Focus on these four sections.

1. Connect to Microsoft Foundry
project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=credential
)

Meaning:

Connect to my Microsoft Foundry project.

2. Connect to the MCP Server
mcp_tool = MCPTool(
    server_label="api-specs",
    server_url="https://learn.microsoft.com/api/mcp",
    require_approval="never"
)

Meaning:

Give my agent access to the Microsoft Learn MCP server.

For your successful test, you used require_approval="never", so tool calls didn't require separate approval.

3. Give the MCP Tool to the Agent
tools=[mcp_tool]

Meaning:

This agent is allowed to use the configured MCP server.

4. Send a Question
response = openai_client.responses.create(
    conversation=conversation.id,
    input=question,
    extra_body={
        "agent_reference": {
            "name": agent.name,
            "type": "agent_reference"
        }
    }
)

Meaning:

Send my question to the agent and retrieve its response.

 How Is This Different From Your Astronomy Agent?

Remember your previous project?

You created three custom functions:

next_visible_event()
calculate_observation_cost()
generate_observation_report()

Your Python application executed those functions when the agent requested them.

In your MCP project, you didn't create those external documentation functions yourself.

Instead, you connected to an existing MCP server.

Astronomy Agent	MCP Agent
Uses your custom Python functions	Uses tools exposed by an MCP server
You write the function logic	The MCP server provides the tool functionality
Your application executes local functions	Foundry invokes remote MCP tools
Calculates costs and generates reports	Retrieves documentation information


This project demonstrates practical experience with:

✅ Microsoft Foundry Agent Service
✅ Model deployment
✅ Python SDK integration
✅ Microsoft Entra authentication
✅ MCP server integration
✅ Dynamic tool discovery
✅ MCP tool execution
✅ Tool approval configuration
✅ Agent lifecycle management



"I developed an AI documentation assistant using Microsoft Foundry Agent Service and Python. I integrated the Microsoft Learn MCP server to enable dynamic tool discovery and access to documentation. The agent successfully invoked MCP tools and generated answers to Azure-related questions. I also implemented tool approval handling and automated cleanup of temporary agent versions."

This is a clear, professional description of what you've built and tested.


Model Context Protocol (MCP) is a standard that allows AI agents to connect to external tools and services.

Remember These Terms
Term	Meaning
MCPTool	Configures an MCP server connection
server_label	Identifies the MCP server
server_url	Specifies the MCP server address
mcp_list_tools	Tool discovery
mcp_call	Tool invocation
require_approval	Controls whether tool calls require approval
mcp_approval_request	Requests approval
mcp_approval_response	Sends the approval decision

Easy Memory Trick

MCP = Connect → Discover → Use → Respond



Question: Why would you use MCP instead of manually integrating every external tool?

Answer: MCP provides a standardized way for agents to discover and access tools, making integrations easier to maintain and reuse.