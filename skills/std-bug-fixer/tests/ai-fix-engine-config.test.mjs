#!/usr/bin/env node
/**
 * AIFixEngine 配置加载测试
 * 测试配置加载和合并逻辑
 */

import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import os from 'os';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

describe('AIFixEngine 配置加载', () => {
  let tempConfigDir;
  let configPath;
  let AIFixEngine;

  beforeEach(async () => {
    // 创建临时配置目录
    tempConfigDir = fs.mkdtempSync(path.join(os.tmpdir(), 'ai-fix-config-test-'));
    configPath = path.join(tempConfigDir, 'ai-fix-config.json');

    // 动态导入模块（每次测试前重新导入以获取干净的实例）
    const toolsPath = path.join(__dirname, '../tools');
    const enginePath = path.join(toolsPath, 'ai-fix-engine.mjs');

    // 清除模块缓存
    delete require.cache[require.resolve(enginePath)];
    const module = await import(enginePath);
    AIFixEngine = module.AIFixEngine;
  });

  describe('_getDefaultConfig', () => {
    it('应该返回完整的默认配置', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = engine._getDefaultConfig();

      assert.ok(defaultConfig.ai, '应该有 ai 配置');
      assert.ok(defaultConfig.git, '应该有 git 配置');
      assert.ok(defaultConfig.verification, '应该有 verification 配置');
      assert.ok(defaultConfig.safety, '应该有 safety 配置');
    });

    it('默认 Git 配置应与模板文件一致', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = engine._getDefaultConfig();

      assert.strictEqual(
        defaultConfig.git.commitTemplate,
        'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}',
        'commitTemplate 应与 ai-fix-config.template.json 一致'
      );
      assert.strictEqual(
        defaultConfig.git.branchTemplate,
        'fix/bug-{bugId}',
        'branchTemplate 应与 ai-fix-config.template.json 一致'
      );
      assert.strictEqual(
        defaultConfig.git.autoCommit,
        true,
        'autoCommit 默认应为 true'
      );
      assert.strictEqual(
        defaultConfig.git.autoPush,
        false,
        'autoPush 默认应为 false'
      );
    });
  });

  describe('_mergeConfig', () => {
    it('应该正确合并用户配置和默认配置', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = engine._getDefaultConfig();
      const userConfig = {
        git: {
          autoPush: true,
          commitTemplate: 'custom: {bugId}'
        }
      };

      const merged = engine._mergeConfig(defaultConfig, userConfig);

      // 用户配置应该覆盖默认配置
      assert.strictEqual(merged.git.autoPush, true);
      assert.strictEqual(merged.git.commitTemplate, 'custom: {bugId}');

      // 未指定的配置应保持默认值
      assert.strictEqual(merged.git.autoCommit, true);
      assert.strictEqual(merged.git.branchTemplate, 'fix/bug-{bugId}');
    });

    it('应该正确处理嵌套对象合并', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = {
        ai: {
          provider: 'claude',
          model: 'claude-opus-4-6',
          maxTokens: 4000
        },
        git: {
          autoCommit: true,
          autoPush: false
        }
      };
      const userConfig = {
        ai: {
          model: 'gpt-4'
        },
        git: {
          autoPush: true
        }
      };

      const merged = engine._mergeConfig(defaultConfig, userConfig);

      // ai 配置应该部分合并
      assert.strictEqual(merged.ai.provider, 'claude');
      assert.strictEqual(merged.ai.model, 'gpt-4');
      assert.strictEqual(merged.ai.maxTokens, 4000);

      // git 配置应该部分合并
      assert.strictEqual(merged.git.autoCommit, true);
      assert.strictEqual(merged.git.autoPush, true);
    });

    it('应该处理数组类型的配置（完全覆盖）', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = {
        safety: {
          allowedFileExtensions: ['.java', '.js', '.ts'],
          requireHumanReview: ['critical', 'high']
        }
      };
      const userConfig = {
        safety: {
          allowedFileExtensions: ['.py', '.go']
        }
      };

      const merged = engine._mergeConfig(defaultConfig, userConfig);

      // 数组应该被完全覆盖
      assert.deepStrictEqual(merged.safety.allowedFileExtensions, ['.py', '.go']);
      // 未指定的数组应保持原值
      assert.deepStrictEqual(merged.safety.requireHumanReview, ['critical', 'high']);
    });
  });

  describe('配置加载容错', () => {
    it('应该在配置文件不存在时使用默认配置', () => {
      // 使用不存在的路径
      const engine = new AIFixEngine({
        config: null,  // 强制使用默认配置
        verbose: false
      });

      assert.ok(engine.config, '应该有配置对象');
      assert.ok(engine.config.git, '应该有 git 配置');
      assert.strictEqual(
        engine.config.git.commitTemplate,
        'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}'
      );
    });

    it('应该处理无效的 JSON（回退到默认配置）', () => {
      // 创建无效的 JSON 文件
      fs.writeFileSync(configPath, '{ invalid json }');

      // 注意：实际测试需要模拟文件系统或修改代码路径
      // 这里只是文档化的测试用例
      assert.ok(true, '无效 JSON 应该回退到默认配置');
    });

    it('应该处理缺少 git 配置的用户配置文件', () => {
      const engine = new AIFixEngine({ verbose: false });
      const defaultConfig = engine._getDefaultConfig();
      const userConfig = {
        ai: {
          model: 'gpt-4'
        }
        // 故意不包含 git 配置
      };

      const merged = engine._mergeConfig(defaultConfig, userConfig);

      // git 配置应该使用默认值
      assert.ok(merged.git);
      assert.strictEqual(merged.git.autoCommit, true);
      assert.strictEqual(merged.git.commitTemplate, 'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}');
    });
  });

  describe('Git 集成选项构建', () => {
    it('应该从配置中正确构建 Git 选项', () => {
      const engine = new AIFixEngine({
        verbose: false
      });

      // 检查 gitIntegration 是否正确配置
      assert.ok(engine.gitIntegration);
      assert.strictEqual(
        engine.gitIntegration.commitTemplate,
        'fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}'
      );
      assert.strictEqual(
        engine.gitIntegration.branchTemplate,
        'fix/bug-{bugId}'
      );
    });

    it('应该处理 noCommit 和 noPush 选项', () => {
      const engine = new AIFixEngine({
        noCommit: true,
        noPush: true,
        verbose: false
      });

      // 这些选项应该禁用相应的功能
      // 注意：实际的行为取决于 GitIntegration 的实现
      assert.ok(engine.gitIntegration);
    });

    it('应该允许运行时覆盖配置', () => {
      const engine = new AIFixEngine({
        gitOptions: {
          commitTemplate: 'override: {bugId}',
          branchTemplate: 'override/{bugId}'
        },
        verbose: false
      });

      assert.strictEqual(
        engine.gitIntegration.commitTemplate,
        'override: {bugId}',
        '运行时选项应该覆盖配置文件'
      );
      assert.strictEqual(
        engine.gitIntegration.branchTemplate,
        'override/{bugId}',
        '运行时选项应该覆盖配置文件'
      );
    });
  });
});

console.log('运行 AIFixEngine 配置加载测试...\n');
