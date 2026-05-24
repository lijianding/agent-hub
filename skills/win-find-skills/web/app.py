#!/usr/bin/env python3
"""WinAi Skills Web 服务"""

import os
import sys
import json
import re
import shutil
import zipfile
import io
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory, send_file
from flask_cors import CORS

# 配置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 添加到 sys.path 以便导入 scripts 模块
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

# 导入 SkillValidator（与 CLI 保持一致的校验逻辑）
try:
    from skill_validator import SkillValidator
    logger.info("SkillValidator imported successfully")
except ImportError as e:
    logger.error(f"Failed to import SkillValidator: {e}")
    SkillValidator = None

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

# 配置
CACHE_DIR = Path.home() / '.cache' / 'WinAi-Skills'
SKILLS_DIR = CACHE_DIR / 'skills'

def get_project_dir():
    """动态获取项目目录

    优先级：
    1. 环境变量 PROJECT_DIR
    2. 从 web 目录向上查找项目根目录
    3. 当前工作目录
    """
    # 优先使用环境变量
    env_project_dir = os.environ.get('PROJECT_DIR')
    if env_project_dir:
        project_dir = Path(env_project_dir)
        logger.info(f"[DEBUG] get_project_dir() from env: {project_dir}")
        return project_dir

    # 从当前目录向上查找项目根目录
    # Web 服务运行在 web/ 目录下，需要向上找到项目根目录
    current = Path.cwd()
    logger.info(f"[DEBUG] get_project_dir() current cwd: {current}")

    # 检查是否在 web 目录下，向上查找项目根目录
    # 可能的路径：.../WinAi-Skills/.claude/skills/win-find-skills/web
    # 需要：.../WinAi-Skills
    for _ in range(6):  # 最多向上查找 6 层
        if current.name == 'web' and (current.parent / '.claude').exists():
            # 找到 web 目录，返回其上几层到项目根目录
            project_dir = current.parent.parent.parent.parent  # web -> win-find-skills -> skills -> .claude -> project
            if project_dir.name:  # 确保找到有效的目录名
                logger.info(f"[DEBUG] get_project_dir() from web traversal: {project_dir}")
                return project_dir
        # 检查是否已经是项目根目录（有 .claude 目录）
        if (current / '.claude').exists():
            logger.info(f"[DEBUG] get_project_dir() found .claude at: {current}")
            return current
        # 继续向上
        if current.parent == current:  # 已到达根目录
            break
        current = current.parent

    # 默认使用当前工作目录
    project_dir = Path.cwd()
    logger.info(f"[DEBUG] get_project_dir() fallback to cwd: {project_dir}")
    return project_dir

def get_install_dir():
    """动态获取安装目录"""
    install_dir = get_project_dir() / '.claude' / 'skills'
    logger.info(f"[DEBUG] get_install_dir() returning: {install_dir}")
    return install_dir


def extract_skill_info_from_frontmatter(content: str) -> dict:
    """从 SKILL.md 的 frontmatter 提取技能信息

    Args:
        content: SKILL.md 文件内容

    Returns:
        包含 name, description, tags 的字典，失败返回 None
    """
    try:
        # 标准化换行符（处理 Windows 的 \r\n）
        content = content.replace('\r\n', '\n').replace('\r', '\n')

        # 提取 frontmatter
        match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not match:
            logger.warning("No frontmatter found in content")
            return None

        yaml_content = match.group(1)
        skill_info = {'name': None, 'description': None, 'tags': []}

        # 逐行解析
        for line in yaml_content.split('\n'):
            line = line.strip()
            if not line or ':' not in line:
                continue

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip().strip('"\'')

            if key == 'name':
                skill_info['name'] = value
            elif key == 'description':
                skill_info['description'] = value
            elif key == 'tags':
                # 解析数组格式 [tag1, tag2]
                tags_match = re.search(r'\[(.*?)\]', value)
                if tags_match:
                    tags_str = tags_match.group(1)
                    skill_info['tags'] = [t.strip().strip('"\'') for t in tags_str.split(',') if t.strip()]

        logger.info(f"Extracted skill info: {skill_info}")
        return skill_info

    except Exception as e:
        logger.error(f"Error extracting skill info: {e}")
        return None


def parse_skill_markdown(file_path):
    """解析 SKILL.md 文件，提取技能信息"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 解析 frontmatter (YAML 格式)
        frontmatter_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not frontmatter_match:
            return None

        frontmatter = frontmatter_match.group(1)

        # 解析字段
        name = None
        description = None
        tags = []

        for line in frontmatter.split('\n'):
            if line.startswith('name:'):
                name = line.split(':', 1)[1].strip()
            elif line.startswith('description:'):
                description = line.split(':', 1)[1].strip()
            elif line.startswith('tags:'):
                tags_str = line.split(':', 1)[1].strip()
                # 解析数组格式 [tag1, tag2]
                tags_match = re.search(r'\[(.*?)\]', tags_str)
                if tags_match:
                    tags = [t.strip().strip('"\'') for t in tags_match.group(1).split(',')]

        # 读取 README.md 如果存在
        readme_path = file_path.parent / 'README.md'
        readme_content = ''
        if readme_path.exists():
            with open(readme_path, 'r', encoding='utf-8') as f:
                readme_content = f.read()

        # 使用正斜杠作为路径分隔符，兼容 JavaScript
        path_relative = file_path.parent.relative_to(CACHE_DIR)
        path_str = str(path_relative).replace('\\', '/')

        return {
            'name': name,
            'description': description,
            'tags': tags,
            'path': path_str,
            'readme': readme_content[:500] if readme_content else ''  # 前500字符预览
        }
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        return None


def check_install_status(skill_name):
    """检查技能是否已安装到项目"""
    install_dir = get_install_dir()
    if not install_dir.exists():
        return False

    # 检查项目级 ./.claude/skills/
    skill_path = install_dir / skill_name
    return skill_path.exists()


def get_install_location(skill_name):
    """获取技能安装位置"""
    install_dir = get_install_dir()
    if install_dir.exists():
        skill_path = install_dir / skill_name
        if skill_path.exists():
            return [str(skill_path)]

    return None


def get_all_skills():
    """获取所有技能（仅 master 分支）"""
    skills = []

    # 确保 git 仓库在 master 分支
    if CACHE_DIR.exists() and (CACHE_DIR / '.git').exists():
        try:
            # 先切换到 master 分支
            stdout, stderr = run_git_command(CACHE_DIR, 'checkout', 'master')
            if stderr:
                logger.warning(f"Switch to master branch warning: {stderr}")
            # 重置到远程 master 分支，丢弃本地更改
            stdout, stderr = run_git_command(CACHE_DIR, 'reset', '--hard', 'origin/master')
            if stderr:
                logger.warning(f"Reset to master warning: {stderr}")
        except Exception as e:
            logger.error(f"Failed to switch to master branch: {e}")

    if not SKILLS_DIR.exists():
        return skills

    for skill_dir in SKILLS_DIR.iterdir():
        if skill_dir.is_dir():
            skill_md = skill_dir / 'SKILL.md'
            if skill_md.exists():
                skill = parse_skill_markdown(skill_md)
                if skill:
                    # 添加目录名，用于安装检测
                    skill['dir_name'] = skill_dir.name
                    # 使用目录名检测安装状态（安装时使用目录名）
                    skill['installed'] = check_install_status(skill_dir.name)
                    skill['install_location'] = get_install_location(skill_dir.name)
                    skills.append(skill)

    return skills


@app.route('/')
def index():
    """返回主页"""
    return send_from_directory('static', 'index.html')


@app.route('/api/skills', methods=['GET'])
def list_skills():
    """获取所有技能列表"""
    skills = get_all_skills()

    # 支持搜索
    search = request.args.get('search', '').lower()
    tag_filter = request.args.get('tag', '')

    filtered = []
    for skill in skills:
        # 搜索过滤
        if search:
            if (search not in skill['name'].lower() and
                search not in skill['description'].lower()):
                continue

        # 标签过滤
        if tag_filter:
            if tag_filter not in skill['tags']:
                continue

        filtered.append(skill)

    # 获取所有标签
    all_tags = set()
    for skill in skills:
        all_tags.update(skill['tags'])

    return jsonify({
        'skills': filtered,
        'tags': sorted(list(all_tags)),
        'total': len(skills)
    })


@app.route('/api/skills/<path:skill_path>', methods=['GET'])
def get_skill_detail(skill_path):
    """获取技能详情"""
    full_path = CACHE_DIR / skill_path / 'SKILL.md'

    if not full_path.exists():
        return jsonify({'error': 'Skill not found'}), 404

    skill = parse_skill_markdown(full_path)
    if not skill:
        return jsonify({'error': 'Failed to parse skill'}), 500

    # 读取完整的 SKILL.md 内容
    with open(full_path, 'r', encoding='utf-8') as f:
        skill['full_content'] = f.read()

    # 读取 README.md
    readme_path = full_path.parent / 'README.md'
    if readme_path.exists():
        with open(readme_path, 'r', encoding='utf-8') as f:
            skill['readme'] = f.read()

    return jsonify(skill)


@app.route('/api/tags', methods=['GET'])
def get_tags():
    """获取所有标签"""
    skills = get_all_skills()
    all_tags = set()
    for skill in skills:
        all_tags.update(skill['tags'])

    # 按类别分组标签
    categorized = {}
    for tag in sorted(all_tags):
        category = tag[0].upper() if tag else 'Other'
        if category not in categorized:
            categorized[category] = []
        categorized[category].append(tag)

    return jsonify(categorized)


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    skills = get_all_skills()

    all_tags = {}
    for skill in skills:
        for tag in skill['tags']:
            all_tags[tag] = all_tags.get(tag, 0) + 1

    # 添加已安装技能统计
    installed_count = sum(1 for s in skills if s.get('installed', False))

    return jsonify({
        'total_skills': len(skills),
        'installed_skills': installed_count,
        'total_tags': len(all_tags),
        'tag_distribution': all_tags,
        'project_dir': str(get_project_dir()),
        'install_dir': str(get_install_dir())
    })


@app.route('/api/download/skills', methods=['GET'])
def download_skills_package():
    """下载整个 skills 目录为 zip 文件"""
    if not SKILLS_DIR.exists():
        return jsonify({'error': 'Skills directory not found'}), 404

    # 创建内存中的 zip 文件
    memory_file = io.BytesIO()

    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(SKILLS_DIR):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(CACHE_DIR)
                zf.write(file_path, arcname)

    memory_file.seek(0)

    # 生成文件名（包含时间戳）
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'WinAi-Skills_{timestamp}.zip'

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=filename
    )


@app.route('/api/download/skill/<path:skill_path>', methods=['GET'])
def download_single_skill(skill_path):
    """下载单个技能为 zip 文件"""
    skill_full_path = CACHE_DIR / skill_path

    if not skill_full_path.exists():
        return jsonify({'error': 'Skill not found'}), 404

    memory_file = io.BytesIO()

    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skill_full_path):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(skill_full_path.parent)
                zf.write(file_path, arcname)

    memory_file.seek(0)

    skill_name = skill_full_path.name
    filename = f'{skill_name}.zip'

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=filename
    )


@app.route('/api/install/skill/<path:skill_path>', methods=['POST'])
def install_skill(skill_path):
    """安装技能到项目目录"""
    try:
        # 源路径
        source_path = CACHE_DIR / skill_path

        if not source_path.exists():
            return jsonify({'success': False, 'error': '技能不存在'}), 404

        # 目标路径（使用环境变量中的项目目录）
        skill_name = source_path.name
        target_path = get_install_dir() / skill_name

        logger.info(f"Current working directory: {Path.cwd()}")
        logger.info(f"Project directory: {get_project_dir()}")
        logger.info(f"Installing to: {target_path}")

        # 创建目标目录
        target_path.parent.mkdir(parents=True, exist_ok=True)

        # 如果目标已存在，先删除
        if target_path.exists():
            shutil.rmtree(target_path)

        # 复制技能到项目目录
        shutil.copytree(source_path, target_path)

        logger.info(f"Installed {skill_name} to {target_path}")

        return jsonify({
            'success': True,
            'message': f'已安装 {skill_name} 到 {target_path}',
            'location': str(target_path),
            'project_dir': str(get_project_dir())
        })

    except Exception as e:
        logger.error(f"Install failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
    skill_full_path = CACHE_DIR / skill_path

    if not skill_full_path.exists():
        return jsonify({'error': 'Skill not found'}), 404

    memory_file = io.BytesIO()

    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skill_full_path):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(skill_full_path.parent)
                zf.write(file_path, arcname)

    memory_file.seek(0)

    skill_name = skill_full_path.name
    filename = f'{skill_name}.zip'

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=filename
    )


# ==================== 技能上传相关功能 ====================

import tempfile

def validate_skill_content(content):
    """验证 SKILL.md 文件内容格式"""
    try:
        logger.info("=== Starting validation ===")
        logger.info(f"Content length: {len(content)}")
        logger.info(f"First 300 chars: {repr(content[:300])}")

        # 标准化换行符（处理 Windows 的 \r\n）
        content = content.replace('\r\n', '\n').replace('\r', '\n')

        # 检查 frontmatter（支持多种格式）
        frontmatter_patterns = [
            r'^---\n(.*?)\n---',      # 标准
            r'^---yaml\n(.*?)\n---',  # yaml 明确
            r'^\n---\n(.*?)\n---',    # 带前导换行
        ]

        frontmatter = None
        for i, pattern in enumerate(frontmatter_patterns):
            match = re.match(pattern, content, re.DOTALL)
            if match:
                frontmatter = match.group(1)
                logger.info(f"Matched pattern {i}: {pattern}")
                logger.info(f"Frontmatter: {repr(frontmatter)}")
                break

        if frontmatter is None:
            # 尝试更宽松的匹配
            if '---' in content:
                parts = content.split('---')
                logger.info(f"Split by '---' got {len(parts)} parts")
                if len(parts) >= 3:
                    frontmatter = parts[1].strip()
                    logger.info(f"Fallback frontmatter: {repr(frontmatter)}")
                else:
                    logger.error("Not enough --- separators")
                    return False, None, "frontmatter 格式不正确，需要用 --- 包裹"
            else:
                logger.error("No --- found in content")
                return False, None, "缺少 frontmatter (--- ... ---)"

        logger.info(f"Final frontmatter: {repr(frontmatter)}")

        # 解析字段 - 逐行解析
        name = None
        description = None
        tags = []

        for line in frontmatter.split('\n'):
            line = line.strip()
            if not line:
                continue

            logger.info(f"Parsing line: {repr(line)}")

            # 解析 name
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()

                logger.info(f"Key: {key}, Value: {repr(value)}")

                if key == 'name':
                    name = value.strip('"\'')
                    logger.info(f"Found name: {name}")
                elif key == 'description':
                    description = value.strip('"\'')
                    logger.info(f"Found description: {description}")
                elif key == 'tags':
                    # 解析数组格式 [tag1, tag2]
                    tags_match = re.search(r'\[(.*?)\]', value)
                    if tags_match:
                        tags_str = tags_match.group(1)
                        tags = [t.strip().strip('"\'') for t in tags_str.split(',') if t.strip()]
                    logger.info(f"Found tags: {tags}")

        # 必需字段检查
        logger.info(f"Final values - name: {name}, description: {description}, tags: {tags}")

        if not name:
            logger.error(f"Missing name. Frontmatter: {repr(frontmatter)}")
            return False, None, "缺少 name 字段。请在 SKILL.md 文件开头添加 YAML frontmatter:\n\n---\nname: your-skill-name\ndescription: 技能描述\ntags: [tag1, tag2]\n---"
        if not description:
            logger.error(f"Missing description. Frontmatter: {repr(frontmatter)}")
            return False, None, "缺少 description 字段。请在 SKILL.md 文件开头添加 YAML frontmatter:\n\n---\nname: your-skill-name\ndescription: 技能描述\ntags: [tag1, tag2]\n---"
        if not tags:
            logger.error(f"Missing tags. Frontmatter: {repr(frontmatter)}")
            return False, None, "缺少 tags 字段。请在 SKILL.md 文件开头添加 YAML frontmatter:\n\n---\nname: your-skill-name\ndescription: 技能描述\ntags: [tag1, tag2]\n---"

        skill_info = {
            'name': name,
            'description': description,
            'tags': tags
        }

        return True, skill_info, None

    except Exception as e:
        return False, None, str(e)


def run_git_command(cwd, *args):
    """执行 git 命令"""
    try:
        cmd = ['git'] + list(args)
        logger.info(f"Running git command: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30,
            encoding='utf-8',
            errors='replace'
        )
        logger.info(f"Git command result: returncode={result.returncode}, stdout={repr(result.stdout[:200] if result.stdout else '')}, stderr={repr(result.stderr[:200] if result.stderr else '')}")
        if result.returncode != 0:
            return None, result.stderr
        return result.stdout.strip(), None
    except subprocess.TimeoutExpired:
        logger.error("Git command timeout")
        return None, "Git 命令超时"
    except Exception as e:
        logger.error(f"Git command error: {e}")
        return None, str(e)


@app.route('/api/upload/validate', methods=['POST'])
def validate_uploaded_skill():
    """验证上传的技能文件 - 使用 SkillValidator 保持与 CLI 一致"""
    try:
        logger.info("=== validate_uploaded_skill called ===")

        # 检查是否有文件上传
        if 'file' not in request.files:
            logger.error("No file in request.files")
            return jsonify({'error': '未上传文件'}), 400

        file = request.files['file']
        logger.info(f"File received: {file.filename}")

        if file.filename == '':
            logger.error("Empty filename")
            return jsonify({'error': '未选择文件'}), 400

        # 读取 SKILL.md 内容
        file.seek(0)
        content = file.read().decode('utf-8', errors='ignore')
        logger.info(f"Content length: {len(content)}")

        # 检查 SkillValidator 是否可用
        if SkillValidator is None:
            return jsonify({'error': '校验器未初始化'}), 500

        # 使用 SkillValidator 校验 frontmatter
        result = SkillValidator.validate_frontmatter(content)
        logger.info(f"Validation result: valid={result.valid}, errors={result.errors}")

        if not result.valid:
            error_msg = result.errors[0] if result.errors else '校验失败'
            logger.error(f"Validation failed: {error_msg}")
            return jsonify({
                'is_valid': False,
                'error_message': error_msg
            })

        # 提取技能信息
        skill_info = extract_skill_info_from_frontmatter(content)
        if not skill_info or not skill_info.get('name'):
            return jsonify({
                'is_valid': False,
                'error_message': '无法提取技能信息'
            })

        # 检查云端是否已存在
        already_exists = False
        if SKILLS_DIR.exists():
            skill_name = skill_info['name']
            existing_path = SKILLS_DIR / skill_name
            already_exists = existing_path.exists()
            logger.info(f"Skill '{skill_name}' already exists: {already_exists}")

        return jsonify({
            'is_valid': True,
            'skill_info': skill_info,
            'already_exists': already_exists
        })

    except Exception as e:
        logger.error(f"Validation error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_skill():
    """上传技能到远程仓库"""
    try:
        logger.info("=== upload_skill called ===")

        # 检查是否有文件上传
        if 'file' not in request.files:
            logger.error("No file in request.files")
            return jsonify({'error': '未上传文件'}), 400

        file = request.files['file']
        logger.info(f"File received for upload: {file.filename}")

        if file.filename == '':
            logger.error("Empty filename")
            return jsonify({'error': '未选择文件'}), 400

        # 获取技能名称
        skill_name = request.form.get('skill_name')
        logger.info(f"Skill name from form: {skill_name}")
        if not skill_name:
            return jsonify({'error': '缺少 skill_name 参数'}), 400

        # 检查是否是文件夹上传
        is_folder = request.form.get('is_folder', 'false').lower() == 'true'
        logger.info(f"Is folder upload: {is_folder}")

        if not CACHE_DIR.exists():
            logger.error(f"Cache directory does not exist: {CACHE_DIR}")
            return jsonify({'error': f'缓存目录不存在: {CACHE_DIR}'}), 400

        # 检查是否是 git 仓库
        git_dir = CACHE_DIR / '.git'
        if not git_dir.exists():
            logger.error(f"Not a git repository: {CACHE_DIR}")
            return jsonify({'error': '缓存目录不是 git 仓库'}), 400

        result = {
            'name': skill_name,
            'success': False,
            'message': ''
        }

        try:
            # 1. 创建并切换到新分支（直接添加时间戳防止重复）
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            branch_name = f'feature/{skill_name}_{timestamp}'
            logger.info(f"Creating branch: {branch_name}")
            stdout, stderr = run_git_command(CACHE_DIR, 'checkout', '-b', branch_name)

            if stderr:
                result['message'] = f'创建分支失败: {stderr}'
                return jsonify(result)

            # 2. 创建技能目录并保存文件
            target_skill_path = SKILLS_DIR / skill_name
            if target_skill_path.exists():
                shutil.rmtree(target_skill_path)
            target_skill_path.mkdir(parents=True, exist_ok=True)

            # 保存 SKILL.md（重置文件指针后再读取）
            file.seek(0)
            content = file.read().decode('utf-8', errors='ignore')

            # 标准化换行符
            content = content.replace('\r\n', '\n')

            skill_md_path = target_skill_path / 'SKILL.md'
            with open(skill_md_path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(content)

            # 如果是文件夹上传，保存所有其他文件
            if is_folder:
                files = request.files.getlist('files')
                logger.info(f"Processing {len(files)} files from folder upload")
                for uploaded_file in files:
                    if uploaded_file.filename:
                        # 跳过 SKILL.md，已经处理过了
                        if uploaded_file.filename == 'SKILL.md':
                            continue

                        # 获取相对路径
                        file_path = target_skill_path / uploaded_file.filename

                        # 如果是子目录文件，确保目录存在
                        file_path.parent.mkdir(parents=True, exist_ok=True)

                        # 保存文件
                        uploaded_file.seek(0)
                        file_content = uploaded_file.read()
                        with open(file_path, 'wb') as f:
                            f.write(file_content)

                        logger.info(f"Saved file: {uploaded_file.filename}")

            # 3. 添加文件到 git
            stdout, stderr = run_git_command(CACHE_DIR, 'add', f'skills/{skill_name}')
            if stderr and 'nothing to commit' not in stderr.lower():
                result['message'] = f'Git add 失败: {stderr}'
                return jsonify(result)

            # 4. 提交
            commit_message = f'feat: 添加 {skill_name} 技能'
            stdout, stderr = run_git_command(CACHE_DIR, 'commit', '-m', commit_message)
            if stderr and 'nothing to commit' not in stderr.lower():
                result['message'] = f'Git commit 失败: {stderr}'
                return jsonify(result)

            # 5. 推送到远程
            stdout, stderr = run_git_command(CACHE_DIR, 'push', '-u', 'origin', branch_name)
            if stderr:
                result['message'] = f'Git push 失败: {stderr}'
                return jsonify(result)

            result['success'] = True
            result['message'] = '上传成功'
            result['branch'] = branch_name

        except Exception as e:
            result['message'] = f'上传失败: {str(e)}'

        return jsonify({
            'result': result,
            'pr_tip': '请前往 TFS/Git 创建 Pull Request 合并功能分支'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload/status', methods=['GET'])
def get_upload_status():
    """获取上传功能状态"""
    status = {
        'cache_dir_exists': CACHE_DIR.exists(),
        'is_git_repo': (CACHE_DIR / '.git').exists(),
        'cache_dir': str(CACHE_DIR)
    }

    # 检查 git 远程配置
    if status['is_git_repo']:
        stdout, stderr = run_git_command(CACHE_DIR, 'remote', '-v')
        status['git_remote'] = stdout if stdout else stderr

    return jsonify(status)


if __name__ == '__main__':
    print(f"Skills directory: {SKILLS_DIR}")
    print(f"Skills exists: {SKILLS_DIR.exists()}")

    if SKILLS_DIR.exists():
        skills = get_all_skills()
        print(f"Found {len(skills)} skills")
        for skill in skills:
            print(f"  - {skill['name']}: {skill['description']}")

    app.run(host='0.0.0.0', port=5678, debug=True)
