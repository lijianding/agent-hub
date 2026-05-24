#!/usr/bin/env node
/**
 * Git Integration 单元测试
 * 测试 Git 集成模块的核心功能
 */

import { describe, it, before, after } from 'node:test';
import assert from 'node:assert';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { execSync } from 'child_process';
import os from 'os';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// 动态导入 GitIntegration
const toolsPath = path.join(__dirname, '../tools');
const gitIntegrationPath = path.join(toolsPath, 'git-integration.mjs');

describe('GitIntegration', () => {
  let testRepoPath;
  let GitIntegration;

  // 设置测试环境
  before(async () => {
    // 创建临时测试仓库
    testRepoPath = fs.mkdtempSync(path.join(os.tmpdir(), 'git-integration-test-'));

    // 初始化 Git 仓库
    execSync('git init', { cwd: testRepoPath, stdio: 'pipe' });
    execSync('git config user.name "Test User"', { cwd: testRepoPath, stdio: 'pipe' });
    execSync('git config user.email "test@example.com"', { cwd: testRepoPath, stdio: 'pipe' });

    // 创建初始提交
    const testFile = path.join(testRepoPath, 'README.md');
    fs.writeFileSync(testFile, '# Test Repository');
    execSync('git add .', { cwd: testRepoPath, stdio: 'pipe' });
    execSync('git commit -m "Initial commit"', { cwd: testRepoPath, stdio: 'pipe' });

    // 动态导入模块
    const module = await import(gitIntegrationPath);
    GitIntegration = module.GitIntegration;
  });

  // 清理测试环境
  after(() => {
    // 删除临时测试仓库
    if (testRepoPath && fs.existsSync(testRepoPath)) {
      fs.rmSync(testRepoPath, { recursive: true, force: true });
    }
  });

  describe('构造函数', () => {
    it('应该使用默认配置值', () => {
      const git = new GitIntegration();

      assert.strictEqual(git.autoCommit, true, 'autoCommit 默认应为 true');
      assert.strictEqual(git.autoPush, false, 'autoPush 默认应为 false');
      assert.strictEqual(git.createBranch, true, 'createBranch 默认应为 true');
      assert.strictEqual(git.createPR, false, 'createPR 默认应为 false');
    });

    it('应该使用自定义配置值', () => {
      const git = new GitIntegration({
        autoCommit: false,
        autoPush: true,
        createBranch: false,
        commitTemplate: 'custom: {bugId} {title}',
        branchTemplate: 'custom/{bugId}'
      });

      assert.strictEqual(git.autoCommit, false);
      assert.strictEqual(git.autoPush, true);
      assert.strictEqual(git.createBranch, false);
      assert.strictEqual(git.commitTemplate, 'custom: {bugId} {title}');
      assert.strictEqual(git.branchTemplate, 'custom/{bugId}');
    });

    it('应该使用与配置文件一致的默认模板', () => {
      const git = new GitIntegration();

      assert.strictEqual(
        git.commitTemplate,
        'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}',
        'commitTemplate 应与 ai-fix-config.json 一致'
      );
      assert.strictEqual(
        git.branchTemplate,
        'fix/bug-{bugId}',
        'branchTemplate 应与 ai-fix-config.json 一致'
      );
    });
  });

  describe('_generateBranchName', () => {
    it('应该正确替换分支模板中的 bugId 变量', () => {
      const git = new GitIntegration({
        branchTemplate: 'fix/bug-{bugId}'
      });

      const branchName = git._generateBranchName('12345');
      assert.strictEqual(branchName, 'fix/bug-12345');
    });

    it('应该处理数字类型的 bugId', () => {
      const git = new GitIntegration({
        branchTemplate: 'fix/bug-{bugId}'
      });

      const branchName = git._generateBranchName(12345);
      assert.strictEqual(branchName, 'fix/bug-12345');
    });
  });

  describe('_generateCommitMessage', () => {
    it('应该正确替换提交模板中的变量', () => {
      const git = new GitIntegration({
        commitTemplate: 'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}'
      });

      const message = git._generateCommitMessage('12345', {
        title: '修复登录问题',
        description: '用户无法登录时显示友好错误提示'
      });

      assert.strictEqual(message, 'fix: [Bug 12345] 修复登录问题\n\nAuto-generated fix for bug 12345');
    });

    it('应该处理缺少标题的情况', () => {
      const git = new GitIntegration({
        commitTemplate: 'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}'
      });

      const message = git._generateCommitMessage('12345', {});
      assert.match(message, /fix: \[Bug 12345\]/);
    });

    it('应该处理多行提交信息', () => {
      const git = new GitIntegration({
        commitTemplate: 'fix: [Bug {bugId}] {title}\n\n{description}'
      });

      const message = git._generateCommitMessage('12345', {
        title: '修复问题',
        description: '详细说明\n第二行\n第三行'
      });

      assert.include(message, '详细说明');
      assert.include(message, '第二行');
      assert.include(message, '第三行');
    });
  });

  describe('createFixBranch', () => {
    it('应该成功创建新分支', async () => {
      const git = new GitIntegration({
        branchTemplate: 'fix/bug-{bugId}'
      });

      const result = await git.createFixBranch('12345', testRepoPath);

      assert.strictEqual(result.success, true);
      assert.strictEqual(result.branchName, 'fix/bug-12345');
      assert.strictEqual(result.action, 'created');
    });

    it('应该切换到已存在的分支', async () => {
      const git = new GitIntegration({
        branchTemplate: 'fix/bug-{bugId}'
      });

      // 第一次创建
      await git.createFixBranch('12345', testRepoPath);

      // 切换回主分支
      execSync('git checkout -', { cwd: testRepoPath, stdio: 'pipe' });

      // 第二次调用应该切换到已存在的分支
      const result = await git.createFixBranch('12345', testRepoPath);

      assert.strictEqual(result.success, true);
      assert.strictEqual(result.branchName, 'fix/bug-12345');
      assert.strictEqual(result.action, 'checked-out');
    });

    it('应该在禁用时跳过分支创建', async () => {
      const git = new GitIntegration({
        createBranch: false
      });

      const result = await git.createFixBranch('12345', testRepoPath);

      assert.strictEqual(result.skipped, true);
      assert.include(result.reason, '分支创建已禁用');
    });
  });

  describe('commitFix', () => {
    it('应该成功提交修改', async () => {
      const git = new GitIntegration({
        commitTemplate: 'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}'
      });

      // 创建测试文件修改
      const testFile = path.join(testRepoPath, 'test.js');
      fs.writeFileSync(testFile, 'console.log("test");');
      execSync('git add .', { cwd: testRepoPath, stdio: 'pipe' });

      const result = await git.commitFix('12345', {
        title: '测试修复',
        filesModified: [{ filePath: 'test.js' }]
      }, testRepoPath);

      assert.strictEqual(result.success, true);
      assert.ok(result.commitHash);
      assert.include(result.commitMessage, 'fix: [Bug 12345]');
    });

    it('应该在禁用时跳过提交', async () => {
      const git = new GitIntegration({
        autoCommit: false
      });

      const result = await git.commitFix('12345', {}, testRepoPath);

      assert.strictEqual(result.skipped, true);
      assert.include(result.reason, '自动提交已禁用');
    });

    it('应该在没有修改时跳过提交', async () => {
      const git = new GitIntegration();

      const result = await git.commitFix('12345', {}, testRepoPath);

      assert.strictEqual(result.skipped, true);
      assert.include(result.reason, '没有需要提交的修改');
    });
  });

  describe('getRepositoryInfo', () => {
    it('应该正确返回仓库信息', () => {
      const git = new GitIntegration();
      const info = git.getRepositoryInfo(testRepoPath);

      assert.strictEqual(info.path, testRepoPath);
      assert.ok(info.branch);
      assert.ok(info.commit);
      assert.strictEqual(info.isDirty, false);
    });
  });
});

// 运行测试
console.log('运行 GitIntegration 单元测试...\n');
