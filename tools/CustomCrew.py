from crewai import Crew

class CustomCrew(Crew):
    def kickoff(self, inputs=None):
        print("👋 Crew mission starting...\n")

        for task in self.tasks:
            print(f"🧩 Task: {task.description.strip().splitlines()[0]}")
            print(f"   ↳ Agent: {task.agent.role}\n")

        result = super().kickoff(inputs)

        print("\n🎉 Crew mission completed!\n")
        return result
