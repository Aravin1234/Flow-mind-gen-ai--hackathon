from mcp.firestore_mcp import FirestoreMCP
from datetime import datetime

class TaskAgent:
    def __init__(self):
        self.mcp = FirestoreMCP()

    def execute(self, instruction: str, user_id: str) -> dict:
        instruction_lower = instruction.lower()

        if any(w in instruction_lower for w in ["create", "add", "make"]):
            # Parse individual tasks from the instruction
            # Remove common prefixes
            content = instruction
            for prefix in ["create tasks:", "create task:", "add tasks:", "add task:", "create:", "tasks:"]:
                if content.lower().startswith(prefix):
                    content = content[len(prefix):]
                    break

            # Split by comma or newline to get individual tasks
            raw_items = [t.strip() for t in content.replace("\n", ",").split(",")]
            task_titles = [t.lstrip("-•123456789. ").strip() for t in raw_items if len(t.strip()) > 3]

            # Deduplicate and limit to 10
            task_titles = list(dict.fromkeys(task_titles))[:10]

            if not task_titles:
                task_titles = [instruction.strip()]

            tasks_created = []
            for title in task_titles:
                priority = "high" if any(w in title.lower() for w in ["urgent", "critical", "asap"]) else "medium"
                task = self.mcp.create_task(
                    user_id=user_id,
                    title=title,
                    priority=priority
                )
                tasks_created.append(task)

            return {
                "agent": "task_agent",
                "action": "created_tasks",
                "count": len(tasks_created),
                "tasks": tasks_created
            }

        elif any(w in instruction_lower for w in ["list", "get", "show", "fetch"]):
            tasks = self.mcp.get_tasks(user_id=user_id)
            return {
                "agent": "task_agent",
                "action": "retrieved_tasks",
                "count": len(tasks),
                "tasks": tasks
            }

        return {"agent": "task_agent", "action": "no_op", "instruction": instruction}
