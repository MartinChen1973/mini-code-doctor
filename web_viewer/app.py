"""Flask Web应用 - 展示代码扫描结果"""

from pathlib import Path
from flask import Flask, render_template, jsonify
import yaml

app = Flask(__name__)

# 默认扫描结果路径
DEFAULT_RESULTS_PATH = Path('.temp') / 'scan_results.yaml'


def load_scan_results(results_path=None):
    """
    加载扫描结果YAML文件
    
    Args:
        results_path: YAML文件路径，默认为.temp/scan_results.yaml
        
    Returns:
        解析后的结果字典，如果文件不存在或解析失败则返回None
    """
    if results_path is None:
        results_path = Path(__file__).parent.parent / DEFAULT_RESULTS_PATH
    else:
        results_path = Path(results_path)
    
    if not results_path.exists():
        return None
    
    try:
        with open(results_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading YAML: {e}")
        return None


@app.route('/')
def index():
    """概览仪表板页面"""
    return render_template('index.html')


@app.route('/files')
def files():
    """文件列表页面"""
    return render_template('files.html')


@app.route('/file/<path:file_path>')
def file_detail(file_path):
    """文件详情页面"""
    return render_template('file_detail.html', file_path=file_path)


@app.route('/api/data')
def api_data():
    """返回完整的扫描结果数据（JSON格式）"""
    results = load_scan_results()
    if results is None:
        return jsonify({'error': '扫描结果文件不存在，请先运行扫描'}), 404
    
    return jsonify(results)


@app.route('/api/file/<path:file_path>')
def api_file_detail(file_path):
    """返回指定文件的详细信息"""
    results = load_scan_results()
    if results is None:
        return jsonify({'error': '扫描结果文件不存在'}), 404
    
    # 查找指定文件
    files_data = results.get('files', [])
    for file_data in files_data:
        if file_data.get('path') == file_path:
            return jsonify({
                'file': file_data,
                'metadata': results.get('scan_metadata', {})
            })
    
    return jsonify({'error': '文件未找到'}), 404


if __name__ == '__main__':
    # 开发模式运行
    app.run(debug=True, host='127.0.0.1', port=5000)

