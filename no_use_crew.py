from typing import Callable

class CrewRunner:
    def __init__(self, agents, tasks):
        self.agents = agents
        self.tasks = tasks

    async def run_and_report(self, progress_callback: Callable):
        results = {}

        for task_name, task in self.tasks.items():

            agent = self.agents[task['agent']]
            tool  = task.get("tools", None)

            # execute agent work
            output = await agent.run_task(task, tool, prev_results=results)
            results[task_name] = output

            # 🔥 CALLBACK AFTER EACH STEP
            await progress_callback({
                "task": task_name,
                "status": "completed",
                "result": output
            })

        return results
