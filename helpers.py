from functools import wraps
from flask import session
from itertools import zip_longest
import operator, ast


def step_recorder(step_name):
    """
    Records a Flask Session's executed funtions
    """
    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 1. First executes the original helper function
            result = func(*args, **kwargs)
            
            # 2. Initializes the list of steps in the session if it doesn't exist
            if 'applied_steps' not in session:
                session['applied_steps'] = []
            
            # 3. Creates a clean dictionary with the parameters sent by the user, ignoring any internal or default parameters.
            params = kwargs.copy()
            if args:
                params['valores_posicionais'] = list(args)
            
            # 4. Mounts a record of the step with its name, source function, and parameters.
            new_step = {
                "id": len(session['applied_steps']) + 1,
                "source_function": func.__name__,
                "action": step_name,
                "params": params
            }
            
            # Save the new step in the session (forcing Flask to register the change)
            history = session['applied_steps']
            history.append(new_step)
            session['applied_steps'] = history
            
            return result
        return wrapper
    return decorador


@step_recorder("load_file")
def load_file(source, lines_content, counted_lines):
    """Load the content of a file and return it as a string."""
    try:
        with open(source, "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file]

        for line in lines:
            lines_content.append({"content": line})
            counted_lines += 1

        return counted_lines
    except FileNotFoundError:
        return False

#DEBuGGING REPORTS LAYOUT CSS
def load_file_debugg(source):
    #print(source)
    lines_content = []
    try:
        with open(source, "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file]

        for line in lines:
            lines_content.append(line)

        return lines_content
    except FileNotFoundError:
        return False
#DEBuGGING REPORTS LAYOUT CSS


def initiate_table(query_data, created_columns_names, lines_content, source_lines, query_names):
    index_column_content = index_maker(source_lines)
    create_new_query(query_names)
    save_column_content(created_columns_names, query_data, index_column_content)
    save_column_content(created_columns_names, query_data, lines_content)
    update_total_lines(source_lines)
    return True


@step_recorder("new_index_columns")
def new_index_columns(query_data, created_columns_names, query_steps):
    num_rows = read_total_lines()
    index_column_content = index_maker(num_rows)
    save_column_content(created_columns_names, query_data, index_column_content)
    query_steps.append("new_index_columns")


#@step_recorder("index_maker")
def index_maker(source_lines):
    index_list = []
    for i in range(1,source_lines+1):
        s = str(i)
        index_list.append({"content": s})

    return index_list


#@step_recorder("save_column_content")
def save_column_content(created_columns_names, query_data, new_column):
    i = len(created_columns_names)
    column_name = f"Column_{i}"
    query_data[column_name] = new_column
    created_columns_names.append(column_name)


@step_recorder("duplicate_column")
def duplicate_column(query_data, col_to_duplicate, created_columns_names, query_steps):
    doubled_column = query_data[col_to_duplicate]
    save_column_content(created_columns_names, query_data, doubled_column)
    query_steps.append("duplicate_column")


# SPLIT_COLUMN_CONTENT's Helper function 1
def find_nth_occurrence_reverse(text, charac, n):
    """Finds the index of the Nth occurrence of a character from the RIGHT side."""
    end = len(text)
    idx = -1
    for _ in range(n):
        # rfind searches backwards from the 'end' index
        idx = text.rfind(charac, 0, end)
        if idx == -1:
            return -1  # Occurrence not found
        end = idx  # Move the end boundary to look further left next time
    return idx


# SPLIT_COLUMN_CONTENT's Helper function 2
def find_nth_occurrence_left(text, charac, n):
    """Finds the index of the Nth occurrence of a character from the LEFT side."""
    start = 0
    for _ in range(n):
        idx = text.find(charac, start)
        if idx == -1:
            return -1
        start = idx + len(charac)
    return start - len(charac)


@step_recorder("split_column_content")
def split_column_content(query_data, column_to_split, charac, position, side, created_columns_names, query_steps):
    """
    Splits text content dynamically.
    - position=NULL: splits everywhere.
    - side="left": position 4 cuts at the 4th space from the start.
    - side="right": position 1 cuts at the 1st space from the end (the last space).
    """
    column = query_data[column_to_split]
    split_all = position is None or str(position).upper() == "NULL" or position == ""
    split_rows = []
    
    for item in column:
        text = item["content"]
        
        if split_all:
            # Split everywhere -> results in multiple columns
            split_rows.append(text.split(charac))
        else:
            n = int(position)
            
            # Choose searching direction based on 'side' parameter
            if side.lower() == "end":
                idx = find_nth_occurrence_reverse(text, charac, n)
            else:
                # Fallback to the original left-to-right search helper
                idx = find_nth_occurrence_left(text, charac, n)
            
            if idx != -1:
                # Cut exactly at the index, removing the delimiter character
                left_half = text[:idx]
                right_half = text[idx + len(charac):]
                split_rows.append([left_half, right_half])
            else:
                # If occurrence doesn't exist, put everything in left, right remains empty
                split_rows.append([text, ""])

    # Transpose and save columns
    for column_parts in zip_longest(*split_rows, fillvalue=""):
        formatted_col = [{"content": text} for text in column_parts]
        save_column_content(created_columns_names,query_data, formatted_col)

    query_steps.append("split_column_content")


@step_recorder("merge_columns_content")
def merge_columns_content(query_data, columns_to_merge, separator, created_columns_names, query_steps):
    merged_column = content_merger(query_data, columns_to_merge, separator)
        
    save_column_content(created_columns_names, query_data, merged_column)
    query_steps.append("merge_columns_content")


# Helper function for merge_columns_content AND export_to_file
def content_merger(query_data, columns_to_merge, separator):
    columns = [item.strip() for item in columns_to_merge.split(',')]
    merges_lists = [query_data[col] for col in columns]
    merged_contents = []
    
    for row_data in zip(*merges_lists):
        texts = [cell["content"] for cell in row_data]
        combined_text = separator.join(texts)
        merged_contents.append({"content": combined_text})

    return merged_contents


@step_recorder("new_column_content")
def new_column_content(query_data, new_arg, new_rows, created_columns_names, query_steps):
    new_column = []

    for i in range(1, new_rows+1):
        new_column.append({"content": new_arg})

    save_column_content(created_columns_names, query_data, new_column)
    query_steps.append("new_column_content")


# SAMPLE_COLUMN_CONTENT's Helper function 1
def handler_descontinuous(sample_string):
    splitted_string = sample_string.split(",")

    offsetted_list = [int(x) - 1 for x in splitted_string]
    return(offsetted_list)


# SAMPLE_COLUMN_CONTENT's Helper function 2
def handler_continuous(sample_string):
    filled_list = [] 
    splitted_string = sample_string.split(":")

    s = int(splitted_string[0])
    e = int(splitted_string[1])

    for i in range(s-1,e):
        filled_list.append(i)

    return(filled_list)


def handler_multicontinuous(sample_string): # TODO: SAMPLE_COLUMN_CONTENT's Helper function 3
    #call continuous
    #call descontinuous n times based on continous list
        # append everything together
    print("multicontinuous")


@step_recorder("sample_column_content")
def sample_column_content(query_data, column_to_sample, selection_type, sample_list, created_columns_names, query_steps):
    sampled_column = []
    source_column = []
    sample_rows = []

    source_column = query_data[column_to_sample]

    if selection_type == 'Descontinuous':
        sample_rows = handler_descontinuous(sample_list)
        print("Descontinuous selected")

    if selection_type == 'Continuous':
        sample_rows = handler_continuous(sample_list)

    if selection_type == 'Multicontinuous':
        print("implementing multi-continuous mode")
        sample_rows = handler_multicontinuous(sample_list)

    for index in sample_rows:
        if index < len(source_column):
            row = source_column[index]
            sampled_column.append({"content": row['content']})
        else:
            print(f"Index {index} is out of bounds.")

    dif_rows_size = len(source_column) - len(sample_rows)
    for _ in range(dif_rows_size):
                   sampled_column.append({"content": "NULL"})
    
    save_column_content(created_columns_names, query_data, sampled_column)
    query_steps.append("sample_column_content")
    

@step_recorder("delete_column_content")
def delete_column_content(query_data, column, query_steps):
    if column in query_data:
        del query_data[column]
        query_steps.append("delete_column_content")

    # When the last column is deleted ...
    if not query_data:
        return 0

    return True


@step_recorder("delete_table_rows")
def delete_table_rows(query_data, units, from_the, total_lines, query_steps):
    units_int = int(units)

    if from_the.lower() == 'top':
        for column in query_data:
            for i in range(units_int-1, -1, -1):
                del query_data[column][i]

        y = total_lines - units_int
        update_total_lines(y)
        update_index_column(query_data)
        query_steps.append("delete_table_rows")
        

    if from_the.lower() == 'bottom':
        target = total_lines - units_int - 1
        tab_bot = total_lines - 1
        for column in query_data:
            for i in range(tab_bot, target, -1):
                del query_data[column][i]

        y = target+1
        update_total_lines(y)
        query_steps.append("delete_table_rows")

    return True


@step_recorder("delete_empty_rows")
def delete_empty_rows(query_data, col_empty_rows, num_rows, query_steps):
    deleted_rows = 0
    indexes_rows_to_del = []
    column_paradigmn = query_data[col_empty_rows]

    for idx, row in enumerate(column_paradigmn):
        if row['content'] == "":
            indexes_rows_to_del.append(idx)
            deleted_rows += 1
 
    for idx in reversed(indexes_rows_to_del):
        for column in query_data:
            del query_data[column][idx]

    z = num_rows - deleted_rows
    update_total_lines(z)
    update_index_column(query_data)
    query_steps.append("delete_empty_rows")


@step_recorder("delete_even_odd_rows")
def delete_even_odd_rows(query_data, every_e_o, total_lines, query_steps):
    start = 0 if every_e_o.lower() == "odd" else 1
    indexes_rows_to_del = list(range(start, total_lines, 2))
    deleted_rows = len(indexes_rows_to_del)

    for idx in reversed(indexes_rows_to_del):
        for column in query_data:
            del query_data[column][idx]

    z = total_lines - deleted_rows
    update_total_lines(z)
    update_index_column(query_data)
    query_steps.append("delete_even_odd_rows")


@step_recorder("delete_rows_with_string")
def delete_rows_with_string(query_data, column_w_string, string_to_del, total_lines, query_steps):
    deleted_rows = 0
    indexes_rows_to_del = []
    column_str_to_del = query_data[column_w_string]

    for idx, row in enumerate(column_str_to_del):
        if string_to_del in row["content"]:
            indexes_rows_to_del.append(idx)
            deleted_rows += 1

    for idx in reversed(indexes_rows_to_del):
        for column in query_data:
            del query_data[column][idx]

    z = total_lines - deleted_rows
    update_total_lines(z)
    update_index_column(query_data)
    query_steps.append("delete_rows_with_string")


@step_recorder("pick_rows")
def pick_rows(query_data, column_to_pick, num_caracteres, symbol, created_columns_names, query_steps):
    sample_column = []
    source_column = query_data[column_to_pick]

    operators = {
        ">": operator.gt,
        "<": operator.lt,
        "==": operator.eq,
        "<>": operator.ne,  # Convert the SQL format '<>' to 'different' (!=)
        "!=": operator.ne
    }

    comparation = operators.get(symbol)

    for rows in source_column:
        content = rows["content"]
        if comparation(len(content), int(num_caracteres)):
            sample_column.append({"content": content})
#TODO : Implement a calculated column(s) fuction using this PICK_ROWS using the commented below code as a base for the new function.
#        else:
#            sample_column.append({"content": "NULL"})

    i = len(source_column)
    j = len(sample_column)

    # Complete the sample_column with "NULL" for the remaining rows to match the original column length
    for idx in range(j, i):
        sample_column.append({"content": "NULL"})

    save_column_content(created_columns_names, query_data, sample_column)
    query_steps.append("pick_rows")


#@step_recorder("update_total_lines")
def update_total_lines(x):
    global total_lines
    total_lines = x
    return total_lines


#@step_recorder("read_total_lines")
def read_total_lines():
    y = total_lines
    return y


#@step_recorder("update_index_column")
def update_index_column(query_data):
    index_column = next(iter(query_data))
    if index_column == "Column_0":
        for idx, _ in enumerate(query_data[index_column]):
            query_data[index_column][idx] = {"content": idx + 1}


@step_recorder("create_new_query")
def create_new_query(query_names):
    query_name = []
    i = len(query_names)
    query_name = f"Query_{i}"
    query_names.append(query_name)


def save_query_file(session_steps, filename): # DEBBUGING
    commands = []
    # save the json in a txt file
    with open("systemQ/saved_queries_session.txt", "w") as f:
        for step in session_steps:
            f.write(f"{step}\n")
            

    for step in session_steps:
        values = step['params'].get('valores_posicionais', [])

        columns = []
        variables = []
        for item in values:
            if isinstance(item, dict):
                for dictionary in item.keys():
                    columns.append(dictionary)
            else:
                if isinstance(item, (str, int)):
                    variables.append(item)

        commands.append(f"{step['source_function']};{columns};{variables}")


    with open("systemQ/saved_queries_trimmed.txt", "w") as f:
            for command in commands:
                f.write(f"{command}\n")

    query_script_writer(commands, filename)


# QUERY_SCRIPT_WRITER's Helper function 0
# Adds quotes around strings but leaves integers as is
def quote_str_vars(val):
    return val if val.isdigit() else f"'{val}'"


# QUERY_SCRIPT_WRITER's Helper function 1
def quote_all_vars(val):
    return f"'{val}'"


# QUERY_SCRIPT_WRITER's Helper function 2
def clean_list_string(raw_str):
        if not raw_str or raw_str == '[]':
            return []
        cleaned = raw_str.replace('[', '').replace(']', '').replace("'", "").strip()
        return [item.strip() for item in cleaned.split(',') if item.strip()]


# QUERY_SCRIPT_WRITER's Helper function 2.5 Study to solve WHEN on of the vars contains space ' '
def simpler_clean_list_string(raw_str):
        if not raw_str or raw_str == '[]':
            return []
    
        # Converte a string de forma segura para uma lista real do Python
        return ast.literal_eval(raw_str)


# QUERY_SCRIPT_WRITER's Helper function 3
def cmd_line_merge_col_treat(variables):
    if not variables:
        return ""

    columns_str = ", ".join(str(col) for col in variables[:-1])
    separator = str(variables[-1])

    return f"{columns_str!r}, {separator!r}"


def get_n_vars(str_variables, n_var):
    parsed_items = []
    if not str_variables:
        return ""
            
    parsed_items = str_variables.split(',')
    variable = ",".join(parsed_items[:n_var])
    return variable


def query_script_writer(applied_steps, filename):
    script_name = f'user/scripts/saved/{filename}'
    script_text = []

    for step in applied_steps:
    
        # Should rearrenge the "pipe-up" :  "def save_query_file" AND ... (*)
        part = step.strip().split(';')
        function_name, vars = part[0], part[2] # (*) Deprecated : (cols = part[1])

        if function_name == 'split_column_content':
            variables = simpler_clean_list_string(vars)
        else:
            variables = clean_list_string(vars)

        # Variables pass through the filter: numbers remain as is, text/operators get quotes
        if function_name == "delete_rows_with_string": # exception for variables for "delete_rows_with_string"
            var_repr = ", ".join([quote_all_vars(v) for v in variables])
        elif function_name == "merge_columns_content":
            var_repr = cmd_line_merge_col_treat(variables)
        else:
            var_repr = ", ".join([quote_str_vars(v) for v in variables])
        # Variables pass through the filter: numbers remain as is, text/operators get quotes
        #if function_name == "delete_rows_with_string": # exception for variables for "delete_rows_with_string"
        #    var_repr = ", ".join([quote_all_vars(v) for v in variables])
        #else:
        #    var_repr = ", ".join([quote_str_vars(v) for v in variables])
        if function_name == "delete_empty_rows":
            var_repr = get_n_vars(var_repr, 1)
        if function_name == "delete_rows_with_string":
            var_repr = get_n_vars(var_repr, 2)
        #if function_name == "merge_columns_content":
        #    var_repr = cmd_line_merge_col_treat(var_repr)
        if function_name == "delete_even_odd_rows":
            var_repr = get_n_vars(var_repr, 1)
        if function_name == "new_column_content":
            var_repr = get_n_vars(var_repr, 1)
        if function_name == "delete_table_rows":
            var_repr = get_n_vars(var_repr, 2)
        if function_name == "sample_column_content":
            col_name = quote_str_vars(variables[0])
            list_type = variables[1]
            if list_type == "Descontinuous":
                indices = ", ".join(str(v) for v in variables[2:])
                var_repr = f"{col_name}, '{list_type}', '{indices}'"
            else:
                var_repr = ", ".join([quote_str_vars(v) for v in variables])

        codes = {
            # System functions:
            "create_new_query": f"#{function_name}(query_names)",
            "load_file": f"#{function_name}({var_repr})",
            # Column functions :
            "new_index_columns": f"{function_name}(query_data, created_columns_names, query_steps)",
            "new_column_content": f"{function_name}(query_data, {var_repr}, total_lines ,created_columns_names, query_steps)",
            "duplicate_column": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)",
            "sample_column_content": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)",
            "split_column_content": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)",
            "merge_columns_content": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)",
            "delete_column_content": f"{function_name}(query_data, {var_repr}, query_steps)",
            "pick_rows": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)",
            # Rows functions :
            "delete_empty_rows": f"{function_name}(query_data, {var_repr}, total_lines, query_steps)",
            "delete_even_odd_rows": f"{function_name}(query_data, {var_repr}, total_lines, query_steps)",
            "delete_rows_with_string": f"{function_name}(query_data, {var_repr}, total_lines, query_steps)",
            # Table functions
            "delete_table_rows": f"{function_name}(query_data, {var_repr}, total_lines, query_steps)"
            #"?": f"{function_name}(query_data, {var_repr}, created_columns_names, query_steps)"
        }

        translation = codes.get(function_name, f"# NOT MAPPED ! : Function : {function_name}")
        script_text.append(translation)

    writer(script_text, script_name)
    return True


def export_to_file(query_data, export_filename='exported_query'):
    #if not export_filename:
    #    export_filename = "exported_query"

    file_name = filepath_cleaner(export_filename)

    export_path = f"user/exports/{file_name}_res"
    columns_names = []
    separator = "|"
    for col_name in query_data:
        columns_names.append(f"{col_name}")
        columns_to_merge = list_to_clean_string(columns_names)

    query_content = content_merger(query_data, columns_to_merge, separator)

    cleaned_query_content = []
    for rows in query_content:
        cleaned_query_content.append(f"{rows['content']}")

    saved_lines = writer(cleaned_query_content, export_path)
    return saved_lines

   
def clear_query_table_data(
        query_data, created_columns_names, lines_content, source_lines, script_total_lines,query_names, query_steps
        ):
    update_total_lines(0)
    query_data.clear()
    created_columns_names.clear()
    lines_content.clear()
    query_names.clear()
    query_steps.clear()
    script_total_lines = 0
    source_lines = 0
    return True


def writer(source_data, output_name):
    output_file_name = f"{output_name}.txt"
    lines_count = 0

    with open(output_file_name, "w") as f:
        for lines in source_data:
            f.write(f"{lines}\n")
            lines_count += 1

    return lines_count, output_file_name


def filepath_cleaner(fullpath):
    name_type = fullpath.rsplit('/', 1)[-1]
    name = name_type.rsplit('.', 1)[-2]
    return name


def list_to_clean_string(list_to_clean):
    if not list_to_clean:
        return ""
    cleaned_list = str(list_to_clean).replace('[', '').replace(']', '').replace("'", "")
    return cleaned_list

