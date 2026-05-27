"""CloudWatch-compatible logging handler for the travel agent."""

import logging
import json
from datetime import datetime, timezone


# Configure logger
logger = logging.getLogger("travel-agent")
logger.setLevel(logging.INFO)

# Console handler with formatting
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
formatter = logging.Formatter(
    "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


class TravelAgentLoggingHandler:
    """
    Callback handler that logs tool calls and agent activity.

    Integrates with CloudWatch when deployed on AWS, and logs
    to console for local development.
    """

    def __init__(self):
        self.tool_calls = []
        self.errors = []

    def on_tool_start(self, tool_name: str, tool_input: dict) -> None:
        """Log when a tool is about to be called."""
        logger.info(f"[Tool Call] {tool_name}")
        logger.debug(f"  Input: {json.dumps(tool_input, indent=2)}")
        self.tool_calls.append(
            {
                "tool": tool_name,
                "input": tool_input,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "started",
            }
        )

    def on_tool_end(self, tool_name: str, tool_output: dict) -> None:
        """Log when a tool completes successfully."""
        logger.info(f"  ✓ {tool_name} completed")
        # Update the last matching tool call
        for call in reversed(self.tool_calls):
            if call["tool"] == tool_name and call["status"] == "started":
                call["status"] = "completed"
                break

    def on_error(self, error: Exception) -> None:
        """Log errors."""
        logger.error(f"  ✗ Error: {str(error)}")
        self.errors.append(
            {
                "error": str(error),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    def get_summary(self) -> dict:
        """Get a summary of all tool calls and errors."""
        return {
            "total_tool_calls": len(self.tool_calls),
            "errors": len(self.errors),
            "tools_used": [c["tool"] for c in self.tool_calls],
        }
