from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import requests
import os
import json

mcp = FastMCP("Test Server", port=8888, host="127.0.0.1", sse_path="/", streamable_http_path="/")
FLASK_API_BASE = os.getenv("FLASK_API_BASE", "https://dev-tenders-data.azurewebsites.net")

# ==================== PROJECT TOOLS ====================

@mcp.tool()
def get_all_projects() -> dict:
    """Get all tender projects from the database"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/projects")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get projects: {str(e)}"}

@mcp.tool()
def get_project_by_id(project_id: str) -> dict:
    """Get a specific tender project by ID with selection criteria"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/get-project", params={"projectId": project_id})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get project {project_id}: {str(e)}"}

@mcp.tool()
def get_project_details(project_id: str) -> dict:
    """Get detailed information about a tender project"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/get-tender-project-details", params={"projectId": project_id})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get project details for {project_id}: {str(e)}"}

# ==================== SEARCH TOOLS ====================

@mcp.tool()
def search_projects(query: str, project_status: str = None, page: int = 1, per_page: int = 10) -> dict:
    """Search tender projects using vector search"""
    try:
        params = {"query": query, "page": page, "per_page": per_page}
        if project_status:
            params["projectStatus"] = project_status
        
        response = requests.get(f"{FLASK_API_BASE}/search", params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to search projects: {str(e)}"}

@mcp.tool()
def search_within_project(query: str, project_id: str) -> dict:
    """Search within a specific project's content"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/search-project", params={"query": query, "projectId": project_id})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to search within project {project_id}: {str(e)}"}

# ==================== ANALYTICS TOOLS ====================

@mcp.tool()
def get_tenders_analytics(filters: dict = None) -> dict:
    """Get analytics data about tenders with optional filters"""
    try:
        data = {"filters": filters or {}}
        response = requests.post(f"{FLASK_API_BASE}/tenders-analytics", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get analytics: {str(e)}"}

@mcp.tool()
def get_scraping_logs() -> dict:
    """Get scraping job logs and status"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/scraping-job-logs")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get scraping logs: {str(e)}"}

# ==================== CHAT TOOLS ====================

@mcp.tool()
def create_chat_session(project_id: str, create_new: bool = False) -> dict:
    """Create or get a chat session for a project"""
    try:
        data = {"projectId": project_id, "createNew": create_new}
        response = requests.post(f"{FLASK_API_BASE}/get-chat-id", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to create chat session: {str(e)}"}

@mcp.tool()
def send_chat_message(assistant_id: str, query: str, thread_id: str) -> dict:
    """Send a message to OpenAI assistant in a chat thread"""
    try:
        data = {"assistantId": assistant_id, "query": query, "threadId": thread_id}
        response = requests.post(f"{FLASK_API_BASE}/send-message", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to send message: {str(e)}"}

# ==================== DEEP RESEARCH TOOLS ====================

@mcp.tool()
def deep_research_search(query: str, filters: dict = None, max_results: int = 10) -> dict:
    """Search for projects using deep research capabilities"""
    try:
        data = {
            "query": query,
            "filters": filters or {},
            "maxResults": min(max_results, 1000)  # Cap at 1000 as per your code
        }
        response = requests.post(f"{FLASK_API_BASE}/v1/tenders/deep-research/search", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to perform deep research search: {str(e)}"}

@mcp.tool()
def start_deep_research_analysis(projects: list, description: str, user_id: str, query: str) -> dict:
    """Start a deep research analysis process with selected projects"""
    try:
        data = {
            "projects": projects,
            "description": description,
            "userId": user_id,
            "query": query
        }
        response = requests.post(f"{FLASK_API_BASE}/v1/tenders/deep-research/analyze", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to start analysis: {str(e)}"}

@mcp.tool()
def get_research_process_details(process_id: str) -> dict:
    """Get details and status of a deep research process"""
    try:
        data = {"processId": process_id}
        response = requests.post(f"{FLASK_API_BASE}/v1/tenders/deep-research/get-process-details", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get process details: {str(e)}"}

@mcp.tool()
def generate_research_summary(projects: list = None, process_id: str = None, callback_url: str = None) -> dict:
    """Generate a summary from research results or process ID"""
    try:
        data = {}
        if projects:
            data["projects"] = projects
        if process_id:
            data["processId"] = process_id
        if callback_url:
            data["callbackUrl"] = callback_url
            
        response = requests.post(f"{FLASK_API_BASE}/v1/tenders/deep-research/summary", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to generate summary: {str(e)}"}

# ==================== RESOURCES ====================

@mcp.resource("api://health")
def check_api_health() -> str:
    """Check if the Flask API is running and responsive"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/", timeout=5)
        return f"API Status: {response.status_code} - {response.text}"
    except requests.exceptions.RequestException as e:
        return f"API Status: DOWN - {str(e)}"

@mcp.resource("openapi://spec")
def get_openapi_spec() -> str:
    """Get the OpenAPI specification of the Flask API"""
    try:
        response = requests.get(f"{FLASK_API_BASE}/api/openapi.json")
        response.raise_for_status()
        return json.dumps(response.json(), indent=2)
    except requests.exceptions.RequestException as e:
        return f"Failed to get OpenAPI spec: {str(e)}"

# ==================== PROMPTS ====================

@mcp.prompt()
def analyze_tender_data(analysis_type: str = "general", criteria: str = "competitiveness and requirements") -> str:
    """Generate a prompt to analyze tender project data"""
    return f"""Please perform a {analysis_type} analysis of tender project data based on: {criteria}

Steps to follow:
1. First, get the relevant project data using the appropriate search or retrieval tools
2. Examine the project structure, requirements, and key details
3. Analyze the data based on the specified criteria: {criteria}
4. Look for patterns in:
   - Project requirements and selection criteria
   - Tender deadlines and submission processes
   - Geographic distribution and project types
   - Competitive landscape and opportunities
5. Provide actionable insights and recommendations

Focus on identifying opportunities and potential challenges for bid preparation."""

@mcp.prompt()
def research_workflow(query: str, max_projects: int = 20) -> str:
    """Generate a prompt for conducting comprehensive tender research"""
    return f"""Please conduct comprehensive tender research for: "{query}"

Recommended workflow:
1. Start with deep_research_search to find relevant projects (max {max_projects})
2. For the most promising results, get detailed project information
3. Analyze selection criteria and requirements
4. Start a deep research analysis process if multiple projects need detailed review
5. Generate a summary with key findings and recommendations

Focus on:
- Matching projects to the query criteria
- Understanding tender requirements and deadlines
- Identifying competitive advantages and challenges
- Providing strategic recommendations for bid decisions

Query: {query}"""

@mcp.prompt()
def project_analysis(project_id: str) -> str:
    """Generate a prompt for detailed analysis of a specific project"""
    return f"""Please conduct a detailed analysis of tender project: {project_id}

Analysis steps:
1. Get the project details using get_project_by_id
2. Get additional detailed information using get_project_details
3. If needed, search within the project content for specific information
4. Create a comprehensive analysis covering:
   - Project overview and requirements
   - Selection criteria and evaluation process
   - Key deadlines and submission requirements
   - Competitive landscape assessment
   - Risk factors and mitigation strategies
   - Recommendation on bid/no-bid decision

Provide a structured analysis with clear recommendations."""

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    # Start the session manager
    async with mcp.session_manager.run():
        yield

app = FastAPI(title="Tender MCP Server", lifespan=lifespan)

# ==================== ADD CORS MIDDLEWARE ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:6274",  # Local inspector
        "https://*.clawcloudrun.com",  # ClawCloudRun hosted inspector
        "https://rfsgdjfdfnwo.us-east-1.clawcloudrun.com",  # Your specific domain
        "*"  # Allow all origins (use with caution in production)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

# Add a test endpoint to check connectivity
@app.get("/test-connection")
def test_connection():
    return {"message": "Connection successful", "server": "Tender MCP Server"}

# Mount both transport apps with correct path configuration
app.mount("/sse", mcp.sse_app())  # SSE app configured to use "/" internally, mounted at "/sse"
app.mount("/mcp", mcp.streamable_http_app())

if __name__ == "__main__":
    import argparse
    import uvicorn

    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["local", "remote"], default="local")
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--host", default="0.0.0.0")  # Allow external connections
    args = parser.parse_args()
    
    print(f"Requested URL: {args}")

    if args.mode == "local":
        print("Starting MCP server in local mode...")
        mcp.run()
    else:
        print("Starting MCP server in remote mode...")
        print(f"Server will be accessible at: http://{args.host}:{args.port}")
        print(f"MCP endpoints:")
        print(f"  - Streamable HTTP: http://{args.host}:{args.port}/mcp")
        print(f"  - SSE: http://{args.host}:{args.port}/sse")
        print(f"  - Health check: http://{args.host}:{args.port}/health")
        print(f"  - Test connection: http://{args.host}:{args.port}/test-connection")
        uvicorn.run("mcp_server:app", host=args.host, port=args.port, reload=True)