# How the Multi-Agent System Works

## 📝 What are the Parameters?

### 1. `--task` (Your task description)
This is a **natural language description** of what you want the system to do.

**Examples:**
- `"Add a function that multiplies two numbers and create a test for it"`
- `"Create a function to calculate the factorial of a number"`
- `"Add error handling to the existing add function"`
- `"Create a user authentication module with login and logout functions"`

The system uses AI to understand your task and break it down into steps.

### 2. `--target ./workspace/example_project` (Target project path)
This is the **directory path** where your project lives. The system will:
- Read files from this directory
- Make changes ONLY inside this directory (it's sandboxed for safety)
- Run tests in this directory
- The default example project structure:
  ```
  workspace/example_project/
  ├── pyproject.toml          # Project configuration
  ├── src/
  │   └── example/
  │       └── __init__.py     # Your source code (currently has an `add` function)
  └── tests/
      └── test_add.py         # Your tests (tests the `add` function)
  ```

You can point it to **any Python project** you want to work on!

---

## 🤖 How the Multi-Agent System Works

The system uses **5 specialized AI agents** that work together like a development team:

```
┌─────────┐
│  START  │
└────┬────┘
     │
     ▼
┌─────────┐
│ PLANNER │ ◄── Creates a step-by-step plan and acceptance criteria
└────┬────┘
     │
     ▼
┌─────────┐
│  CODER  │ ◄── Writes/edits code files based on the plan
└────┬────┘
     │
     ▼
┌─────────┐
│ TESTER  │ ◄── Runs tests and checks (pytest, ruff, mypy)
└────┬────┘
     │
     ▼
┌─────────┐
│ REVIEWER│ ◄── Checks if task is complete and meets acceptance criteria
└────┬────┘
     │
     ├── YES → ✅ DONE!
     │
     NO ▼
┌─────────┐
│DEBUGGER │ ◄── Analyzes test failures and suggests fixes
└────┬────┘
     │
     └───► Back to CODER (fix issues)
```

### 🔄 The Workflow Loop

1. **PLANNER Agent** 📋
   - Analyzes your task
   - Looks at existing project files
   - Creates a step-by-step plan
   - Defines acceptance criteria (how to know it's done)
   - Example output:
     ```json
     {
       "plan_steps": [
         "1. Create multiply function in src/example/__init__.py",
         "2. Add test cases in tests/test_multiply.py",
         "3. Ensure tests pass"
       ],
       "acceptance_criteria": [
         "Function multiplies two numbers correctly",
         "All tests pass",
         "Code follows project style"
       ]
     }
     ```

2. **CODER Agent** 💻
   - Takes the plan and current files
   - Proposes code changes (creates/edits files)
   - Uses a **sandbox** (only edits files in the target directory)
   - Example: Creates `src/example/__init__.py` with:
     ```python
     def multiply(a: int, b: int) -> int:
         return a * b
     ```

3. **TESTER Agent** 🧪
   - Runs all tests using `pytest`
   - Optionally runs static checkers:
     - `ruff` (code quality)
     - `mypy` (type checking)
   - Collects results (pass/fail, errors, warnings)
   - Example output:
     ```json
     {
       "pytest": {"passed": 2, "failed": 0, "errors": []},
       "ruff": {"warnings": 0},
       "mypy": {"errors": []}
     }
     ```

4. **REVIEWER Agent** ✅
   - Checks if the task is complete
   - Compares results against acceptance criteria
   - Decides: **Done?** or **Needs fixes?**
   - If done → System exits successfully
   - If not done → Goes to Debugger

5. **DEBUGGER Agent** 🐛
   - Analyzes test failures and errors
   - Identifies what went wrong
   - Suggests fixes
   - Creates a list of issues to fix
   - Example output:
     ```json
     {
       "issues": [
         "Function returns wrong result for negative numbers",
         "Missing type hints"
       ]
     }
     ```
   - Then loops back to **CODER** to fix the issues

### ⚙️ The Complete Cycle

The system runs in a **loop** (up to 8 iterations by default):

```
PLAN → CODE → TEST → REVIEW
                          │
                    ┌─────┴─────┐
                    │  Done?    │
                    └─────┬─────┘
                          │
            ┌─────────────┴─────────────┐
            │                           │
          YES                          NO
            │                           │
            ▼                           ▼
        ✅ SUCCESS              DEBUG → CODE (fix)
                                           │
                                           └──► Loop continues
```

### 🛡️ Safety Features

1. **Sandboxed File Operations**: Only edits files inside the `--target` directory
2. **Maximum Steps**: Stops after 8 iterations (configurable)
3. **Timeout**: Has a maximum time limit (default 600 seconds)
4. **Incremental Changes**: Makes small changes, tests, then fixes issues

---

## 📚 Real Example

Let's say you run:
```bash
python -m src.mas.cli --task "Add a multiply function and test" --target ./workspace/example_project
```

**What happens:**

1. **PLANNER** sees:
   - Task: "Add a multiply function and test"
   - Current files: `src/example/__init__.py` (has `add` function), `tests/test_add.py`
   - Creates plan: "1. Add multiply() to __init__.py, 2. Add test_multiply() to tests/"

2. **CODER** creates:
   ```python
   # src/example/__init__.py
   def add(a: int, b: int) -> int:
       return a + b
   
   def multiply(a: int, b: int) -> int:  # ← NEW
       return a * b
   ```
   ```python
   # tests/test_multiply.py (NEW FILE)
   def test_multiply():
       assert multiply(2, 3) == 6
   ```

3. **TESTER** runs:
   ```bash
   pytest tests/
   ```
   Result: ✅ All tests pass!

4. **REVIEWER** checks:
   - ✅ Function exists
   - ✅ Test exists
   - ✅ Tests pass
   - **Decision: DONE!** ✅

5. **System exits** with success!

---

## 🎯 Key Concepts

- **Task**: What you want to accomplish (in plain English)
- **Target**: Where your code lives (project directory)
- **Agents**: 5 specialized AI agents working together
- **Workflow**: Plan → Code → Test → Review → (Debug if needed) → Repeat
- **Safety**: Only edits files in target directory, has limits

---

## 💡 Tips for Using the System

1. **Be specific in your task**: "Add a multiply function" is better than "do stuff"
2. **Point to your project**: Use `--target` to specify where your code is
3. **Start simple**: The example project is a good starting point
4. **Watch the loop**: The system will automatically fix issues and retry
5. **Check the results**: Look at the output to see what was created/changed

---

## 🔧 Advanced Usage

You can use this on **any Python project**:
```bash
# Work on your own project
python -m src.mas.cli --task "Refactor the authentication module" --target ./my-project

# Work on a cloned repository
python -m src.mas.cli --task "Add logging to all API endpoints" --target ./cloned-repo

# Work on the example
python -m src.mas.cli --task "Add a divide function with error handling" --target ./workspace/example_project
```

The system will automatically understand your project structure and work within it!

