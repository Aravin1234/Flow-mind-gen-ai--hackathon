from mcp.firestore_mcp import FirestoreMCP
import re

class NotesAgent:
    def __init__(self):
        self.mcp = FirestoreMCP()

    def execute(self, instruction: str, user_id: str) -> dict:
        # Try to extract a title from "titled X with: Y" or "title: X"
        title = "FlowMind Note"
        content = instruction

        titled_match = re.search(r'titled?\s+"?([^"with:]+)"?\s*with[:\s]', instruction, re.IGNORECASE)
        if titled_match:
            title = titled_match.group(1).strip().rstrip(":")
            content_start = titled_match.end()
            content = instruction[content_start:].strip()
        elif ":" in instruction:
            parts = instruction.split(":", 1)
            if len(parts[0]) < 60:
                title = parts[0].replace("Save a note", "").replace("save a note", "").strip()
                content = parts[1].strip()
            if not title:
                title = "FlowMind Note"

        note = self.mcp.create_note(
            user_id=user_id,
            title=title,
            content=content
        )
        return {
            "agent": "notes_agent",
            "action": "note_created",
            "note": note
        }
