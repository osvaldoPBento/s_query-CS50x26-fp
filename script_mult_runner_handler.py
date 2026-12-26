from helpers import load_file, initiate_table, export_to_file, clear_query_table_data, filepath_cleaner, writer
from script_mult_runner import run_script_mult

def mult_file_handler(
        query_data, created_columns_names, query_steps, query_names, 
        lines_content, source_lines, list_of_files, script_total_lines, script_name):
    mult_run_report = []
    report_name = "user/reports/report_001"
    file_count = len(list_of_files)
    total_lines_in = 0
    total_lines_out = 0

    for file in list_of_files:
        if file.startswith('user'): # TRICK till REARRENGE the PATHS MESS
            current_filepath = file
        else:
            current_filepath = f"user/{file}" # SUBS LINE ABOVE
        #current_filepath = file
        file_source_lines = load_file(current_filepath, lines_content, source_lines)
        initiate_table(query_data, created_columns_names, lines_content, file_source_lines, query_names)
        run_script_mult(query_data, created_columns_names, source_lines, query_steps, script_name)
        file_lines_export, export_name = export_to_file(query_data, file)
        wrote_name = export_name.split('/', 1)[-1].split('/', 1)[-1]
        file_name = file.rsplit('/', 1)[-1]
        mult_run_report.append(f"File: {file_name}, with: {file_source_lines}, Proceesed! Saved as: {wrote_name} with: {file_lines_export} lines")
        clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)
        total_lines_in = total_lines_in + file_source_lines
        total_lines_out = total_lines_out + file_lines_export

    mult_run_report.append(f"\nScript Multiple Files Finished ! Total files: {file_count}, Total_lines: {total_lines_in} Reduced to: {total_lines_out}")
    writer(mult_run_report, report_name)
    return mult_run_report