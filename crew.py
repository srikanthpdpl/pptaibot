import yaml
import os, io
from contextlib import redirect_stdout
from crewai import Agent, Task, Crew, Process
from tools.docx_reader_tool import docx_reader_tool
from tools.generate_presentation_tool import generate_presentation_tool
from tools.pseudonymization_tool import pseudonymize_tool, reverse_pseudonymize_tool
from tools.CustomCrew import CustomCrew

# Paths to config files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AGENTS_FILE = os.path.join(BASE_DIR, "config", "agents.yaml")
TASKS_FILE = os.path.join(BASE_DIR, "config", "tasks.yaml")

# Load YAML configs
with open(AGENTS_FILE, "r") as f:
    agents_config = yaml.safe_load(f)

with open(TASKS_FILE, "r") as f:
    tasks_config = yaml.safe_load(f)

# --- Create Agents ---
reader_config = agents_config["reader"]
preprocessor_config = agents_config["preprocessor_agent"]
summarizer_config = agents_config["summarizer"]
post_processor_config = agents_config["post_processor_agent"]
presentation_agent_config = agents_config["presentation_agent"]

reader = Agent(
    role=reader_config["role"],
    goal=reader_config["goal"],
    backstory=reader_config["backstory"],
    verbose=reader_config.get("verbose", False),
    memory=reader_config.get("memory", False),
    tools=[docx_reader_tool],
)

preprocessor_agent = Agent(
    role=preprocessor_config["role"],
    goal=preprocessor_config["goal"],
    backstory=preprocessor_config["backstory"],
    verbose=preprocessor_config.get("verbose", False),
    tools= [pseudonymize_tool]
)

summarizer = Agent(
    role=summarizer_config["role"],
    goal=summarizer_config["goal"],
    backstory=summarizer_config["backstory"],
    verbose=summarizer_config.get("verbose", False),
    memory=summarizer_config.get("memory", False),
)



post_processor_agent = Agent(
    role=post_processor_config["role"],
    goal=post_processor_config["goal"],
    backstory=post_processor_config["backstory"],
    verbose=post_processor_config.get("verbose", False),
    tools= [reverse_pseudonymize_tool]
)

presentation_agent = Agent(
    role=presentation_agent_config["role"],
    goal=presentation_agent_config["goal"],
    backstory=presentation_agent_config["backstory"],
    verbose=presentation_agent_config.get("verbose", False),
    tools= [generate_presentation_tool]
)

# --- Create Tasks ---
read_document_task_config = tasks_config["read_document_task"]
pseudonymize_task_config = tasks_config["pseudonymize_task"]
summarize_document_task_config = tasks_config["summarize_document_task"]
reverse_pseudonymize_task_config = tasks_config["reverse_pseudonymize_task"]
create_presentation_task_config = tasks_config["create_presentation_task"]

read_document_task = Task(
    description=read_document_task_config["description"],
    expected_output=read_document_task_config["expected_output"],
    agent=reader,
    # tools=[docx_reader_tool],
)

pseudonymize_task =Task(description=pseudonymize_task_config["description"],
    expected_output=pseudonymize_task_config["expected_output"],
    agent=preprocessor_agent,
    # tools=[pseudonymize_tool],
)

summarize_document_task = Task(
    description=summarize_document_task_config["description"],
    expected_output=summarize_document_task_config["expected_output"],
    agent=summarizer,
)

reverse_pseudonymize_task =Task(description=reverse_pseudonymize_task_config["description"],
    expected_output=reverse_pseudonymize_task_config["expected_output"],
    agent=post_processor_agent,
    # tools=[reverse_pseudonymize_tool],
)

create_presentation_task = Task(
    description=create_presentation_task_config["description"],
    expected_output=create_presentation_task_config["expected_output"],
    agent=presentation_agent,
)

# --- Create the Crew ---
crew = CustomCrew(
    agents=[reader,preprocessor_agent, summarizer,post_processor_agent,presentation_agent],
    # tasks=[summarize_document_task,create_presentation_task],
    tasks=[read_document_task,pseudonymize_task, summarize_document_task,reverse_pseudonymize_task,create_presentation_task],
    process=Process.sequential,
    verbose=False
)


