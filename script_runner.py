import helpers
from helpers import read_total_lines


def run_script(query_data, created_columns_names, total_lines ,query_steps):
    in_script_total_lines = total_lines

    with open("user/scripts/saved/autoSaved.txt", "r") as f:
        script_lines = f.readlines()

    context = {name: getattr(helpers, name) for name in dir(helpers) if not name.startswith('_')}
    context['query_data'] = query_data
    context['created_columns_names'] = created_columns_names
    context['query_steps'] = query_steps

    # Execute each line of the script
    for line in script_lines:
        line = line.strip()
        if line and not line.startswith("#"):  # Ignore empty lines and comments
            #print(f"Executing: {line}")  # For debugging purposes
            context['total_lines'] = in_script_total_lines
            exec(line, context)
            in_script_total_lines = read_total_lines()  # Update total_lines after each execution
