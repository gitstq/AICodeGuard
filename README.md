<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/python-3.8+-yellow.svg" alt="Python">
  <img src="https://img.shields.io/badge/rules-52-orange.svg" alt="Rules">
  <img src="https://img.shields.io/badge/dependencies-zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/languages-5-informational.svg" alt="5 Languages">
</p>

<h1 align="center">🛡️ AICodeGuard</h1>

<p align="center">
  <strong>AI-Generated Code Quality Detection Engine</strong><br>
  AI生成代码通用质量检测引擎
</p>

<p align="center">
  <a href="#-project-introduction--项目介绍">English</a> •
  <a href="#-项目介绍">简体中文</a> •
  <a href="#-專案介紹">繁體中文</a>
</p>

---

<a id="-project-introduction--项目介绍"></a>

## 🎉 Project Introduction

**AICodeGuard** is a lightweight, zero-dependency CLI tool that detects common quality issues in AI-generated code. Inspired by the growing need to validate code produced by LLMs (ChatGPT, Claude, Copilot, etc.), it provides **52 built-in detection rules** across **5 programming languages**.

### 🔥 Why AICodeGuard?

AI coding assistants are incredibly powerful, but they often produce code with subtle issues:

- 🔮 **Hallucinated imports** — referencing packages that don't exist
- 🔑 **Hardcoded secrets** — API keys, tokens embedded in source code
- 🐛 **Debug leftovers** — `print()`, `console.log()` statements
- ⚡ **Security risks** — `eval()`, `innerHTML`, `subprocess shell=True`
- 📏 **Code smells** — overly long functions, duplicate blocks, mutable defaults

AICodeGuard catches these issues **before they reach production**, acting as a safety net for AI-assisted development.

### ✨ Key Features

- 🚀 **Zero Dependencies** — Pure Python standard library, no pip install needed
- 🌐 **5 Languages** — Python, JavaScript, TypeScript, Go, Rust
- 📏 **52 Built-in Rules** — Covering security, quality, style, and AI-specific patterns
- 📊 **4 Report Formats** — Console (colorized), JSON, SARIF (GitHub Code Scanning), HTML
- ⚡ **Blazing Fast** — Regex-based detection with context-aware analysis
- 🔧 **CI/CD Ready** — SARIF output integrates with GitHub Actions
- 🎯 **Granular Control** — Filter by language, severity, file patterns

---

<a id="-项目介绍"></a>

## 🎉 项目介绍

**AICodeGuard** 是一款轻量级、零依赖的命令行工具，专门用于检测AI生成代码中的常见质量问题。针对大语言模型（ChatGPT、Claude、Copilot等）生成代码的固有缺陷，提供覆盖 **5种编程语言** 的 **52条内置检测规则**。

### 🔥 为什么需要 AICodeGuard？

AI编程助手虽然强大，但生成的代码经常存在以下隐患：

- 🔮 **幻觉导入** — 引用不存在的第三方包
- 🔑 **硬编码密钥** — API密钥、Token直接写在源码中
- 🐛 **调试残留** — `print()`、`console.log()` 未清理
- ⚡ **安全漏洞** — `eval()`、`innerHTML`、`subprocess shell=True`
- 📏 **代码异味** — 过长函数、重复代码块、可变默认参数

AICodeGuard 在代码**进入生产环境之前**捕获这些问题，为AI辅助开发提供安全保障。

### ✨ 核心特性

- 🚀 **零依赖** — 纯Python标准库实现，无需安装任何第三方包
- 🌐 **5种语言** — Python、JavaScript、TypeScript、Go、Rust
- 📏 **52条内置规则** — 覆盖安全、质量、风格和AI特有缺陷模式
- 📊 **4种报告格式** — 彩色终端、JSON、SARIF（GitHub代码扫描）、HTML
- ⚡ **极速检测** — 基于正则匹配 + 上下文感知分析
- 🔧 **CI/CD友好** — SARIF输出可直接集成GitHub Actions
- 🎯 **精细控制** — 按语言、严重程度、文件模式过滤

---

<a id="-專案介紹"></a>

## 🎉 專案介紹

**AICodeGuard** 是一款輕量級、零依賴的命令列工具，專門用於檢測AI生成程式碼中的常見品質問題。針對大語言模型（ChatGPT、Claude、Copilot等）生成程式碼的固有缺陷，提供覆蓋 **5種程式語言** 的 **52條內建檢測規則**。

### 🔥 為什麼需要 AICodeGuard？

AI程式設計助手雖然強大，但生成的程式碼經常存在以下隱患：

- 🔮 **幻覺匯入** — 引用不存在的第三方套件
- 🔑 **硬編碼密鑰** — API金鑰、Token直接寫在原始碼中
- 🐛 **除錯殘留** — `print()`、`console.log()` 未清理
- ⚡ **安全漏洞** — `eval()`、`innerHTML`、`subprocess shell=True`
- 📏 **程式碼異味** — 過長函式、重複程式碼區塊、可變預設參數

AICodeGuard 在程式碼**進入生產環境之前**捕獲這些問題，為AI輔助開發提供安全保障。

### ✨ 核心特性

- 🚀 **零依賴** — 純Python標準函式庫實作，無需安裝任何第三方套件
- 🌐 **5種語言** — Python、JavaScript、TypeScript、Go、Rust
- 📏 **52條內建規則** — 覆蓋安全、品質、風格和AI特有缺陷模式
- 📊 **4種報告格式** — 彩色終端、JSON、SARIF（GitHub程式碼掃描）、HTML
- ⚡ **極速檢測** — 基於正規表示式 + 上下文感知分析
- 🔧 **CI/CD友善** — SARIF輸出可直接整合GitHub Actions
- 🎯 **精細控制** — 按語言、嚴重程度、檔案模式過濾

---

## 📏 Detection Rules

### 🐍 Python (14 rules)

| ID | Severity | Rule | Description |
|----|----------|------|-------------|
| PY001 | 🔴 Error | Hallucinated Import | Detects imports of commonly hallucinated third-party packages |
| PY002 | 🔴 Error | Hardcoded API Key | Detects hardcoded API keys, tokens, passwords |
| PY003 | 🔵 Info | TODO/FIXME Comment | Detects TODO, FIXME, HACK, XXX comments |
| PY004 | 🟡 Warning | Bare Except | Detects bare `except:` clauses |
| PY005 | 🟡 Warning | Print Debug Statement | Detects leftover `print()` debug statements |
| PY006 | 🔵 Info | Unused Import | Detects imports that appear unused |
| PY007 | 🔴 Error | Unsafe eval/exec | Detects dangerous `eval()` and `exec()` calls |
| PY008 | 🟡 Warning | Hardcoded File Path | Detects hardcoded file paths |
| PY009 | 🟡 Warning | Long Function | Detects functions longer than 50 lines |
| PY010 | 🟡 Warning | Duplicate Code Block | Detects duplicate code blocks (4+ lines) |
| PY011 | 🔴 Error | Unsafe pickle/yaml.load | Detects unsafe deserialization calls |
| PY012 | 🟡 Warning | Dead Code | Detects unreachable code |
| PY013 | 🟡 Warning | Mutable Default Argument | Detects mutable default arguments |
| PY014 | 🔴 Error | Subprocess Shell Injection | Detects `subprocess` with `shell=True` |

### 🟨 JavaScript (12 rules)

| ID | Severity | Rule | Description |
|----|----------|------|-------------|
| JS001 | 🟡 Warning | Console.log Debug | Detects leftover `console.log()` statements |
| JS002 | 🟡 Warning | Var Declaration | Detects `var` that should use `let`/`const` |
| JS003 | 🟡 Warning | Loose Equality | Detects `==`/`!=` that should use `===`/`!==` |
| JS004 | 🔴 Error | Hardcoded Secret | Detects hardcoded API keys and tokens |
| JS005 | 🔴 Error | Eval Usage | Detects dangerous `eval()` calls |
| JS006 | 🔴 Error | InnerHTML Assignment | Detects XSS-vulnerable `innerHTML` usage |
| JS007 | 🟡 Warning | Unhandled Promise | Detects Promise chains lacking error handling |
| JS008 | 🔵 Info | TODO/FIXME Comment | Detects TODO/FIXME/HACK comments |
| JS009 | 🟡 Warning | Long Function | Detects functions longer than 50 lines |
| JS010 | 🟡 Warning | Duplicate Code Block | Detects duplicate code blocks |
| JS011 | 🟡 Warning | Hardcoded URL | Detects hardcoded localhost/internal URLs |
| JS012 | 🔴 Error | Debugger Statement | Detects leftover `debugger` statements |

### 💎 TypeScript (10 rules)

| ID | Severity | Rule | Description |
|----|----------|------|-------------|
| TS001 | 🟡 Warning | Any Type Abuse | Detects excessive `any` type usage |
| TS002 | 🟡 Warning | Missing Type Annotation | Detects untyped function parameters |
| TS003 | 🟡 Warning | Non-null Assertion Abuse | Detects excessive `!` operator usage |
| TS004 | 🔵 Info | Enum vs Const Enum | Suggests `const enum` for performance |
| TS005 | 🔵 Info | Unused Interface/Type | Detects unused interfaces and types |
| TS006 | 🟡 Warning | Complex Condition | Detects overly complex conditions |
| TS007 | 🟡 Warning | Unsafe Type Assertion | Detects unsafe `as` type assertions |
| TS008 | 🔵 Info | Missing Return Type | Detects missing return type annotations |
| TS009 | 🟡 Warning | Console.log Debug | Detects leftover console.log |
| TS010 | 🔴 Error | Hardcoded Secret | Detects hardcoded secrets |

### 🐹 Go (8 rules)

| ID | Severity | Rule | Description |
|----|----------|------|-------------|
| GO001 | 🔴 Error | Unhandled Error Return | Detects unhandled error return values |
| GO002 | 🔴 Error | Hardcoded Secret | Detects hardcoded API keys and tokens |
| GO003 | 🟡 Warning | Fmt Print Debug | Detects `fmt.Println` debug statements |
| GO004 | 🔵 Info | Empty Defer | Detects empty defer statements |
| GO005 | 🔵 Info | TODO/FIXME Comment | Detects TODO/FIXME comments |
| GO006 | 🟡 Warning | Long Function | Detects functions longer than 50 lines |
| GO007 | 🟡 Warning | Global Variable Abuse | Detects excessive global variables |
| GO008 | 🔴 Error | Insecure Random | Detects `math/rand` in security contexts |

### 🦀 Rust (8 rules)

| ID | Severity | Rule | Description |
|----|----------|------|-------------|
| RS001 | 🔴 Error | Unwrap Abuse | Detects `.unwrap()` that should use error handling |
| RS002 | 🟡 Warning | Expect Without Context | Detects `.expect()` with empty messages |
| RS003 | 🔴 Error | Unsafe Block | Detects `unsafe` blocks |
| RS004 | 🟡 Warning | Clone Overuse | Detects excessive `.clone()` calls |
| RS005 | 🟡 Warning | Println Debug | Detects `println!`/`dbg!` debug macros |
| RS006 | 🔵 Info | TODO/FIXME Comment | Detects TODO/FIXME comments |
| RS007 | 🟡 Warning | Long Function | Detects functions longer than 50 lines |
| RS008 | 🔵 Info | Unused Mut | Detects unnecessary `mut` bindings |

---

## 🚀 Quick Start

### 📋 Prerequisites

- **Python 3.8+** (no other dependencies required!)

### 📦 Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/AICodeGuard.git
cd AICodeGuard

# Install (editable mode)
pip install -e .

# Or simply run directly without installing
python -m aicodeguard --help
```

### 🎮 Usage

```bash
# Scan current directory (all languages)
aicodeguard scan .

# Scan specific path with language filter
aicodeguard scan ./src --language python
aicodeguard scan ./src --language javascript
aicodeguard scan ./src --language typescript
aicodeguard scan ./src --language go
aicodeguard scan ./src --language rust

# Generate reports in different formats
aicodeguard scan ./src --format json --output report.json
aicodeguard scan ./src --format html --output report.html
aicodeguard scan ./src --format sarif --output report.sarif.json

# Filter by severity level
aicodeguard scan ./src --severity error
aicodeguard scan ./src --severity warning
aicodeguard scan ./src --severity info

# Exclude directories
aicodeguard scan . --exclude "node_modules,dist,build,.venv"

# Include specific file patterns
aicodeguard scan . --include "*.py,*.js,*.ts"

# List all available rules
aicodeguard rules
aicodeguard rules --language python

# Show version info
aicodeguard version
```

---

## 📖 Detailed Guide

### 🔧 CLI Options

| Option | Short | Description |
|--------|-------|-------------|
| `--language` | `-l` | Filter by language (python/javascript/typescript/go/rust) |
| `--format` | `-f` | Output format (console/json/sarif/html) |
| `--output` | `-o` | Output file path (for json/sarif/html) |
| `--severity` | `-s` | Filter by severity (error/warning/info) |
| `--exclude` | `-e` | Comma-separated directories to exclude |
| `--include` | `-i` | Comma-separated file patterns to include |
| `--no-color` | | Disable colored terminal output |
| `--quiet` | `-q` | Quiet mode, only show summary |

### 🔄 CI/CD Integration

#### GitHub Actions Example

```yaml
name: AI Code Quality Check
on: [push, pull_request]

jobs:
  aicodeguard:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -e .
      - run: aicodeguard scan . --format sarif --output results.sarif.json
      - uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: results.sarif.json
```

#### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitstq/AICodeGuard
    rev: v1.0.0
    hooks:
      - id: aicodeguard
        args: ['scan', '--severity', 'error']
```

### 📊 Report Formats

- **Console** — Colorized terminal output with severity indicators
- **JSON** — Structured data for programmatic consumption
- **SARIF** — GitHub Code Scanning compatible format
- **HTML** — Standalone report with statistics and charts

---

## 💡 Design Philosophy & Roadmap

### 🎯 Design Principles

1. **Zero Dependencies** — Works everywhere Python runs, no installation friction
2. **AI-Aware** — Rules specifically target patterns common in AI-generated code
3. **Fast First** — Regex-based detection for instant feedback
4. **Extensible** — Clean rule base class makes adding new rules trivial

### 🗺️ Roadmap

- [ ] **v1.1** — YAML-based custom rule configuration
- [ ] **v1.2** — `--fix` auto-fix mode for simple issues
- [ ] **v1.3** — Diff mode (scan only changed files in git)
- [ ] **v2.0** — LLM-powered rule generation from natural language
- [ ] **v2.1** — VS Code extension with inline diagnostics
- [ ] **v2.2** — Language Server Protocol (LSP) support

### 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-rule`)
3. Add your rule in the appropriate `rules/` file
4. Add tests in `tests/`
5. Ensure all tests pass (`python -m unittest discover tests/`)
6. Commit with conventional format (`feat: add amazing detection rule`)
7. Push and create a Pull Request

### 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
