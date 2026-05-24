#!/usr/bin/env node
/**
 * Code Repository Mapper
 * 将TFS Bug映射到本地代码仓库
 * 支持多种匹配策略：精确匹配、模糊匹配、关键词匹配
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { execSync } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// 配置文件路径
const CONFIG_DIR = path.join(__dirname, '../config');
const CONFIG_FILE = path.join(CONFIG_DIR, 'code-repositories.json');
const CONFIG_TEMPLATE = path.join(CONFIG_DIR, 'code-repositories.template.json');

/**
 * 检测当前 Git 工作区
 * @returns {object|null} 工作区信息 { rootPath, branch, remoteUrl } 或 null
 */
function detectCurrentGitWorkspace() {
  try {
    // 获取当前工作目录
    let currentDir = process.cwd();

    // 向上查找 .git 目录
    let gitRoot = null;
    let maxDepth = 10; // 最多向上查找10层

    while (maxDepth-- > 0 && currentDir && currentDir !== path.parse(currentDir).root) {
      const gitDir = path.join(currentDir, '.git');
      if (fs.existsSync(gitDir)) {
        gitRoot = currentDir;
        break;
      }
      currentDir = path.dirname(currentDir);
    }

    if (!gitRoot) {
      return null;
    }

    // 获取当前分支
    let branch = 'unknown';
    try {
      branch = execSync('git rev-parse --abbrev-ref HEAD', {
        cwd: gitRoot,
        encoding: 'utf-8'
      }).trim();
    } catch (e) {
      // 忽略错误
    }

    // 尝试获取远程仓库 URL
    let remoteUrl = null;
    try {
      remoteUrl = execSync('git config --get remote.origin.url', {
        cwd: gitRoot,
        encoding: 'utf-8'
      }).trim();
    } catch (e) {
      // 忽略错误
    }

    return {
      rootPath: gitRoot,
      branch,
      remoteUrl
    };
  } catch (error) {
    return null;
  }
}

/**
 * 分析当前仓库的技术栈和包名
 * @param {string} rootPath - 仓库根路径
 * @returns {object} { techStack, basePackage, pathPatterns }
 */
function analyzeCurrentRepo(rootPath) {
  const result = {
    techStack: [],
    basePackage: null,
    pathPatterns: []
  };

  if (!rootPath || !fs.existsSync(rootPath)) {
    return result;
  }

  // 检测技术栈
  const techStackDetection = [
    { files: ['pom.xml', 'build.gradle'], tech: 'java', packageDir: 'src/main/java' },
    { files: ['package.json', 'tsconfig.json'], tech: 'javascript', packageDir: 'src' },
    { files: ['requirements.txt', 'setup.py', 'pyproject.toml'], tech: 'python', packageDir: 'src' },
    { files: ['go.mod'], tech: 'go', packageDir: '.' },
    { files: ['*.csproj', '*.sln'], tech: 'csharp', packageDir: '.' }
  ];

  for (const detection of techStackDetection) {
    for (const file of detection.files) {
      if (file.includes('*')) {
        // 通配符匹配
        const ext = file.replace('*', '');
        const hasMatch = fs.readdirSync(rootPath).some(f => f.endsWith(ext));
        if (hasMatch) {
          result.techStack.push(detection.tech);
          break;
        }
      } else {
        const filePath = path.join(rootPath, file);
        if (fs.existsSync(filePath)) {
          result.techStack.push(detection.tech);
          break;
        }
      }
    }
  }

  // 对于 Java 项目，尝试检测基础包名
  if (result.techStack.includes('java')) {
    const javaSrcDir = path.join(rootPath, 'src', 'main', 'java');
    if (fs.existsSync(javaSrcDir)) {
      // 查找第一个包目录
      const findPackageDir = (dir, depth = 0) => {
        if (depth > 5) return null;
        try {
          const entries = fs.readdirSync(dir, { withFileTypes: true });
          for (const entry of entries) {
            if (entry.isDirectory() && !entry.name.startsWith('.')) {
              // 检查是否是包目录（小写开头，通常是包名的一部分）
              if (/^[a-z]/.test(entry.name)) {
                const subPath = path.join(dir, entry.name);
                const packageDir = findPackageDir(subPath, depth + 1);
                if (packageDir) {
                  return path.join(entry.name, packageDir);
                }
              } else if (/^[A-Z]/.test(entry.name)) {
                // 可能是类文件，返回当前目录的相对路径
                return path.relative(javaSrcDir, dir).replace(/\\/g, '.');
              }
            }
          }
          return path.relative(javaSrcDir, dir).replace(/\\/g, '.') || null;
        } catch (e) {
          return null;
        }
      };

      const basePackage = findPackageDir(javaSrcDir);
      if (basePackage) {
        result.basePackage = basePackage.split('.')[0]; // 取第一级包名
        result.pathPatterns.push(basePackage.replace(/\./g, '/'));
      }
    }
  }

  // 对于 JavaScript/TypeScript 项目
  if (result.techStack.includes('javascript')) {
    const srcDir = path.join(rootPath, 'src');
    if (fs.existsSync(srcDir)) {
      result.pathPatterns.push('src');
    }
  }

  return result;
}

/**
 * 从 Git 远程 URL 中提取项目信息
 * @param {string} remoteUrl - Git 远程 URL
 * @returns {object} { projectName, collection }
 */
function parseGitRemoteUrl(remoteUrl) {
  if (!remoteUrl) return null;

  try {
    // 匹配 TFS Git URL 格式
    // http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0/_git/repo-name
    const tfsGitMatch = remoteUrl.match(/\/tfs\/([^\/]+)\/_git\/([^\/]+)/);
    if (tfsGitMatch) {
      return {
        collection: tfsGitMatch[1],
        projectName: tfsGitMatch[2].replace(/-/g, ''),
        repoName: tfsGitMatch[2]
      };
    }

    // 匹配 GitLab/GitHub 格式
    // https://gitlab.com/group/project.git
    const genericMatch = remoteUrl.match(/[:/]([^\/]+)\/([^\/\.]+)(\.git)?$/);
    if (genericMatch) {
      return {
        projectName: genericMatch[1],
        repoName: genericMatch[2]
      };
    }
  } catch (e) {
    // 忽略解析错误
  }

  return null;
}

/**
 * 从Bug信息中提取关键词
 */
function extractKeywords(bug) {
  const text = [
    bug.title || '',
    bug.description || '',
    bug.areaPath || '',
    bug.project || ''
  ].join(' ').toLowerCase();

  // 提取中文关键词（2-6个字符）
  const chineseKeywords = text.match(/[\u4e00-\u9fa5]{2,6}/g) || [];

  // 提取英文技术关键词
  const techKeywords = text.match(/\b(java|javascript|vue|react|angular|python|go|controller|service|dao|repository|component|directive)\b/gi) || [];

  // 提取类名模式
  const classPatterns = text.match(/\b[A-Z][a-zA-Z0-9]*\b/g) || [];

  return [...new Set([...chineseKeywords, ...techKeywords, ...classPatterns])];
}

/**
 * 计算匹配分数
 */
function calculateMatchScore(bug, repository) {
  let score = 0;
  const text = (bug.title + ' ' + (bug.description || '') + ' ' + (bug.areaPath || '')).toLowerCase();

  // 1. TFS项目名精确匹配（最高权重）
  if (repository.tfsProject && bug.project === repository.tfsProject) {
    score += 100;
  }

  // 2. AreaPath 匹配
  if (repository.areaMapping && bug.areaPath) {
    for (const [key, value] of Object.entries(repository.areaMapping)) {
      if (bug.areaPath.includes(key) || bug.areaPath.includes(value)) {
        score += 50;
        break;
      }
    }
  }

  // 3. 仓库名关键词匹配
  if (repository.name && text.includes(repository.name.toLowerCase())) {
    score += 30;
  }

  // 4. 模块关键词匹配
  if (repository.moduleKeywords) {
    for (const keyword of repository.moduleKeywords) {
      if (text.includes(keyword.toLowerCase())) {
        score += 20;
      }
    }
  }

  // 5. 技术栈匹配
  if (repository.techStack) {
    const bugTechStack = extractTechStack(bug);
    for (const tech of repository.techStack) {
      if (bugTechStack.includes(tech.toLowerCase())) {
        score += 15;
      }
    }
  }

  // 6. 关键词匹配（基于堆栈跟踪）
  if (bug.stackTrace || bug.description) {
    const stackText = (bug.stackTrace || bug.description).toLowerCase();

    // 包名匹配
    if (repository.basePackage) {
      const packagePattern = repository.basePackage.toLowerCase().replace(/\./g, '/');
      if (stackText.includes(packagePattern) || stackText.includes(repository.basePackage.toLowerCase())) {
        score += 40;
      }
    }

    // 文件路径匹配
    if (repository.pathPatterns) {
      for (const pattern of repository.pathPatterns) {
        if (stackText.includes(pattern.toLowerCase())) {
          score += 25;
        }
      }
    }
  }

  return score;
}

/**
 * 从Bug信息中提取技术栈
 */
function extractTechStack(bug) {
  const text = (bug.title + ' ' + (bug.description || '') + ' ' + (bug.stackTrace || '')).toLowerCase();

  const techMap = {
    java: ['.java', 'java.', 'exception', 'nullpointer'],
    javascript: ['.js', '.vue', '.ts', '.tsx', 'javascript', 'typescript'],
    python: ['.py', 'python', 'django', 'flask'],
    go: ['.go', 'golang', 'go.'],
    csharp: ['.cs', 'csharp', 'dotnet'],
    php: ['.php', 'php']
  };

  const detected = [];
  for (const [tech, patterns] of Object.entries(techMap)) {
    if (patterns.some(p => text.includes(p))) {
      detected.push(tech);
    }
  }

  return detected;
}

/**
 * CodeRepositoryMapper 类
 */
class CodeRepositoryMapper {
  constructor(configPath = null) {
    this.configPath = configPath || CONFIG_FILE;
    this.repositories = [];
    this._loaded = false;

    // 检测当前 Git 工作区
    this.currentWorkspace = detectCurrentGitWorkspace();
    if (this.currentWorkspace) {
      // 分析当前仓库信息
      const repoInfo = analyzeCurrentRepo(this.currentWorkspace.rootPath);
      const gitInfo = parseGitRemoteUrl(this.currentWorkspace.remoteUrl);

      // 创建当前工作区的虚拟仓库配置
      this.currentRepo = {
        name: path.basename(this.currentWorkspace.rootPath),
        localPath: this.currentWorkspace.rootPath,
        branch: this.currentWorkspace.branch,
        remoteUrl: this.currentWorkspace.remoteUrl,
        techStack: repoInfo.techStack,
        basePackage: repoInfo.basePackage,
        pathPatterns: repoInfo.pathPatterns,
        tfsProject: gitInfo?.projectName || null,
        type: repoInfo.techStack[0] || 'unknown',
        _isCurrentWorkspace: true  // 标记为当前工作区
      };
    } else {
      this.currentRepo = null;
    }
  }

  /**
   * 获取当前工作区信息
   * @returns {object|null} 当前工作区信息
   */
  getCurrentWorkspace() {
    return this.currentRepo;
  }

  /**
   * 确保配置已加载
   */
  _ensureLoaded() {
    if (this._loaded) return;

    // 尝试加载配置文件
    if (fs.existsSync(this.configPath)) {
      try {
        const config = JSON.parse(fs.readFileSync(this.configPath, 'utf-8'));
        this.repositories = config.repositories || [];
      } catch (error) {
        console.warn(`警告: 配置文件加载失败: ${error.message}`);
      }
    } else if (fs.existsSync(CONFIG_TEMPLATE)) {
      // 使用模板文件
      try {
        const config = JSON.parse(fs.readFileSync(CONFIG_TEMPLATE, 'utf-8'));
        this.repositories = config.repositories || [];
        console.log('提示: 使用配置模板文件');
      } catch (error) {
        console.warn(`警告: 配置模板加载失败: ${error.message}`);
      }
    }

    this._loaded = true;
  }

  /**
   * 重新加载配置
   */
  reload() {
    this._loaded = false;
    this._ensureLoaded();
  }

  /**
   * 获取所有仓库
   */
  getRepositories() {
    this._ensureLoaded();
    return this.repositories;
  }

  /**
   * 根据名称获取仓库
   */
  getRepositoryByName(name) {
    this._ensureLoaded();
    return this.repositories.find(r => r.name === name);
  }

  /**
   * 将Bug映射到仓库
   * 优先使用当前 Git 工作区
   */
  mapBugToRepository(bug) {
    this._ensureLoaded();

    // 优先检查当前工作区
    if (this.currentRepo) {
      const currentScore = calculateMatchScore(bug, this.currentRepo);

      // 如果当前工作区有任何匹配（分数>0），直接使用
      // 或者如果没有配置其他仓库，使用当前工作区作为备选
      if (currentScore > 0 || this.repositories.length === 0) {
        return {
          ...this.currentRepo,
          matchScore: Math.max(currentScore, 10), // 至少给10分基础分
          matchReason: this._getMatchReason(bug, this.currentRepo, currentScore) +
            (currentScore > 0 ? '' : '; 当前工作区（默认）')
        };
      }
    }

    if (this.repositories.length === 0) {
      return null;
    }

    // 计算每个仓库的匹配分数
    const scoredRepos = this.repositories.map(repo => ({
      repository: repo,
      score: calculateMatchScore(bug, repo)
    }));

    // 按分数排序
    scoredRepos.sort((a, b) => b.score - a.score);

    // 返回分数最高的仓库（如果分数>0）
    const bestMatch = scoredRepos[0];
    if (bestMatch && bestMatch.score > 0) {
      return {
        ...bestMatch.repository,
        matchScore: bestMatch.score,
        matchReason: this._getMatchReason(bug, bestMatch.repository, bestMatch.score)
      };
    }

    // 如果配置的仓库都没有匹配，返回当前工作区作为备选
    if (this.currentRepo) {
      return {
        ...this.currentRepo,
        matchScore: 5,
        matchReason: '配置仓库未匹配，使用当前工作区作为备选'
      };
    }

    return null;
  }

  /**
   * 获取匹配原因（用于调试）
   */
  _getMatchReason(bug, repository, score) {
    const reasons = [];

    if (repository.tfsProject && bug.project === repository.tfsProject) {
      reasons.push(`TFS项目匹配: ${bug.project}`);
    }

    if (repository.areaMapping && bug.areaPath) {
      for (const [key, value] of Object.entries(repository.areaMapping)) {
        if (bug.areaPath.includes(key)) {
          reasons.push(`AreaPath匹配: ${key}`);
          break;
        }
      }
    }

    if (bug.stackTrace || bug.description) {
      const stackText = (bug.stackTrace || bug.description).toLowerCase();
      if (repository.basePackage && stackText.includes(repository.basePackage.toLowerCase())) {
        reasons.push(`包名匹配: ${repository.basePackage}`);
      }
    }

    return reasons.join('; ') || '综合匹配';
  }

  /**
   * 从Bug推断可能的文件路径
   */
  inferFilePaths(bug, repository) {
    const filePaths = [];
    const { stackTrace, description, title } = bug;

    // 从堆栈跟踪提取文件路径
    if (stackTrace) {
      const patterns = [
        /at\s+([\w.]+)\(([^:]+):(\d+)\)/g,           // Java stack trace
        /at\s+([^(]+)\(([^:]+):(\d+)\)/g,            // Generic format
        /([\w\/.]+\.(?:java|js|ts|vue|py|go)):/g,    // File with extension
        /\\([\w\\]+\.java):/g,                       // Windows Java path
        /\/([\w\/]+\.java):/g                        // Unix Java path
      ];

      for (const pattern of patterns) {
        let match;
        while ((match = pattern.exec(stackTrace)) !== null) {
          const filePath = match[2] || match[1];
          if (filePath && filePath.includes('.')) {
            filePaths.push(filePath);
          }
        }
      }
    }

    // 从描述中提取文件路径
    const descText = description || '';
    const filePatterns = [
      /文件[：:]\s*([^\n\r]+)/gi,
      /file[：:]\s*([^\n\r]+)/gi,
      /path[：:]\s*([^\n\r]+)/gi,
      /([\w\/.]+\.(?:java|js|ts|vue|py|go|cs))/gi
    ];

    for (const pattern of filePatterns) {
      let match;
      while ((match = pattern.exec(descText)) !== null) {
        const filePath = match[1]?.trim();
        if (filePath && filePath.includes('.')) {
          filePaths.push(filePath);
        }
      }
    }

    // 去重
    return [...new Set(filePaths)];
  }

  /**
   * 验证文件路径是否存在
   */
  verifyFilePath(filePath, repository) {
    if (!repository.localPath) {
      return { exists: false, fullPath: null };
    }

    // 尝试多种路径组合
    const possiblePaths = [
      path.join(repository.localPath, filePath),
      path.join(repository.localPath, 'src', 'main', 'java', filePath),
      path.join(repository.localPath, 'src', filePath),
      path.join(repository.localPath, filePath.replace(/\./g, '/')), // 包名转路径
      path.join(repository.localPath, 'src', 'main', 'java', filePath.replace(/\./g, '/'))
    ];

    for (const testPath of possiblePaths) {
      if (fs.existsSync(testPath)) {
        return { exists: true, fullPath: testPath };
      }
    }

    return { exists: false, fullPath: possiblePaths[0] };
  }

  /**
   * 批量映射Bug到仓库
   */
  mapBugsToRepositories(bugs) {
    const results = [];

    for (const bug of bugs) {
      const repository = this.mapBugToRepository(bug);
      if (repository) {
        const filePaths = this.inferFilePaths(bug, repository);
        const verifiedPaths = filePaths.map(fp => ({
          originalPath: fp,
          ...this.verifyFilePath(fp, repository)
        }));

        results.push({
          bugId: bug.id,
          bugTitle: bug.title,
          repository: repository.name,
          localPath: repository.localPath,
          matchScore: repository.matchScore,
          matchReason: repository.matchReason,
          inferredPaths: verifiedPaths,
          hasValidPath: verifiedPaths.some(p => p.exists)
        });
      } else {
        results.push({
          bugId: bug.id,
          bugTitle: bug.title,
          repository: null,
          localPath: null,
          matchScore: 0,
          matchReason: '未找到匹配的仓库',
          inferredPaths: [],
          hasValidPath: false
        });
      }
    }

    return results;
  }

  /**
   * 生成配置统计报告
   */
  getConfigStats() {
    this._ensureLoaded();

    const stats = {
      totalRepositories: this.repositories.length,
      byType: {},
      byTechStack: {},
      currentWorkspace: null,
      repositories: []
    };

    // 添加当前工作区信息
    if (this.currentRepo) {
      stats.currentWorkspace = {
        name: this.currentRepo.name,
        localPath: this.currentRepo.localPath,
        branch: this.currentRepo.branch,
        techStack: this.currentRepo.techStack,
        type: this.currentRepo.type,
        tfsProject: this.currentRepo.tfsProject
      };

      // 将当前工作区也计入统计
      stats.repositories.push({
        name: `${this.currentRepo.name} (当前工作区)`,
        type: this.currentRepo.type,
        tfsProject: this.currentRepo.tfsProject,
        localPath: '✓ (当前目录)',
        _isCurrentWorkspace: true
      });

      // 统计当前工作区的技术栈
      for (const tech of this.currentRepo.techStack) {
        stats.byTechStack[tech] = (stats.byTechStack[tech] || 0) + 1;
      }

      const type = this.currentRepo.type || 'unknown';
      stats.byType[type] = (stats.byType[type] || 0) + 1;
    }

    for (const repo of this.repositories) {
      // 按类型统计
      const type = repo.type || 'unknown';
      stats.byType[type] = (stats.byType[type] || 0) + 1;

      // 按技术栈统计
      if (repo.techStack) {
        for (const tech of repo.techStack) {
          stats.byTechStack[tech] = (stats.byTechStack[tech] || 0) + 1;
        }
      }

      stats.repositories.push({
        name: repo.name,
        type: repo.type,
        tfsProject: repo.tfsProject,
        localPath: repo.localPath ? '✓' : '✗'
      });
    }

    return stats;
  }
}

/**
 * 创建配置目录和模板文件
 */
function ensureConfigTemplate() {
  if (!fs.existsSync(CONFIG_DIR)) {
    fs.mkdirSync(CONFIG_DIR, { recursive: true });
  }

  if (!fs.existsSync(CONFIG_TEMPLATE)) {
    const template = {
      _comment: "代码仓库映射配置文件",
      _instructions: {
        localPath: "本地代码仓库的绝对路径",
        tfsProject: "TFS项目名称（精确匹配）",
        areaMapping: "TFS AreaPath 到本地模块的映射",
        moduleKeywords: "模块关键词列表（用于模糊匹配）",
        techStack: "技术栈标签（如 java, javascript, python）",
        basePackage: "Java基础包名（如 com.winning.his）",
        pathPatterns: "代码路径模式（用于从堆栈跟踪中识别）",
        type: "仓库类型（java, javascript, python等）"
      },
      repositories: [
        {
          name: "HIS系统",
          localPath: "D:/Coding/his-system",
          tfsProject: "HIS",
          areaMapping: {
            "患者管理": "patient-management",
            "药品管理": "medicine-management",
            "医生工作站": "doctor-workstation"
          },
          moduleKeywords: ["患者", "药品", "医嘱", "诊断"],
          techStack: ["java", "vue"],
          basePackage: "com.winning.his",
          pathPatterns: ["com/winning/his", "his-system"],
          type: "java"
        },
        {
          name: "公共卫生平台",
          localPath: "D:/Coding/ph-platform",
          tfsProject: "WN_PH-Platform",
          areaMapping: {
            "健康档案": "health-record",
            "体检管理": "physical-exam"
          },
          moduleKeywords: ["健康", "档案", "体检", "公卫"],
          techStack: ["java", "vue"],
          basePackage: "com.winning.ph",
          type: "java"
        }
      ]
    };

    fs.writeFileSync(CONFIG_TEMPLATE, JSON.stringify(template, null, 2), 'utf-8');
    console.log(`\n已创建配置模板: ${CONFIG_TEMPLATE}`);
    console.log('请根据实际情况修改配置文件，然后重命名为 code-repositories.json');
  }

  return CONFIG_TEMPLATE;
}

export {
  CodeRepositoryMapper,
  extractKeywords,
  calculateMatchScore,
  extractTechStack,
  ensureConfigTemplate,
  detectCurrentGitWorkspace,
  analyzeCurrentRepo,
  parseGitRemoteUrl
};

export default CodeRepositoryMapper;
