"""
s_query — Browser-based 'ETL' Data Transformation Engine
Author: Osvaldo P. Bento
Repository: https://github.com/osvaldoPBento/s_query-CS50x26-fp
License: MIT
"""
import json
import os
import io
import zipfile
from pathlib import Path, PurePosixPath
from datetime import datetime
from flask import Flask, jsonify, session , render_template, redirect, request, abort, send_from_directory, url_for, send_file
from flask_session import Session
from werkzeug.utils import secure_filename
from helpers import (
    load_file, split_column_content, merge_columns_content, 
    delete_column_content, new_column_content, sample_column_content, 
    delete_table_rows, read_total_lines, delete_empty_rows, 
    delete_even_odd_rows, delete_rows_with_string, pick_rows,
    duplicate_column, save_query_file, new_index_columns, export_to_file,
    list_to_clean_string, initiate_table, clear_query_table_data, load_file_debugg
)
from script_mult_runner import run_script_mult
from script_mult_runner_handler import mult_file_handler
from folderLooker import list_folder_files

# Configure application
app = Flask(__name__)

ROOT_DIR =  Path(app.root_path)
USER_DIR = ROOT_DIR/'user'
SCRIPTS_DIR = USER_DIR/'scripts/saved'
EXPORTS_DIR = USER_DIR/'exports'
REPORTS_DIR = USER_DIR/'reports'
UPLOADS_DIR = USER_DIR/'uploads'

USER_DIR.mkdir(parents=True, exist_ok=True)
SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Secret key is necessary to encrypt the user's session data
app.secret_key = 'secret_key_for_session_encryption'

app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_FILE_DIR"] = ROOT_DIR/'flask_session'
app.config["SESSION_PERMANENT"] = False


Session(app)

# Global variables
global filepath, script_total_lines, source_lines, lines_content, scripts_saved, report_holder, empty_table_flag, reports_saved
script_total_lines = 0 # total lines in the script file
source_lines = 0 # total lines in the source file
checked_columns_size = 0 # count of selected columns per function called
query_data = {} #  record of all the new column 'added' to the model
query_steps = [] #  record of all the steps applied to the data
query_names = [] #  record of all saved queries in the database
lines_content = [] #  Stores the entire data in the file source
created_columns_names = [] # History of all columns created in the session


@app.route('/', methods=['GET','POST'])
def index():
    session.clear() # This is here for DEBUG purposes
    global filepath, script_total_lines, source_lines, lines_content
    clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)
    filepath =''
    if request.method == 'GET':
        return render_template('index.html')
    
    if request.method == 'POST':        
        clicked_action = request.form.get('action')
        if clicked_action:
            if clicked_action == 'folderViwer':
                return redirect(url_for('view_folder'))


@app.route('/uploader', methods=['GET', 'POST'])
def upload_file():
    message = None

    if 'uploaded_files' not in session:
        session['uploaded_files'] = []
        
    if request.method == 'POST':
        uploaded_list = request.files.getlist('files')
        saved_names = []

        for file in uploaded_list:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                save_path = Path(UPLOADS_DIR/filename)
                file.save(save_path)
                saved_names.append(filename)

        if saved_names:
            session['uploaded_files'] = session['uploaded_files'] + saved_names
            #message = f"Successfully uploaded {len(saved_names)} file(s): {', '.join(saved_names)}"
        else:
            #message = 'No valid files selected.'
            filename = secure_filename(file.filename)
            save_path = Path(UPLOADS_DIR/filename)
            file.save(save_path)
            
            #message = f'Successfully uploaded: {filename}'

    return redirect(url_for('view_folder', REQ_PATH='uploads'))


@app.route('/fileFolder', defaults={'REQ_PATH': ''}, methods=['GET', 'POST'])
@app.route('/fileFolder/<path:REQ_PATH>', methods=['GET', 'POST'])
def view_folder(REQ_PATH):
    global scripts_saved
    scripts_saved = list_folder_files(SCRIPTS_DIR)

    if request.method == "GET":
        abs_path = USER_DIR/REQ_PATH
        if not abs_path.is_relative_to(USER_DIR) or not abs_path.exists():
            return abort(404)

        if abs_path.is_file():
            return send_from_directory(abs_path.parent, abs_path.name)

        items = []
        for item in abs_path.iterdir():
            if item.name.startswith('.'):
                continue
            item_rel_path = item.relative_to(USER_DIR).as_posix()
            items.append({
                'name': item.name,
                'is_dir': item.is_dir(),
                'rel_path': item_rel_path
            })
        parent_path = None
        if REQ_PATH and REQ_PATH.strip('/'):
            parent_dir = PurePosixPath(REQ_PATH.strip('/')).parent
            parent_path = "" if parent_dir == PurePosixPath('.') else parent_dir.as_posix()
        return render_template('folderViewer.html', items=items, current_path=REQ_PATH, parent_path=parent_path, scripts_saved=scripts_saved)


    if request.method == 'POST':
        chosen_script = request.form.get('dropdown_selection')
        global filepath, lines_content, source_lines
        clicked_action = request.form.get('action')
        selected_files_list = request.form.getlist('selected')
        sel_list_size = len(selected_files_list)

        if clicked_action:
            if sel_list_size < 1:
                print("[INFO]: TODO! Message User to choose at least one File for this function/flow")
                return redirect(url_for('view_folder', REQ_PATH=REQ_PATH))
            else:
                if (clicked_action == 'import_file') & (sel_list_size == 1):
                    filepath = f"user/{selected_files_list[0]}"
                    source_lines = load_file(filepath, lines_content, source_lines)
                    initiate_table(query_data, created_columns_names, lines_content, source_lines, query_names)
                    return redirect(url_for('preview'))
                if (clicked_action == 'import_file') & (sel_list_size != 1):
                    print("[INFO]: TODO! Message User to choose just ONE FILE for this function/flow")
                    return redirect(url_for('view_folder', REQ_PATH=REQ_PATH))
                if clicked_action == 'run_script_m':
                    report = mult_file_handler(
                        query_data, created_columns_names, query_steps, query_names, 
                        lines_content, source_lines, selected_files_list, script_total_lines, chosen_script
                    )
                    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                    report_filename = f"report_{timestamp}.txt"
                    file_path = os.path.join(REPORTS_DIR, report_filename)
                    
                    # Save each item in the list as a line in the file
                    with open(file_path, 'w', encoding='utf-8') as f:
                        for line in report:
                            f.write(f"{line.rstrip()}\n")
                            
                    return redirect(url_for('report_page', report_id=report_filename))
                if clicked_action == 'download_file':
                    if not selected_files_list:
                        return redirect(url_for('file_folder', REQ_PATH=REQ_PATH))

                    target_dir = USER_DIR

                    if sel_list_size == 1:
                        safe_name = selected_files_list[0]
                        return send_from_directory(target_dir, safe_name, as_attachment=True)

                    memory_zip = io.BytesIO()
                    with zipfile.ZipFile(memory_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
                        for fname in selected_files_list:
                            safe_name = fname
                            file_path = target_dir / safe_name
                            zf.write(file_path, arcname=safe_name)
                    memory_zip.seek(0)
                    return send_file(memory_zip, mimetype='application/zip', as_attachment=True, download_name='downloaded_files.zip')
    else:
        return redirect(url_for('view_folder', REQ_PATH=REQ_PATH))


@app.route('/reports', defaults={'report_id': ''}, methods=['GET', 'POST'])
@app.route('/reports/<report_id>', methods=['GET', 'POST'])
@app.route('/reports-views', defaults={'report_id': ''}, methods=['GET', 'POST'])
def report_page(report_id):
    global reports_saved
    reports_saved = list_folder_files(USER_DIR/REPORTS_DIR)
    report_data = []
    
    if report_id:
        safe_filename = os.path.basename(report_id)
        file_path = os.path.join(REPORTS_DIR, safe_filename)
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                report_data = [line.rstrip('\n') for line in f.readlines()]


    if request.method == 'GET':
        return render_template('reports.html', report_file=report_data, reports_saved=reports_saved)

    if request.method == 'POST':
        clicked_action = request.form.get('action')
        if clicked_action == 'returnIndex':
            return redirect(url_for('index'))
        if clicked_action == 'folderViwer':
            return redirect(url_for('view_folder'))
        #writer(report_holder, report_from_Holder) # TODO:DOING
        if clicked_action == 'view_report':
            report_name = request.form.get('SelectedReport')
            report_data_debug = load_file_debugg(f"user/reports/{report_name}")
            return render_template('reports.html', report_file=report_data_debug, reports_saved=reports_saved)


@app.route('/preview', methods=['GET','POST'])
def preview():
    if request.method == 'GET':
        return render_template('preview.html', query_data=query_data, total_lines=source_lines, 
                               query_steps=query_steps, query_names=query_names, file_content=lines_content, 
                               file_lines=source_lines, filepath=filepath, scripts_saved=scripts_saved
                               )

    if request.method == 'POST':
        preview_f_name = []
        clicked_action = request.form.get('action')
        script_name = request.form.get('runQueryName')
        preview_f_name.append(request.form.get('previewed_file'))
        if clicked_action == 'run_script':
            report_data = runScript_m(preview_f_name, script_name)
            reports_saved = list_folder_files(USER_DIR/REPORTS_DIR)
            return render_template('reports.html', report_file=report_data, reports_saved=reports_saved)


# TODO: Migrate this DEF to HELPERS after solving the similar variables in IT's BOTH FUNCTIONS
def runScript_m(selected_files_list, chosen_script):
    clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)
    report_data = mult_file_handler(query_data, created_columns_names, query_steps, query_names, lines_content, source_lines, selected_files_list, script_total_lines, chosen_script)
    return report_data


@app.route('/editorPage', methods=['GET','POST'])
def editorPage():
    global scripts_saved, empty_table_flag
    if request.method == 'GET':
        empty_table_flag = num_rows = read_total_lines()
        query_steps.append("load_file")
        return render_template('editorPage.html', query_data=query_data, total_lines=num_rows, query_steps=query_steps, query_names=query_names, scripts_saved=scripts_saved)
    
    if request.method == 'POST':
        # 1. Identify which button was clicked
        clicked_action = request.form.get('action')
        # Works without COLUMN(S)
        if clicked_action:
            checked_columns = request.form.getlist('checked_col')
            if not checked_columns:
                if clicked_action == 'returnIndex':
                    clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)
                    return redirect(url_for('index'))
                if clicked_action == 'del_Even_Odd':
                    every_e_o = request.form.get('EvenOddRows')
                    num_rows = read_total_lines()
                    delete_even_odd_rows(query_data, every_e_o, num_rows, query_steps)
                if clicked_action == 'del_rows':
                    units = request.form.get('delUnits')
                    from_the = request.form.get('delAt')
                    num_rows = read_total_lines()
                    delete_table_rows(query_data, units, from_the, num_rows, query_steps)
                if clicked_action == 'new_index_col':
                    new_index_columns(query_data, created_columns_names, query_steps)
                if clicked_action == 'new_col':             
                    new_arg = request.form.get('newArg')
                    num_rows = read_total_lines()
                    new_column_content(query_data, new_arg, num_rows, created_columns_names, query_steps)
                if clicked_action == 'save_query':
                    session_steps = session.get('applied_steps', [])
                    save_q_steps = request.form.get('saveQuerySteps')
                    save_query_file(session_steps, save_q_steps)
                    scripts_saved = list_folder_files(SCRIPTS_DIR)
                if clicked_action == 'run_script':
                    run_this_query = request.form.get('runQueryName')
                    num_rows = read_total_lines()
                    run_script_mult(query_data, created_columns_names, num_rows ,query_steps, run_this_query)
                if clicked_action == 'export_file':
                    if query_data:
                        save_w_table = request.form.get('saveWork')
                        formated_name = f'abc/{save_w_table}.abc'
                        export_to_file(query_data, formated_name)
                    else:
                        print("[TODO]:Empty Work TABLE - No need to save")
                if clicked_action == 'clear_query_table_data':
                    clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)
            # 2. Get the checked column  Works with one selected COLUMN # TODO? MAYBE those buttons should be handle with CASE
            if checked_columns:
                checked_columns_size = len(checked_columns)
                if checked_columns_size == 1:
                    work_column = checked_columns[0]
                    if clicked_action == 'del_col':
                        empty_table_flag = delete_column_content(query_data, work_column, query_steps)
                    if (clicked_action == 'picker_rows'):
                        num_caracteres = request.form.get('pickRowsWhen')
                        symbol = request.form.get('compSymbol')
                        num_rows = read_total_lines()
                        pick_rows(query_data, work_column, num_caracteres, symbol, created_columns_names, query_steps)
                    if (clicked_action == 'del_Row_With'):
                        string_to_del = request.form.get('delWithString')
                        num_rows = read_total_lines()
                        delete_rows_with_string(query_data, work_column, string_to_del, num_rows, query_steps)
                    if (clicked_action == 'del_empty_rows'):
                        num_rows = read_total_lines()
                        delete_empty_rows(query_data, work_column, num_rows, query_steps)
                    if (clicked_action == 'doub_col'):
                        duplicate_column(query_data, work_column, created_columns_names, query_steps)
                    if (clicked_action == 'split_col'):
                        charac = request.form.get('splitArg')
                        position = request.form.get('splitPos')
                        direction = request.form.get('splitFrom')
                        split_column_content(query_data, work_column, charac, position, direction, created_columns_names, query_steps)
                    if (clicked_action == 'samp_col'):
                        selection_type = request.form.get('selec_type')
                        sample_list = request.form.get('rowsList')
                        sample_column_content(query_data, work_column, selection_type, sample_list, created_columns_names, query_steps)
                if checked_columns_size >= 2:
                    work_columns = list_to_clean_string(checked_columns)
                    if clicked_action == 'merge_col':
                        sep_arg = request.form.get('mergeArg')
                        merge_columns_content(query_data, work_columns, sep_arg, created_columns_names, query_steps)
        if empty_table_flag == 0:
            clear_query_table_data(query_data, created_columns_names, lines_content, source_lines, script_total_lines, query_names, query_steps)

    t_rows = read_total_lines()
    return render_template('/editorPage.html', query_data=query_data, total_lines=t_rows, query_steps=query_steps, query_names=query_names, scripts_saved=scripts_saved)


if __name__ == '__main__':
    app.run(debug=True)
#    app.run(host='0.0.0.0', port=5000, debug=False)
