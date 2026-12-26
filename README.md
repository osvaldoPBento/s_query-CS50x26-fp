# s_query
#### Video Demo: https://youtu.be/uvuYOZmCIXo?si=a0iqvWCJ0CJGGvEj

**s_query** is a browser-based data transformation engine (the **T** in ETL) built as a final project for **CS50x 2026**. Inspired by Microsoft Power Query, it allows users to ingest raw `.txt` files, apply visual step-by-step tabular transformations, save reusable transformation scripts, and batch-process multiple files without desktop dependencies.

---

## Why I Built `s_query`

* **Practical Problem-Solving:** I needed to clean and analyze large batches of `.txt` files at work without access to desktop ETL tools like Power Query. Building a reusable, browser-based tool solved a real daily bottleneck while keeping me motivated through a complex build.
* **CS50x Requirements:** Designed to be multi-platform and accessible to non-technical users through a clean GUI, built strictly using core CS50 web technologies (Python, Flask, JavaScript, HTML, and CSS).
* **Batch Automation:** Instead of repeating manual edits across dozens of files, `s_query` lets you transform one "guide file" visually, export the steps as a script, and batch-execute that script across all remaining files.

---

## Tech Stack & Roadmap

* **Current Stack:** Python 3, Flask, Jinja2, JavaScript (ES6+), HTML5, CSS3
* **Supported Formats:** `.txt`
* **Future Roadmap:** C (performance-critical parsing), SQL (persistent storage), and support for `.csv`, `.json`, `.xml`, and `.pdf`.

---

## Architecture & Pipeline

The application uses a decoupled client-server architecture where UI interactions serialize into Python helper calls executed against an in-memory, column-oriented dictionary (`query_data`).

1. **Ingestion:** Uploaded `.txt` files are parsed into `query_data` (`Column_0`, `Column_1`, etc.), mapping headers to ordered row objects.
2. **Step Recording:** Toolbar actions append serialized function signatures and arguments to the session's `query_steps` queue.
3. **Execution:** `script_runner.py` dynamically resolves functions from `helpers.py` via `getattr()` and runs the pipeline sequentially to update the grid.
4. **Export:** Processed tables are saved to `/reports` (and scripts to `/queries`).
5. **Download:** Users select and download completed reports and transformation outputs from the folder viewer.

---

## Application Pages & Workflow

### 1. Index Page (`/`)
* **Import Files:** Upload `.txt` files to the server (automatically redirects to the Folder Viewer).
* **Theme Toggle:** Switch between Light and Dark modes via the header icon.

### 2. Folder Viewer (`/folder`)
* **Directory Navigation:** Browse folders and subfolders or step back via the address bar.
* **File Inspection:** Click any filename to view its raw contents in the browser.
* **Single-File Load:** Select one file to inspect in the Preview Page.
* **Batch Execution:** Select multiple files, choose a saved script from the dropdown, and run batch transformations simultaneously.

### 3. Preview Page (`/preview`)
* **Data Summary:** Inspect raw file contents alongside total row and column counts.
* **Quick Script Run:** Apply an existing saved script directly to the previewed file and jump to the Reports Page.
* **Open in Editor:** Load the dataset into the interactive Query Editor.

### 4. Query Editor (`/editor`)
Transform a single guide file step-by-step, save the resulting table, or export the recorded steps as a reusable script.

| Transformation Action            | Arguments | Parameters                                                           |
| :------------------------------- | :-------: | :------------------------------------------------------------------- |
| **Delete Column**                |     1     | `Select_Column`                                                      |
| **Duplicate Column**             |     1     | `Select_Column`                                                      |
| **New Column: Numbered Rows**    |     0     | —                                                                    |
| **New Column: Static String**    |     1     | `String`                                                             |
| **New Column: Merge Columns**    |    2+     | `Select_Column(s)`, `Separator`                                      |
| **New Column: Indexed Rows**     |     2     | `index_list`, `Select_Column`                                        |
| **New Column: Character Filter** |     3     | `calculate_type`, `characters_number`, `Select_Column`               |
| **New Columns: Split Column**    |     4     | `Select_Column`, `split_term`, `positional_number`, `from_start_end` |
| **Delete Half Table Rows**       |     1     | `all_even_odd`                                                       |
| **Delete Rows Matching String**  |     2     | `Selected_Column`, `string`                                          |
| **Delete First/Last N Rows**     |     2     | `Select_Column`, `number_of_rows`                                    |
| **Delete Work Table**            |     0     | —                                                                    |
| **Save Query Script**            |     1     | `query_file_name`                                                    |
| **Execute Script Query**         |     1     | `Selected_Script_Query`                                              |
| **Save Work Table**              |     1     | `table_file_name`                                                    |

### 5. Reports Page (`/reports`)
* **Inspect Output:** View the most recently generated report and its summary statistics.
* **Report Switcher:** Select and preview any previously saved report from the dropdown menu.

---

## Project Structure

```text
s_query-CS50x26-fp/
├── .gitignore                    # Excluded local environments, sessions, and user data
├── requirements.txt              # Python package dependencies
├── app.py                        # Main Flask routes and session state
├── helpers.py                    # Core tabular transformation functions
├── folderLooker.py               # Directory traversal and file management utilities
├── script_runner.py              # Single-file dynamic step executor
├── script_mult_runner.py         # Batch script execution engine
├── script_mult_runner_handler.py # Batch execution coordinator
├── static/
│   ├── editor.js                 # Query Editor toolbar & state interactions
│   ├── index_uploader.js         # File upload handling
│   ├── reports.js                # Report selection and rendering
│   ├── script.js                 # Shared frontend utilities
│   ├── theme.js                  # Light/Dark mode persistence
│   └── css/                      # Page-specific stylesheets (editor, folder, index, preview, report, style)
└── templates/
│   ├── layout.html               # Base Jinja2 template
│   ├── index.html                # Upload & landing page
│   ├── folderViewer.html         # File browser & batch runner UI
│   ├── preview.html              # Pre-editor file summary view
│   ├── editorPage.html           # Interactive transformation workspace
│   └── reports.html              # Exported report viewer
├── systemQ/                       # Internal system query definitions and state (auto-managed)
├── temp_reports/                 # Temporary report artifacts generated during execution (auto-managed)
└── user/
    ├── uploads/                  # Uploaded source files
    ├── exports/                  # Exported transformed tables
    └── reports/                  # Generated summary reports
```

---

## Getting Started

### Prerequisites
* Python 3.10+
* `pip` and `venv`

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/osvaldPBento/s_query-CS50x26-fp.git
   cd s_query-CS50x26-fp
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```
   *(Alternatively, you can run `flask --app app run --debug`.)*

   Open `http://127.0.0.1:5000` in your browser.

---

## Acknowledgments & Academic Honesty

* **CS50x 2026:** Built as the final capstone project for Harvard University's CS50x.
* **Inspiration:** UI layout and workflow concepts inspired by Microsoft Power Query.
* **Assets & Tools:** 
* Icons sourced from [fonts.google.com](https://fonts.google.com/icons?icon.color=%23e3e3e3)
* AI tools were used strictly for brainstorming, debugging assistance, and documentation formatting in accordance with CS50x academic honesty guidelines.

---
## License


Distributed under the MIT License. See `LICENSE` for more information.

---
## Author

**Osvaldo P. Bento**  
* GitHub: [github.com/osvaldoPBento](https://github.com/osvaldoPBento)
* Repository: [s_query-CS50x26-fp](https://github.com/osvaldoPBento/s_query-CS50x26-fp)

---
