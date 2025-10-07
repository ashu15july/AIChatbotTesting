# 🚀 Quick File Reference

## 📋 What Each File Does (One-Line Summary)

| File | Purpose | Do You Edit It? |
|------|---------|-----------------|
| `testdata.json` | Framework settings (API, thresholds, timeouts) | ✅ YES - Often |
| `test_questions_answers.json` | Your test cases (questions & expected answers) | ✅ YES - Very Often |
| `run_simple_tests.py` | Main script to run all tests | ⚠️ Rarely |
| `test_ollama_api.py` | Quick test to verify Ollama connection | ❌ No |
| `requirements.txt` | Python packages to install | ❌ No |
| `README.md` | Getting started guide & documentation | 👀 Read Only |
| `.gitignore` | Tells git what files to ignore | ❌ No |

### Framework Files (Don't Touch Unless Customizing):

| File | What It Does |
|------|--------------|
| `ollama_api_automator.py` | Sends HTTP requests to Ollama API |
| `web_automator.py` | Controls browser for web chatbots (legacy) |
| `simple_test_runner.py` | Runs all tests and coordinates everything |
| `semantic_scorer.py` | AI that compares responses (semantic similarity) |
| `test_config.py` | Defines what settings are valid |
| `test_result.py` | Defines what data gets captured |
| `report_generator.py` | Creates HTML/JSON/text reports |

### Generated Files (Auto-Created):

| File | What It Is |
|------|------------|
| `test_report_*.html` | Visual dashboard report |
| `test_report_*.json` | Data export for automation |
| `test_summary_*.txt` | Quick text summary |

---

## 🎯 Most Important Files (Top 3)

### 1️⃣ `test_questions_answers.json` ⭐⭐⭐⭐⭐
**You edit this the most!**

Add your test cases here:
```json
{
  "functional_tests": [
    {
      "test_name": "Your Test",
      "question": "Your question?",
      "expected_answers": ["Expected answer"]
    }
  ]
}
```

### 2️⃣ `testdata.json` ⭐⭐⭐⭐
**Configure framework settings**

Change model, thresholds, API settings:
```json
{
  "api_config": {
    "model": "llama3"  // ← Change model
  },
  "test_settings": {
    "similarity_threshold": 0.75  // ← Adjust strictness
  }
}
```

### 3️⃣ `test_results/*.html` ⭐⭐⭐
**View your test results**

Open in browser to see:
- Which tests passed/failed
- What the bot actually said
- Performance metrics

---

## 🔄 Typical Workflow

```
1. Edit test_questions_answers.json  (add tests)
   ↓
2. Run: python run_simple_tests.py --verbose
   ↓
3. View: test_results/test_report_*.html
   ↓
4. Adjust testdata.json (if needed)
   ↓
5. Repeat!
```

---

## 📚 Full Documentation

For detailed explanations of each file, see:
- **`FILE_EXPLANATION_GUIDE.md`** - Comprehensive file-by-file guide
- **`README.md`** - Getting started & usage guide

---

## 💡 Pro Tips

### New to the framework?
Start here:
1. Read `README.md`
2. Look at `test_questions_answers.json`
3. Run `python test_ollama_api.py`
4. Run `python run_simple_tests.py --verbose`
5. Open the HTML report

### Want to customize tests?
Edit these:
1. `test_questions_answers.json` - Your test cases
2. `testdata.json` - Your settings

### Need to understand internals?
Read these in order:
1. `simple_test_runner.py` - Orchestration
2. `ollama_api_automator.py` - API calls
3. `semantic_scorer.py` - AI scoring
4. `report_generator.py` - Report creation

---

**That's it!** Most users only need to know about the 2 JSON files. 🎉

