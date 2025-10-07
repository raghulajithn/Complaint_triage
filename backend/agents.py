import os
from crewai import Crew, Agent, Task, Process, LLM
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up Gemini LLM
gemini_api_key = os.getenv("GOOGLE_API_KEY")
llm = LLM(
    provider="google-genai",  # <--- explicitly set provider
    model="gemini/gemini-2.0-flash",
    api_key=gemini_api_key,
    temperature=0.0,
)

# Load prompts
with open("backend/prompts/classification.txt") as f:
    classification_template = f.read()

with open("backend/prompts/severity.txt") as f:
    severity_template = f.read()

# Routing rules
ROUTING_RULES = {
    "Billing": "Finance Team",
    "Product Defect": "Quality Team",
    "Delivery": "Logistics Team",
    "Technical Issue": "Tech Support",
    "Refund Request": "Customer Care",
}

# Define agents
classification_agent = Agent(
    role="Complaint Classifier",
    goal="Accurately categorize incoming customer complaints into predefined categories",
    backstory="You are an expert at analyzing customer complaints and identifying their core issues. "
    "You have years of experience in customer service and can quickly determine the nature of any complaint.",
    llm=llm,
    verbose=True,
)

severity_agent = Agent(
    role="Severity Assessor",
    goal="Determine the urgency and severity level of customer complaints",
    backstory="You are a specialist in triaging customer issues. You can assess the impact and urgency "
    "of complaints to ensure critical issues are handled promptly.",
    llm=llm,
    verbose=True,
)

routing_agent = Agent(
    role="Complaint Router",
    goal="Route complaints to the appropriate department based on category",
    backstory="You are responsible for ensuring complaints reach the right team. "
    "You have deep knowledge of organizational structure and department responsibilities.",
    llm=llm,
    verbose=True,
)

# reply_agent = Agent(
#     role = "Replier",
#     goal = "Write a polite reply content for the customers.",
#     backstory = "You are responsible for writing replies in responsible and polite manner to appease the customers and to ensure their queries will be processed as soon as possible.",
#     llm = llm,
#     verbose = True,
# )

# Define tasks
def create_classification_task(complaint_text: str):
    return Task(
        description=f"""Analyze the following customer complaint and classify it into ONE of these categories:
        - Billing
        - Product Defect
        - Delivery
        - Technical Issue
        - Refund Request
        
        Complaint: {complaint_text}
        
        {classification_template}
        
        Return ONLY the category name, nothing else.""",
        expected_output="A single category name from the predefined list",
        agent=classification_agent,
    )


def create_severity_task(complaint_text: str):
    return Task(
        description=f"""Assess the severity of the following customer complaint and classify it as:
        - Low
        - Medium
        - High
        - Critical
        
        Complaint: {complaint_text}
        
        {severity_template}
        
        Return ONLY the severity level, nothing else.""",
        expected_output="A single severity level (Low, Medium, High, or Critical)",
        agent=severity_agent,
    )


def create_routing_task():
    routing_rules_str = "\n".join([f"- {k}: {v}" for k, v in ROUTING_RULES.items()])
    return Task(
        description=f"""Based on the complaint category identified, route it to the appropriate department.
        
        Use these routing rules:
        {routing_rules_str}
        
        If the category doesn't match any rule, route to 'General Support'.
        
        Return ONLY the department name, nothing else.""",
        expected_output="The name of the department to handle this complaint",
        agent=routing_agent,
        context=[
            create_classification_task("{complaint_text}")
        ],  # This will be set dynamically
    )


# def create_reply_task(complaint_text: str):
#     return Task(
#         description=f"""You are a customer support assistant. Write a polite, concise reply to the customer complaint below:

# Complaint: {complaint_text}

# The reply should be polite, acknowledge the complaint, and ensure the customer that it will be handled promptly.
# """,
#         expected_output="The reply for the customer",
#         agent=reply_agent,
#     )


# Function to process a complaint
def process_complaint(complaint_text: str):
    """Process a single complaint through the crew"""

    # Create tasks for this specific complaint
    classify_task = create_classification_task(complaint_text)
    severity_task = create_severity_task(complaint_text)
    route_task = Task(
        description=f"""Based on the complaint category identified, route it to the appropriate department.
        
        Use these routing rules:
        {chr(10).join([f"- {k}: {v}" for k, v in ROUTING_RULES.items()])}
        
        If the category doesn't match any rule, route to 'General Support'.
        
        Return ONLY the department name, nothing else.""",
        expected_output="The name of the department to handle this complaint",
        agent=routing_agent,
        context=[classify_task],
    )
    
    # reply_task = create_reply_task(complaint_text)

    # Create crew for this complaint
    crew = Crew(
        agents=[classification_agent, severity_agent, routing_agent],
        tasks=[classify_task, severity_task, route_task],
        process=Process.sequential,
        verbose=True,
    )

    # Execute the crew
    result = crew.kickoff()

    return result
