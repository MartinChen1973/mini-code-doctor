# Mini Code Doctor

Python代码质量体检工具 - 使用pylint全面检测代码问题

## 功能特性

- 🔍 **全面检测**: 使用pylint检测所有类型的问题（E/F/W/R/C/I）
- 📊 **统计分析**: 按问题类型和代码分类统计
- 📁 **Git集成**: 自动扫描Git跟踪的Python文件
- 📝 **YAML输出**: 结果以YAML格式保存，便于后续处理
- 🚀 **易于集成**: 提供Python API和命令行接口

## 安装

### 安装依赖

```bash
pip install -r requirements.txt
```

### 依赖说明

- `pylint>=3.0.0` - 代码质量分析工具
- `gitpython>=3.1.0` - Git仓库操作
- `pyyaml>=6.0` - YAML文件处理

## 快速开始

### 命令行使用

在项目根目录下运行：

```bash
python -m python_scanner.scanner
```

扫描结果将保存在 `.temp/scan_results.yaml`

### Python API使用

```python
from python_scanner.scanner import CodeScanner

# 创建扫描器
scanner = CodeScanner(
    project_path="./my_project",
    output_path="./results.yaml"
)

# 执行扫描
results = scanner.scan()

# 查看结果
if 'error' not in results:
    print(f"扫描了 {results['scan_metadata']['total_files']} 个文件")
    print(f"发现 {results['summary']['total_issues']} 个问题")
```

## 命令行参数

```bash
python -m python_scanner.scanner --help
```

可用参数：

- `--project-path PATH`: 项目根目录路径（默认：当前目录）
- `--output PATH`: 输出文件路径（默认：`.temp/scan_results.yaml`）
- `--exclude PATTERN [PATTERN ...]`: 排除路径模式，可指定多个
- `--pylint-config PATH`: pylint配置文件路径（如`.pylintrc`）
- `--top-n N`: Top N统计数量（默认：10）
- `--clean`: 清理临时文件

### 使用示例

```bash
# 扫描指定项目
python -m python_scanner.scanner --project-path /path/to/project

# 排除测试文件
python -m python_scanner.scanner --exclude test_*.py *_test.py

# 使用自定义pylint配置
python -m python_scanner.scanner --pylint-config .pylintrc

# 指定输出路径
python -m python_scanner.scanner --output ./my_results.yaml
```

## 输出格式

扫描结果以YAML格式保存，包含以下部分：

### scan_metadata（扫描元数据）

```yaml
scan_metadata:
  timestamp: "2026-01-01T12:00:00Z"
  project_path: "/path/to/project"
  total_files: 50
  scan_duration_seconds: 12.5
```

### summary（汇总统计）

```yaml
summary:
  total_issues: 234
  issues_by_type:
    error: 5        # E类型
    fatal: 0        # F类型
    warning: 89    # W类型
    refactor: 140  # R类型
    convention: 0  # C类型
    information: 0 # I类型
  issues_by_code:
    E0602: 3        # 最常见的问题代码
    C0111: 45
    R0913: 12
  top_files_by_issues:
    - path: "src/main.py"
      issue_count: 25
```

### files（文件详情）

```yaml
files:
  - path: "src/main.py"
    issues:
      - type: "error"
        code: "E0602"
        message: "Undefined variable 'x'"
        line: 42
        column: 5
        symbol: "x"
        module: "main"
    stats:
      total_issues: 5
      issues_by_type:
        error: 1
        warning: 2
        refactor: 2
```

## 项目结构

```
mini-code-doctor/
├── python_scanner/          # 主模块
│   ├── __init__.py
│   ├── file_discovery.py      # Git文件发现模块
│   ├── static_analyzer.py     # pylint静态分析模块
│   ├── result_aggregator.py   # 结果聚合模块
│   └── scanner.py             # 主扫描器
├── tests/                     # 测试用例
│   ├── __init__.py
│   ├── test_file_discovery.py
│   ├── test_static_analyzer.py
│   ├── test_result_aggregator.py
│   └── test_scanner.py
├── .temp/                     # 临时文件目录（自动创建）
│   └── scan_results.yaml      # 扫描结果输出
├── example_usage.py           # 使用示例
├── requirements.txt           # 依赖列表
└── README.md                  # 本文档
```

## 运行测试

```bash
# 安装测试依赖（如果需要）
pip install pytest

# 运行所有测试
pytest tests/

# 运行特定测试文件
pytest tests/test_scanner.py
```

## 常见问题

### Q: 如何排除特定目录？

A: 使用 `--exclude` 参数指定排除模式：

```bash
python -m python_scanner.scanner --exclude venv/ __pycache__/ tests/
```

### Q: 如何只扫描特定类型的文件？

A: 目前只扫描Git跟踪的`.py`文件。如需自定义，可以修改 `file_discovery.py` 中的过滤逻辑。

### Q: 扫描结果在哪里？

A: 默认保存在 `.temp/scan_results.yaml`，可通过 `--output` 参数指定。

### Q: 如何使用项目的pylint配置？

A: 使用 `--pylint-config` 参数指定配置文件：

```bash
python -m python_scanner.scanner --pylint-config .pylintrc
```

## 问题类型说明

pylint检测的问题类型：

- **E (Error)**: 错误，可能导致程序无法运行
- **F (Fatal)**: 致命错误，pylint无法继续分析
- **W (Warning)**: 警告，可能的问题
- **R (Refactor)**: 重构建议，代码可以改进
- **C (Convention)**: 代码风格约定
- **I (Information)**: 信息提示

## 后续扩展

- AI Review集成：基于扫描结果生成AI修复建议
- 趋势分析：跟踪代码质量变化趋势
- 可视化：生成雷达图、问题列表、趋势图等

## 许可证

本项目为示例项目，可根据需要自行修改和扩展。

