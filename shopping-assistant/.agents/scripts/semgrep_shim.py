import sys
import os
import re
import yaml

def main():
    config_path = ".semgrep/rules.yaml"
    if not os.path.exists(config_path):
        config_path = "shopping-assistant/.semgrep/rules.yaml"
        if not os.path.exists(config_path):
            print("Error: Config .semgrep/rules.yaml not found.", file=sys.stderr)
            sys.exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        rule = config["rules"][0]
        pattern_str = rule["pattern-regex"]
        error_msg = rule["message"]
    except Exception as e:
        print(f"Error parsing semgrep rules config: {e}", file=sys.stderr)
        sys.exit(1)

    pattern = re.compile(pattern_str)

    # Get files passed by pre-commit
    files_to_scan = sys.argv[1:]

    # If no files passed as arguments, scan all python files in app/
    if not files_to_scan:
        for root, _, files in os.walk("app"):
            for file in files:
                if file.endswith(".py"):
                    files_to_scan.append(os.path.join(root, file))

    findings = 0
    for file_path in files_to_scan:
        if not os.path.exists(file_path):
            continue
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            matches = list(pattern.finditer(content))
            for match in matches:
                # Find line number of the match
                start_char = match.start()
                line_no = content[:start_char].count('\n') + 1
                matched_text = match.group()

                print(
                    f"\n[SEMGREP SECURITY FINDING] in {file_path}:{line_no}\n"
                    f"  Rule: {rule['id']}\n"
                    f"  Severity: {rule.get('severity', 'ERROR')}\n"
                    f"  Message: {error_msg}\n"
                    f"  Matched Code: '{matched_text}'\n",
                    file=sys.stderr
                )
                findings += 1
        except Exception as e:
            print(f"Error scanning {file_path}: {e}", file=sys.stderr)

    if findings > 0:
        print(f"\nSemgrep Scan Failed: Found {findings} security vulnerabilities.", file=sys.stderr)
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
