# Common Code Quality Issues to Avoid

This document lists common code quality issues we've encountered and how to avoid them, particularly focusing on SonarQube compliance.

## 🚫 SonarQube Rule Violations to Avoid

### 1. **python:S3457 - Unnecessary f-strings**

**❌ Wrong:**
```python
print(f"Static message with no variables")
print(f"Run: python scripts/install-all.py --dev")
```

**✅ Correct:**
```python
print("Static message with no variables")  
print("Run: python scripts/install-all.py --dev")
# OR with actual variables:
script_name = "install-all.py"
print(f"Run: python scripts/{script_name} --dev")
```

**Rule:** Only use f-strings when you actually have replacement fields (`{variable}`).

### 2. **python:S5754 - Exception handling without reraising**

**❌ Wrong:**
```python
try:
    risky_operation()
except Exception as e:
    print(f"Error: {e}")
    # Exception is swallowed - application continues unexpectedly
```

**✅ Correct:**
```python
try:
    risky_operation()
except Exception as e:
    print(f"Error: {e}")
    raise  # Reraise to stop application as expected
```

**Rule:** Always reraise exceptions unless you have a specific reason to handle them completely.

### 3. **python:S2737 - Empty except clauses**

**❌ Wrong:**
```python
try:
    operation()
except ValueError:
    pass
except Exception:
    raise  # This except clause only reraises - it's redundant
```

**✅ Correct:**
```python
try:
    operation()
except ValueError:
    pass
# Remove the redundant except clause - exceptions will propagate naturally
```

**Rule:** Don't create except clauses that only reraise - let exceptions propagate naturally.

### 4. **python:S7632 - Incorrect NOSONAR syntax**

**❌ Wrong:**
```python
risky_code()  # NOSONAR: python:S5655
```

**✅ Correct:**
```python
risky_code()  # NOSONAR python:S5655
```

**Rule:** Use `# NOSONAR rule:number` format, not `# NOSONAR: rule:number`.

### 5. **python:S6711 - Legacy numpy.random usage**

**❌ Wrong:**
```python
import numpy as np
data = np.random.random(100)
np.random.seed(42)
```

**✅ Correct:**
```python
import numpy as np
rng = np.random.default_rng(42)  # Modern generator approach
data = rng.random(100)
```

**Rule:** Use `numpy.random.default_rng()` instead of legacy `numpy.random` functions.

## 🎨 Code Style Issues to Avoid

### 1. **Unused imports**

**❌ Wrong:**
```python
import pandas as pd
import numpy as np  # ← Not used anywhere in the file
import os

def process_data():
    return pd.DataFrame()
```

**✅ Correct:**
```python
import pandas as pd
import os

def process_data():
    return pd.DataFrame()
```

**Auto-fix:** Many IDEs can auto-remove unused imports.

### 2. **Missing newlines at end of file**

**❌ Wrong:**
```python
def main():
    print("Hello world")
    
if __name__ == "__main__":
    main()  # ← No newline after this line
```

**✅ Correct:**
```python
def main():
    print("Hello world")
    
if __name__ == "__main__":
    main()
    # ← Empty line here
```

**Auto-fix:** Black formatter handles this automatically.

### 3. **Trailing whitespace**

**❌ Wrong:**
```python
def function():··
    return "hello"··  # ← Spaces at end of lines
```

**✅ Correct:**
```python
def function():
    return "hello"
```

**Auto-fix:** Black formatter and most IDEs can remove trailing whitespace.

### 4. **Lines too long**

**❌ Wrong:**
```python
result = some_very_long_function_name(param1, param2, param3, param4, param5, param6)  # Over 120 chars
```

**✅ Correct:**
```python
result = some_very_long_function_name(
    param1, param2, param3, 
    param4, param5, param6
)
```

**Auto-fix:** Black formatter handles most cases automatically.

## 🔧 Prevention Strategies

### 1. **Use Pre-commit Validation**
```bash
# Before every commit:
python scripts/pre-commit.py
```

### 2. **Auto-format Code**
```bash
# Fix most style issues automatically:
python -m black xlsx_to_csv/
```

### 3. **Check Dependencies**
- **Runtime dependencies:** Only include packages used in main application code
- **Dev dependencies:** Testing tools, linters, formatters go in `[project.optional-dependencies]`

### 4. **Exception Handling Checklist**
- [ ] Do I actually handle this exception, or just reraise it?
- [ ] If I just reraise, can I remove this except clause?
- [ ] Will removing this exception handling break the expected application flow?

### 5. **Import Cleanup Checklist**
- [ ] Are all imports actually used in this file?
- [ ] Can I use specific imports instead of wildcard imports?
- [ ] Are my imports organized (standard library, third-party, local)?

## 🚀 Quick Fixes

### Most Common Auto-Fixes:
```bash
# 1. Format code (fixes ~90% of style issues)
python -m black .

# 2. Check for remaining issues
python -m flake8 . --max-line-length=120

# 3. Remove unused imports (manual or IDE-assisted)

# 4. Run comprehensive validation
python scripts/pre-commit.py
```

### Manual Review Needed:
- Unused imports
- Exception handling logic  
- Long lines that need logical breaking
- F-strings vs regular strings

## 📋 Review Checklist Before Committing

- [ ] Run `python scripts/pre-commit.py` - all checks pass
- [ ] No f-strings without replacement fields
- [ ] No unused imports
- [ ] Exception handling follows SonarQube rules
- [ ] Dependencies are properly categorized (runtime vs dev)
- [ ] All tests pass (40/40 for xlsx-to-csv)

## 🎯 Remember

**The goal is clean, maintainable code that:**
- Follows established patterns
- Handles errors appropriately  
- Has minimal dependencies
- Is automatically formatted
- Passes quality gates

Most issues can be prevented with consistent use of the pre-commit script and automated formatting tools.