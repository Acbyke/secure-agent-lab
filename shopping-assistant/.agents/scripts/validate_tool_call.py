import sys
import json

def main():
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            sys.exit(0)

        try:
            data = json.loads(raw_input)
        except json.JSONDecodeError:
            print("Warning: Hook received invalid JSON", file=sys.stderr)
            sys.exit(0)

        # Retrieve the tool arguments
        arguments = data.get("arguments", {})
        if not isinstance(arguments, dict):
            arguments = {}

        # run_command's argument is 'CommandLine'
        command_line = arguments.get("CommandLine", "")

        # Fallbacks for robustness across different agent payload formats
        if not command_line:
            command_line = data.get("tool_input", {}).get("CommandLine", "")
        if not command_line:
            command_line = data.get("CommandLine", "")

        command_lower = str(command_line).lower().strip()

        # Dangerous destructive patterns
        destructive_patterns = [
            "rm -rf /",
            "rm -fr /",
            "rm -rf *",
            "rm -fr *",
            "format c:",
            "mkfs",
        ]

        for pattern in destructive_patterns:
            if pattern in command_lower:
                print(
                    f"Security Block: The command '{command_line}' was blocked because it contains the destructive pattern '{pattern}'.",
                    file=sys.stderr
                )
                sys.exit(2)  # Exit code 2 blocks the agent's tool call

        sys.exit(0)

    except Exception as e:
        print(f"Error in hook validation: {e}", file=sys.stderr)
        sys.exit(0)  # Fail open for safety of the agent execution pipeline

if __name__ == "__main__":
    main()
