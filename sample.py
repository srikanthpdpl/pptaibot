import sys
import io
import logging
from contextlib import redirect_stdout
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool

# Optional: still good to filter log noise
class FilterToolLogs(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        return not ("Tool Input" in msg or "Agent Final Answer" in msg)

logging.getLogger("crewai.agent").addFilter(FilterToolLogs())


# Custom Crew for token streaming
class CustomCrew(Crew):
    def handle_llm_stream_chunk(self, chunk: str):
        """Stream tokens nicely without extra noise."""
        print(chunk, end="")  # Only token stream, no filtering needed here


def run_filtered_crew(crew, **inputs):
    """Run the crew while hiding internal CrewAI prints like Tool Input / Final Answer."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        result = crew.kickoff(inputs=inputs)
    # Filter CrewAI’s hardcoded prints
    clean_output = []
    for line in buffer.getvalue().splitlines():
        if line.strip().startswith("Tool Input"):
            continue
        if line.strip().startswith("Agent Final Answer"):
            continue
        clean_output.append(line)
    print("\n".join(clean_output))
    return result


# Tools and Agents
search_tool = SerperDevTool()

researcher = Agent(
    role="Researcher",
    goal="Find trends about AI in 2025.",
    backstory="You are curious and detail-oriented.",
    tools=[search_tool],
    verbose=True,
    memory=True,
)

writer = Agent(
    role="Writer",
    goal="Write a short article about AI in 2025.",
    backstory="You craft engaging content.",
    tools=[search_tool],
    verbose=True,
    memory=True,
)

# Tasks
research_task = Task(
    description="Find major AI trends for 2025.",
    expected_output="A summary of top 3 AI trends.",
    agent=researcher,
)

write_task = Task(
    description="Write a blog post summarizing the trends.",
    expected_output="A 3-paragraph article.",
    agent=writer,
)

# Crew
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
)

# Run with filtering
result = run_filtered_crew(crew, topic="AI in 2025")

print("\n\n=== Final Output ===")
print(result)
